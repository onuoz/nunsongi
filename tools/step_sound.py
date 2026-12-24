# 진짜 녹음으로 만든 발소리. 원본: Ryding "Footsteps in hard snow" (freesound 94337, CC0), Kenney Impact Sounds (CC0)
import numpy as np,wave,glob,json,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
from fractions import Fraction
SR=44100;W='/home/claude/real/w/'
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
def hp(x,f,o=4): return sosfiltfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def lp(x,f,o=2): return sosfiltfilt(butter(o,f/(SR/2),output='sos'),x)
def bell(x,f,db,q=1.):                       # 한 대역만 올리고 내리는 EQ
    A=10**(db/40);w=2*np.pi*f/SR;a=np.sin(w)/(2*q);b0,b1,b2,a0,a1,a2=1+a*A,-2*np.cos(w),1-a*A,1+a/A,-2*np.cos(w),1-a/A
    return sosfilt([[b0/a0,b1/a0,b2/a0,1,a1/a0,a2/a0]],x)
def pitch(x,r): f=Fraction(1/r).limit_denominator(60); return resample_poly(x,f.numerator,f.denominator)
def comp(x,k=.5):                            # 순간 봉우리만 눌러서 바스락거리는 결을 앞으로 꺼낸다
    e=np.abs(x);e=lp(e,60);e=np.maximum(e,1e-4);return x*(e/e.max())**(-k*.6)
def fade(x,a=.004,b=.05): x=x.copy();n=int(a*SR);m=int(b*SR);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**1.5;return x
def trim(x,t=.035): e=lp(np.abs(x),90);i=np.where(e>t*e.max())[0];return x[max(0,i[0]-60):i[-1]+400]
def norm(x,rms=.17,pk=.92): x=x/np.sqrt((x*x).mean())*rms; m=np.abs(x).max(); return np.tanh(x/m*1.25)/np.tanh(1.25)*min(m,pk) if m>pk else x
R=[rd(f) for f in sorted(glob.glob(W+'default_snow*.wav'))]; K=[rd(f) for f in sorted(glob.glob(W+'footstep_snow*.wav'))]
def hard(x): x=hp(x,210);x=bell(x,520,-3,1.1);x=bell(x,1500,6,.8);x=bell(x,3300,7,.8);x=lp(x,11000);return comp(x,.35)
def squeak(x): x=hp(x,330);x=bell(x,1250,8,1.3);x=bell(x,2500,10,1.);x=bell(x,4800,5,.9);x=lp(x,10500);return comp(x,.5)
def softy(x): x=hp(x,120);x=bell(x,700,3,.9);x=lp(x,4200);return comp(x,.25)
def join(a,b,t,g=1.):                         # 뒤꿈치 뒤에 발끝을 이어 붙인다
    i=int(t*SR);y=np.zeros(max(len(a),i+len(b)));y[:len(a)]+=a;y[i:i+len(b)]+=g*b;return y
F=lambda x:norm(fade(trim(x)))
H=[fade(trim(hard(x))) for x in R];S=[fade(trim(squeak(x))) for x in R];P=[fade(trim(softy(x))) for x in R]+[fade(trim(softy(x)),.002,.06) for x in K]
u=lambda x:x/np.sqrt((x*x).mean())
rng=np.random.default_rng(7);G={}
# 1 뽀득뽀득: 녹음 두 조각을 뒤꿈치와 발끝으로
G['a']=[F(join(u(pitch(S[i][:int(.17*SR)],.90+.03*k)),u(pitch(S[j],1.10-.03*k)),.105+.006*k,1.05)) for k,(i,j) in enumerate([(4,1),(0,2),(2,4),(3,0),(1,3),(4,2),(0,4),(2,1)])]
G['ar']=[F(join(u(pitch(S[i][:int(.12*SR)],1.02)),u(pitch(S[j][:int(.2*SR)],1.18)),.06,1.)) for i,j in [(4,2),(0,4),(2,0),(3,4),(1,2),(4,0)]]
# 2 단단한 눈: 녹음 한 걸음 그대로
G['b']=[F(pitch(H[i],r)) for i,r in [(0,1),(1,1),(2,1),(3,1),(4,1),(0,.92),(1,1.07),(2,.94),(4,1.06)]]
G['br']=[F(pitch(H[i][:int(.24*SR)],1.14)) for i in range(5)]
# 3 폭신한 눈
G['c']=[F(pitch(x,.94)) for x in P];G['cr']=[F(pitch(x[:int(.24*SR)],1.08)) for x in P[:8]]
# 눈 뭉치기, 눈덩이 굴리기도 같은 녹음에서
G['squeeze']=[norm(F(join(u(pitch(S[i][:int(.10*SR)],1.25)),u(pitch(S[j][:int(.11*SR)],1.42)),.085)),.13) for i,j in [(4,2),(0,1),(2,4)]]
def roll(k):
    y=np.zeros(int(.8*SR));t=0
    while t<.46: x=pitch(H[rng.integers(5)][:int(.2*SR)],rng.uniform(.72,.92));x=fade(u(x),.02,.08);i=int(t*SR);y[i:i+len(x)]+=x*rng.uniform(.6,1);t+=rng.uniform(.07,.12)
    return norm(fade(y[:int(.62*SR)],.03,.14),.15)
G['roll']=[roll(k) for k in range(6)]
old=json.load(open('/home/claude/snd/snow.json'));w=wave.open('/home/claude/snd/snow.wav');o=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
for k in('skate','bell'): G[k]=[resample_poly(o[int(a*32000):int((a+d)*32000)],441,320) for a,d in old[k]]
buf=[];idx={};pos=0;gap=np.zeros(int(.03*SR))
for k,L in G.items():
    idx[k]=[]
    for x in L: idx[k].append([round(pos/SR,4),round(len(x)/SR,4)]);buf+=[x,gap];pos+=len(x)+len(gap)
y=np.concatenate(buf);out=wave.open('/home/claude/snd/step.wav','wb');out.setnchannels(1);out.setsampwidth(2);out.setframerate(SR);out.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());out.close()
json.dump(idx,open('/home/claude/snd/step.json','w'),separators=(',',':'));subprocess.run(['ffmpeg','-y','-v','error','-i','/home/claude/snd/step.wav','-b:a','160k','/home/claude/snd/snow.mp3'])
def bal(x):
    X=np.abs(np.fft.rfft(x))**2;fr=np.fft.rfftfreq(len(x),1/SR);b=lambda a,c:10*np.log10(X[(fr>=a)&(fr<c)].sum()/X.sum());return '<250:%.0f 250-1k:%.0f 1-3k:%.0f 3-8k:%.0f'%(b(0,250),b(250,1e3),b(1e3,3e3),b(3e3,8e3))
for k in 'a ar b br c squeeze roll'.split(): print(k,len(G[k]),'길이',[round(len(x)/SR,2) for x in G[k]][:5],bal(G[k][0]),'rms',round(float(np.sqrt((G[k][0]**2).mean())),2),'peak',round(float(np.abs(G[k][0]).max()),2))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,8,figsize=(24,6))
for i,(n,x) in enumerate([('a0',G['a'][0]),('a1',G['a'][1]),('a2',G['a'][2]),('ar0',G['ar'][0]),('b0',G['b'][0]),('b2',G['b'][2]),('c0',G['c'][0]),('roll',G['roll'][0])]): ax[0,i].plot(np.arange(len(x))/SR,x,lw=.4);ax[0,i].set_title(n);ax[1,i].specgram(x+1e-9,NFFT=512,Fs=SR,noverlap=448,cmap='magma',vmin=-120);ax[1,i].set_ylim(0,9000)
plt.tight_layout();plt.savefig('/home/claude/snd/spec2.png',dpi=55)
