# 포근한 눈 발소리. 진짜 눈 녹음을 끊지 않고 그대로 쓰되, 두드러진 저음과 날카로운 고음만 완만하게 눕힌다.
# 쓰는 법: python3 step_sound.py 녹음폴더 지난소리모음 새소리모음   (지난 모음에서 스케이트와 산타 소리를 그대로 옮겨 온다)
# 재료: Ryding "Footsteps in hard snow"(CC0), Kenney Impact Sounds(CC0)
# 지난번 실수: 바탕 잡음을 빼려고 소리 사이를 비웠더니 딱딱한 알갱이만 남아 조개껍질처럼 들렸다. 눈은 빈틈이 없어야 눈이다.
import numpy as np, json, glob, wave, subprocess, sys
from fractions import Fraction
from scipy.signal import butter, sosfiltfilt, resample_poly, firwin2, fftconvolve

SR = 44100
W = sys.argv[1].rstrip('/') + '/'
rng = np.random.default_rng(23)


def rd(f):
    w = wave.open(f)
    c = w.getnchannels()
    return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, c).mean(1) / 32768


hp = lambda x, f, o=2: sosfiltfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
lp = lambda x, f, o=2: sosfiltfilt(butter(o, f / (SR / 2), output='sos'), x)
rms = lambda x: np.sqrt((x * x).mean() + 1e-12)
j = lambda s=.04: float(np.exp(rng.normal(0, s)))


def pitch(x, r):
    f = Fraction(1 / r).limit_denominator(50)
    return resample_poly(x, f.numerator, f.denominator)


def body(x, th=.05):  # 앞뒤의 조용한 부분만 잘라 낸다
    e = np.sqrt(np.maximum(lp(x * x, 50), 0))
    i = np.where(e > e.max() * th)[0]
    return x[max(0, i[0] - 200):i[-1] + 400]


RY = [body(hp(rd(f), 170)) for f in sorted(glob.glob(W + 'default_snow*.wav'))]
KE = [body(hp(rd(f), 170)) for f in sorted(glob.glob(W + 'footstep_snow*.wav'))]

# 넓고 완만한 음색 보정. 녹음마다 다른 밝기를 한 가지 '눈 색'으로 맞춘다 (주파수, 원하는 dB)
def spec(x, fc):  # 1옥타브 너비로 뭉갠 음색
    X = np.abs(np.fft.rfft(x, 16384)) ** 2
    f = np.fft.rfftfreq(16384, 1 / SR)
    return np.array([10 * np.log10(X[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].mean() + 1e-14) for c in fc])


FC = np.array([200, 283, 400, 566, 800, 1131, 1600, 2263, 3200, 4525, 6400, 9051, 12800])


def tint(x, target, amt=1.):
    want = np.interp(np.log(FC), np.log([max(f, 1) for f, _ in target]), [d for _, d in target])
    g = want - spec(x, FC)
    g -= np.median(g[1:8])
    g = np.clip(g, -14, 12) * amt
    fr = np.concatenate([[0, 90], FC, [17000, SR / 2]])
    db = np.concatenate([[g[0] - 24, g[0] - 14], g, [g[-1] - 14, g[-1] - 40]])
    h = firwin2(1023, fr / (SR / 2), 10 ** (db / 20))
    return fftconvolve(x, h, 'same')


def calm(x, over=9.5):  # 이웃보다 유난히 튀는 봉우리만 둥글게. 빈틈은 만들지 않는다
    from scipy.ndimage import minimum_filter1d
    k = np.hanning(int(.0022 * SR))
    for w, o in ((.030, over + 1.5), (.012, over)):
        n = int(w * SR)
        a = np.abs(x)
        lim = np.sqrt(np.convolve(x * x, np.hanning(n) / np.hanning(n).sum(), 'same') + 1e-10) * 10 ** (o / 20)
        g = np.where(a > lim, lim / (a + 1e-9), 1)
        x = x * np.convolve(minimum_filter1d(g, len(k)), k / k.sum(), 'same')
    return x


def cut(L, i, d, r=1., at=None):  # 녹음 한 토막. 짧으면 앞뒤를 겹쳐 이어 붙인다
    x = pitch(L[i % len(L)], r)
    n = int(d * SR)
    if len(x) < n + 200:
        m = int(.03 * SR)
        y = x
        while len(y) < n + 200:
            z = x[::-1]
            f = np.linspace(0, 1, m) ** .5
            y = np.concatenate([y[:-m], y[-m:] * f[::-1] + z[:m] * f, z[m:]])
        x = y
    o = int((rng.uniform(0, .5) if at is None else at) * (len(x) - n))
    return x[o:o + n].copy()


def powder(d, target):  # 고운 눈가루: 아주 촘촘해서 알갱이가 따로 들리지 않는 바탕
    x = rng.normal(0, 1, int(d * SR) + 4096)
    slow = 1 + .35 * lp(rng.normal(0, 1, len(x)), 55) * 25
    return (tint(x, target) * np.clip(slow, .35, 1.9))[2048:2048 + int(d * SR)]


def swell(n, a, top, tail, p=1.):  # 부드럽게 부풀었다가 스르르 꺼지는 모양 (초)
    t = np.arange(n) / SR
    up = .5 - .5 * np.cos(np.pi * np.clip(t / a, 0, 1))
    dn = np.exp(-np.clip(t - a - top, 0, None) / tail)
    end = .5 + .5 * np.cos(np.pi * np.clip((t - (n / SR - .035)) / .035, 0, 1))
    return up * dn ** p * end


def lay(parts, total):
    y = np.zeros(int(total * SR))
    for t, x in parts:
        o = int(t * SR)
        m = min(len(x), len(y) - o)
        y[o:o + m] += x[:m]
    return y


def fin(x, level, over=9.5):
    x = calm(x, over)
    e = np.sqrt(np.maximum(lp(x * x, 18), 0)).max()  # 가장 큰 순간의 크기로 맞춘다
    x = x / e * level
    n, m = int(.004 * SR), int(.012 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m)
    return x


u = lambda x: x / rms(x)

HZ = [200, 283, 400, 566, 800, 1131, 1600, 2263, 3200, 4525, 6400, 9051, 12800]
mk = lambda v: [(0, -60), (110, v[0] - 14)] + list(zip(HZ, v)) + [(17000, v[-1] - 14), (22050, -90)]
# 진짜 눈 녹음의 기울기를 그대로 따른다. 위로 갈수록 완만하게 어두워진다
SOFT = mk([-1, 3, 4, 2, -2, -6, -11.5, -17, -22.5, -28, -34, -41, -50])
CRISP = mk([-6, -1, 2, 2.5, .5, -3, -7.5, -12.5, -18, -24, -30, -36, -44])
THICK = mk([1.5, 4.5, 5, 1.5, -3.5, -9, -15.5, -21.5, -27, -32, -37, -43, -51])
PUFF = mk([2, 5, 5, 1, -4, -10, -17, -23, -28, -33, -38, -44, -52])


def dense(L, d, q):
    """토막마다 알갱이가 촘촘한 자리를 앞에서부터 q만큼 고른다. 너무 드문드문한 자리는 딱딱하게 들린다"""
    out = []
    for x in L:
        n = int(d * SR)
        if len(x) <= n + 200:
            out.append([0.])
            continue
        e = np.sqrt(np.maximum(lp(x * x, 160), 1e-12))
        c = []
        for o in range(0, len(x) - n, 220):
            w = e[o:o + n]
            c.append((np.percentile(w, 15) / np.percentile(w, 97), o / (len(x) - n)))
        c.sort(reverse=True)
        out.append([o for _, o in c[:max(1, int(len(c) * q))]])
    return out


DK, DR = dense(KE, .12, .25), dense(RY, .15, .25)  # 보송한 자리
CR = dense(RY, .15, .60)  # 바삭함이 조금 남은 자리
pickd = lambda D, i: float(D[i % len(D)][int(rng.integers(len(D[i % len(D)])))])


def note(f0, f1, d, att, dec, h2, curve):  # 매끈하고 짧은 음. 음높이가 살짝 미끄러진다
    n = int(d * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (np.clip(t / (d * .75), 0, 1) ** curve)
    p = 2 * np.pi * np.cumsum(f) / SR
    e = np.where(t < att, .5 - .5 * np.cos(np.pi * t / att), np.exp(-(t - att) / dec)) * np.clip((d - t) / (.25 * d), 0, 1) ** 1.5
    return (np.sin(p) + h2 * np.sin(2 * p + .4)) * e


def hum(r, lv, gap):  # 아주 희미한 '뽀'와 '득'의 음높이. 따로 들리지 않고 귀여운 색만 남는다
    return lay([(0, note(560 * r, 760 * r, .085, .022, .026, .06, .8)), (gap + .004, .9 * note(900 * r, 760 * r, .075, .014, .020, .08, .7))], .24) * lv


def even(x, hi=1.55):  # 소리가 잦아드는 꼬리에서 알갱이 하나가 '딱' 하고 튀지 않게, 토막 안의 크기를 고르게 한다
    k = np.hanning(int(.009 * SR))
    m = np.hanning(int(.004 * SR))
    for _ in range(2):
        x = u(x)
        e = np.sqrt(np.convolve(x * x, k / k.sum(), 'same') + 1e-9)
        x = x * np.convolve(np.minimum(1, hi / e), m / m.sum(), 'same')
    return u(x)


def crisp(x, p):  # 1천분의 몇 초짜리 결을 진짜 눈 녹음만큼 또렷하게. 매끈해지면 바람 소리, 끊기면 조개껍질 소리가 된다
    fast = np.sqrt(np.maximum(lp(x * x, 420), 1e-12))
    slow = np.sqrt(np.maximum(lp(x * x, 45), 1e-10))
    return u(x * np.clip(fast / slow, .4, 2.6) ** p)


def grain(L, D, i, d, r, color, shape, hi=1.55, p=.6):  # 녹음 한 토막에 색과 모양을 입힌다
    return crisp(even(tint(cut(L, i, d, r, pickd(D, i)), color), hi), p) * swell(int(d * SR), *shape)


def ppodeuk(i, r=1., gap=.074, d2=.165, g1=.80, pw=.12, tail=.06, s1=(.020, .018, .034), s2=(.016, .022, .046), tone=.15):
    """뽀득: 폭신하게 눌리고(뽀), 보송하게 다져진다(득). 한 숨에 이어지고 고운 가루가 뒤에 남는다"""
    d = gap + d2
    x = lay([(0, g1 * grain(RY, CR, i, min(.14, gap + .06), r, SOFT, s1)), (gap, grain(RY, CR, i + 2, d2, 1.05 * r, SOFT, s2)),
             (0, pw * u(powder(d, SOFT)) * swell(int(d * SR), .030, gap + .02, tail))], d)
    h = hum(r, tone, gap)[:len(x)]
    x[:len(h)] += h * rms(x) * 2
    return x


def brush(i, r=1., d=.25, gap=.060, pw=.35, g1=.8, tail=.06, s1=(.034, .030, .045), s2=(.034, .030, .050), color=SOFT, second=None):
    """사박: 갓 내린 가루눈을 두 번 스치듯"""
    L, D = second or (RY, DR)
    return lay([(0, g1 * grain(RY, DR, i, d - gap, r, color, s1, p=.25)), (gap, grain(L, D, i + 2, d - gap, 1.04 * r, color, s2, p=.25)),
                (0, pw * u(powder(d, color)) * swell(int(d * SR), .030, gap + .03, tail))], d)


def ppodeudeuk(i, r=1., d=.27):
    """뽀드득: 단단한 눈을 꾹. 진짜 녹음의 흐름을 그대로 둔다"""
    a = crisp(even(tint(cut(RY, i, d, r, 0.), SOFT), 1.8), .7) * swell(int(d * SR), .024, .120, .055)
    return lay([(0, a), (.095, .5 * grain(KE, DK, i + 1, .12, 1.03 * r, SOFT, (.018, .030, .036))), (0, .18 * u(powder(d, SOFT)) * swell(int(d * SR), .03, .13, .055))], d)


def pok(i, r=1., d=.25, pw=.30, tail=.07, k=1.1, shape=(.034, .028, .048), color=THICK):
    """폭: 두툼한 눈에 푹"""
    return lay([(0, grain(KE, DK, i, min(d, .15), r, color, shape, p=.4)), (0, k * grain(RY, DR, i, d, r, color, (shape[0] * 1.25, .045, tail), p=.4)),
                (0, pw * u(powder(d, color)) * swell(int(d * SR), .03, .03, tail))], d)


def rolling(k):
    """눈덩이 굴리기: 토막들을 겹쳐 끊기지 않게"""
    T = .56
    L, t = [], 0.
    while t < T - .10:
        d = rng.uniform(.13, .19)
        A, D = (RY, DR) if rng.random() < .6 else (KE, DK)
        L.append((t, grain(A, D, int(rng.integers(5)), d, rng.uniform(.88, 1.02), PUFF if rng.random() < .4 else SOFT, (d * .38, .01, d * .30)) * rng.uniform(.65, 1)))
        t += rng.uniform(.045, .070)
    y = lay(L, T)
    e = np.minimum(1, np.minimum(np.arange(len(y)) / (.07 * SR), (len(y) - np.arange(len(y))) / (.12 * SR)))
    return y * e


def build(lv=.030):
    run = dict(gap=.052, d2=.14, g1=.85, pw=.15, tail=.07, s1=(.016, .016, .030), s2=(.014, .020, .038), tone=.12)
    g = {}
    g['a'] = [fin(ppodeuk(i, j()), lv, 14) for i in range(12)]
    g['ar'] = [fin(ppodeuk(i, 1.06 * j(), **run), lv * .84, 14) for i in range(9)]
    g['b'] = [fin(brush(i, 1.12 * j(), color=CRISP), lv * .78, 11) for i in range(12)]
    g['br'] = [fin(brush(i, 1.14 * j(), .22, .060, .35, 1., .08, (.026, .020, .035), (.026, .020, .040), CRISP), lv * .68, 11) for i in range(9)]
    g['c'] = [fin(ppodeudeuk(i, j()), lv * .98, 15) for i in range(12)]
    g['cr'] = [fin(brush(i, 1.05 * j(), .20, .060, .18, .9, .05, (.022, .030, .040), (.018, .025, .035), SOFT, (KE, DK)), lv * .84, 14) for i in range(9)]
    g['d'] = [fin(pok(i, .94 * j()), lv * 1.12, 12) for i in range(12)]
    g['dr'] = [fin(pok(i, 1.02 * j(), .19, .30, .055, 1.1, (.026, .020, .036)), lv * .95, 12) for i in range(9)]
    g['e'] = [fin(pok(i, .90 * j(.02), .20, .30, .05, .6, (.018, .024, .040), PUFF), .055, 12) for i in range(4)]
    g['squeeze'] = [fin(ppodeuk(i, 1.16 * j(), .046, .12, .85, .20, .05, (.016, .014, .026), (.013, .018, .034), .20), .033, 14) for i in range(5)]
    g['roll'] = [fin(rolling(k), .031, 12) for k in range(6)]
    return g


def save(g, name):
    # 맨 앞의 짧은 신호음으로 mp3가 밀린 만큼을 정확히 잰다
    t = np.arange(int(.002 * SR)) / SR
    mark = .8 * np.sin(2 * np.pi * 1000 * t)
    buf = [mark, np.zeros(int(.12 * SR) - len(mark))]
    pos = int(.12 * SR)
    idx = {}
    gap = np.zeros(int(.03 * SR))
    for k, L in g.items():
        idx[k] = []
        for x in L:
            idx[k].append([round(pos / SR, 4), round(len(x) / SR, 4)])
            buf += [x, gap]
            pos += len(x) + len(gap)
    y = np.clip(np.concatenate(buf), -1, 1)
    w = wave.open(name + '.wav', 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((y * 32767).astype('<i2').tobytes())
    w.close()
    json.dump(idx, open(name + '.json', 'w'), separators=(',', ':'))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', name + '.wav', '-b:a', '128k', name + '.mp3'])


if __name__ == '__main__':
    g = build()
    I = json.load(open(sys.argv[2] + '.json'))
    o = rd(sys.argv[2] + '.wav')
    for k in ('skate', 'santa'):
        g[k] = [o[int(a * SR):int((a + d) * SR)] for a, d in I[k]]
    save(g, sys.argv[3])
    print({k: (len(v), round(len(v[0]) / SR, 3)) for k, v in g.items()})
