# 눈 밟는 소리 합성. 뒤꿈치가 눌리는 '뽀' 와 발끝이 밀고 나가는 '득' 두 덩이로 만든다.
import numpy as np, json, wave
from scipy.signal import butter, sosfilt, sosfiltfilt
SR=32000
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(hi,SR*.49)/(SR/2)],'band',output='sos'),x)
def lerp(a,b,u): return a+(b-a)*u
def grains(out,rng,t0,dur,rate,jit,forms,gain,env,decay=(.0016,.0045),sig=.45):
    """얼음 결합이 하나씩 끊어지는 딸깍임을 촘촘히 깐다"""
    t=0.
    while t<dur:
        u=t/dur; r=lerp(rate[0],rate[1],u)
        t+=max(.0006,(1/r)*(1+rng.normal(0,jit)))
        if t>=dur: break
        a=gain*env(u)*np.exp(rng.normal(0,sig)-sig*sig/2)
        d=rng.uniform(*decay); n=int(d*7*SR); tt=np.arange(n)/SR
        g=np.zeros(n)
        for f0,f1,w in forms:
            f=lerp(f0,f1,u)*np.exp(rng.normal(0,.05))
            g+=w*np.sin(2*np.pi*f*tt+rng.uniform(0,.5))
        g*=np.exp(-tt/d); g+=rng.normal(0,.22,n)*np.exp(-tt/(d*.5))
        i=int((t0+t)*SR); m=min(n,len(out)-i)
        if m>0: out[i:i+m]+=a*g[:m]
def edge(att,rel): return lambda u: min(1,u/att)*min(1,(1-u)/rel)
def powder(out,rng,t0,dur,env,gain,lo=1500,hi=7500):
    """부서진 눈가루가 쓸리는 결. 고르지 않게 까슬까슬해야 한다"""
    n=int(dur*SR); x=bp(rng.normal(0,1,n+400),lo,hi)[400:]
    m=np.abs(sosfilt(butter(1,160/(SR/2),output='sos'),rng.normal(0,1,n)))
    m=(m/m.max())**1.3
    e=np.array([env(k/n) for k in range(n)])
    i=int(t0*SR); k=min(n,len(out)-i); out[i:i+k]+=(gain*x*m*e)[:k]
def thump(out,rng,t0,f,gain,d=.03):
    n=int(d*6*SR); tt=np.arange(n)/SR; x=np.sin(2*np.pi*(f*tt-f*1.6*tt*tt))*np.exp(-tt/d)*np.minimum(1,tt/.004)
    i=int(t0*SR); k=min(n,len(out)-i); out[i:i+k]+=gain*x[:k]
def done(x,peak=.86,lo=55,hi=9500,drive=1.5):
    x=sosfilt(butter(2,lo/(SR/2),'high',output='sos'),x); x=sosfilt(butter(2,hi/(SR/2),output='sos'),x)
    x=x/np.abs(x).max(); x=np.tanh(x*drive)/np.tanh(drive)
    th=np.where(np.abs(x)>.012)[0]; x=x[max(0,th[0]-20):th[-1]+200]; n=160; x[-n:]*=np.linspace(1,0,n); return x/np.abs(x).max()*peak
def step(seed,size=1.,packed=False,fast=False):
    rng=np.random.default_rng(seed); out=np.zeros(int(.62*SR)); p=np.exp(rng.normal(0,.07))/size**.35; k=.62 if fast else 1.
    if packed: k*=.72; p*=1.14
    A=rng.uniform(.105,.125)*k; gap=rng.uniform(.026,.042)*k; B=rng.uniform(.135,.165)*k
    # 뽀: 눌리면서 살짝 올라가는 소리
    grains(out,rng,.004,A,(170*p,300*p),.46,[(500*p,650*p,1),(1080*p,1420*p,.85),(2650*p,3000*p,.32)],1.,edge(.10,.28))
    grains(out,rng,.010,A*.92,(330*p,560*p),.09,[(1000*p,1500*p,1),(2100*p,2700*p,.4)],.42,edge(.25,.3),(.0012,.0026),.25)
    powder(out,rng,0,A*1.15,edge(.08,.5),2.7)
    thump(out,rng,.002,rng.uniform(88,104)*(1 if not packed else 1.25),1.9*size)
    # 사이에 남는 자잘한 부스러짐
    grains(out,rng,A,gap,(80,120),.7,[(1500*p,1700*p,1),(3600*p,3300*p,.5)],.28,lambda u:1.)
    # 득: 발끝이 밀면서 떨어지다가 뚝 끊긴다
    t1=A+gap
    grains(out,rng,t1,B,(310*p,180*p),.42,[(700*p,440*p,1),(1820*p,1450*p,.95),(3300*p,2700*p,.42)],1.12,edge(.12,.07))
    grains(out,rng,t1+.004,B*.9,(640*p,400*p),.085,[(1750*p,1250*p,1),(3000*p,2300*p,.45)],.48,edge(.2,.12),(.0011,.0024),.25)
    powder(out,rng,t1,B*1.25,edge(.1,.45),3.1,1900,8200)
    thump(out,rng,t1+.01,rng.uniform(120,140),.7*size,.018)
    # 발을 뗄 때 흩어지는 알갱이
    grains(out,rng,t1+B,.07*k,(110,40),.8,[(2300*p,2600*p,1),(4300*p,4600*p,.6)],.22,lambda u:(1-u)**1.5,(.0008,.002),.8)
    return done(out)
def squeeze(seed):   # 눈 뭉치는 소리: 꾹꾹
    rng=np.random.default_rng(seed); out=np.zeros(int(.4*SR)); p=np.exp(rng.normal(0,.06))
    for j,(t0,d) in enumerate([(0,.075),(.105,.085)]):
        q=p*(1+.16*j)
        grains(out,rng,t0,d,(230*q,420*q),.16,[(820*q,1080*q,1),(1900*q,2300*q,.7),(3500*q,3700*q,.3)],1,edge(.2,.2)); powder(out,rng,t0,d,edge(.2,.3),1.2,2200,8000)
    return done(out,.7)
def roll(seed):      # 눈덩이 굴러가는 소리: 뽀드드득
    rng=np.random.default_rng(seed); out=np.zeros(int(.62*SR)); p=np.exp(rng.normal(0,.08))*.82; t=0
    while t<.42:
        d=rng.uniform(.045,.085); q=p*rng.uniform(.88,1.15)
        grains(out,rng,t,d,(190*q,300*q) if rng.random()<.6 else (300*q,180*q),.42,[(480*q,560*q,1),(1150*q,1350*q,.8),(2500*q,2700*q,.3)],rng.uniform(.6,1),edge(.25,.3)); t+=d*rng.uniform(.75,1.05)
    powder(out,rng,0,.5,edge(.15,.3),1.5,1200,6500); thump(out,rng,.01,64,1.2,.07); return done(out,.75)
def skate(seed):     # 날이 얼음을 미는 소리: 스으윽
    rng=np.random.default_rng(seed); d=rng.uniform(.36,.46); n=int(d*SR); out=np.zeros(n); u=np.arange(n)/n
    env=np.minimum(1,u/.16)*(1-u)**1.25; x=rng.normal(0,1,n+800)
    a=bp(x,1500,3200)[800:]; b=bp(x,3300,7600)[800:]; c=bp(x,500,1100)[800:]
    rough=1+.55*np.abs(sosfilt(butter(1,240/(SR/2),output='sos'),rng.normal(0,1,n))*7); out=(a*(1-u)*.9+b*(.35+.9*u)+c*.45*(1-u))*env*rough
    f=np.cumsum(lerp(2350,3250,u)*np.exp(rng.normal(0,.05)))/SR; out+=.10*np.sin(2*np.pi*f)*env*rough; return done(out,.7,250,11000,1.2)
def bell(seed):      # 썰매 방울
    rng=np.random.default_rng(seed); n=int(.5*SR); tt=np.arange(n)/SR; out=np.zeros(n)
    for j in range(5):
        t0=rng.uniform(0,.05); f=rng.uniform(2500,3300)
        for r,w,dd in [(1,1,.12),(1.51,.7,.08),(2.13,.5,.06),(2.76,.3,.04)]:
            s=np.maximum(0,tt-t0); out+=w*np.sin(2*np.pi*f*r*s)*np.exp(-s/dd)*(tt>=t0)*rng.uniform(.5,1)
    return done(out,.6,1500,14000,1.05)
G={'walk':[step(100+i,rng_s) for i,rng_s in enumerate([1,1.05,.95,1.08,.97,1.02,.92,1.1,1,.98])],
   'run':[step(200+i,.95,fast=True) for i in range(7)],'hard':[step(300+i,.9,packed=True) for i in range(7)],
   'squeeze':[squeeze(400+i) for i in range(3)],'roll':[roll(500+i) for i in range(6)],'skate':[skate(600+i) for i in range(6)],'bell':[bell(700+i) for i in range(3)]}
buf=[];idx={};pos=0;gap=np.zeros(int(.03*SR))
for k,L in G.items():
    idx[k]=[]
    for x in L:
        idx[k].append([round(pos/SR,4),round(len(x)/SR,4)]); buf+= [x,gap]; pos+=len(x)+len(gap)
y=np.concatenate(buf); y16=(np.clip(y,-1,1)*32767).astype('<i2')
with wave.open('snow.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y16.tobytes())
json.dump(idx,open('snow.json','w'),separators=(',',':')); print(len(y)/SR,'s',{k:[v[1] for v in L] for k,L in idx.items()})
np.savez('g.npz',walk0=G['walk'][0],walk3=G['walk'][3],run0=G['run'][0],hard0=G['hard'][0],squeeze=G['squeeze'][0],roll=G['roll'][0],skate=G['skate'][0],bell=G['bell'][0])
