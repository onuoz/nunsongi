# 가벼운 눈 발소리. 진짜 눈 녹음의 알갱이(뽀드득의 결)는 그대로 살리고, 묵직한 저음과 쉬익 하는 바탕 잡음만 뺀다. 작은 발처럼 살짝 높게.
# 재료: Ryding "Footsteps in hard snow"(CC0), Kenney Impact Sounds(CC0)
import numpy as np,json,glob,wave,subprocess,sys
from scipy.signal import butter,sosfiltfilt,resample_poly,stft,istft
from scipy.ndimage import median_filter
from fractions import Fraction
sys.path.insert(0,'/home/claude/snd')
from light import note,rd,hp,lp,SR,W
rng=np.random.default_rng(8)
def pitch(x,r): f=Fraction(1/r).limit_denominator(60);return resample_poly(x,f.numerator,f.denominator)
def dehiss(x,k=1.6):                                   # 늘 깔리는 잡음은 빼고 톡톡 튀는 알갱이만 남긴다
    n=512;f,t,Z=stft(np.pad(x,(n,n)),SR,nperseg=n,noverlap=n*7//8);M=np.abs(Z);bed=median_filter(M,(1,31));g=np.clip((M-k*bed)/(M+1e-9),0,1);g=.12+.88*g;_,y=istft(Z*g,SR,nperseg=n,noverlap=n*7//8);return y[n:n+len(x)]
def trim(x): e=np.sqrt(lp(x*x,60).clip(0));i=np.where(e>e.max()*.12)[0];return x[max(0,i[0]-200):i[-1]+400]
RY=[trim(hp(rd(f),500)) for f in sorted(glob.glob(W+'default_snow*.wav'))];KE=[trim(hp(rd(f),500)) for f in sorted(glob.glob(W+'footstep_snow*.wav'))]
def soften(x,p=.72): e=np.sqrt(lp(x*x,180).clip(1e-9));e=e/e.max();return x*e**(p-1)*(e>.002)          # 가장 튀는 알갱이만 조금 눌러 귀에 덜 꽂히게
def hump(n,a,p,q=1.5): t=np.arange(n)/n;return np.where(t<a,.5-.5*np.cos(np.pi*t/a),(.5+.5*np.cos(np.pi*(t-a)/(1-a)))**q)*p
def seg(L,i,dur,r,off=None):
    x=pitch(L[i%len(L)],r);n=int(dur*SR);o=int((rng.uniform(.0,.35) if off is None else off)*max(0,len(x)-n));x=x[o:o+n];return np.pad(x,(0,n-len(x)))
nz=lambda x:x/(np.abs(x).max()+1e-9)
def step(L,i,r,d1,d2,g1,g2,lo,hi,k,L2=None):                   # 뽀(누름) 다음 득(눌린 눈이 부서짐)
    a=nz(dehiss(seg(L,i,d1,r*.93,.05),k))*hump(int(d1*SR),.35,g1,1.3);b=nz(dehiss(seg(L2 or L,i+2,d2,r*1.08,.45),k))*hump(int(d2*SR),.16,g2,1.4)
    n=len(a)+len(b)-int(.018*SR);y=np.zeros(n);y[:len(a)]+=a;y[n-len(b):]+=b;y=soften(y);return lp(hp(y,lo),hi)
def add(y,t,x,g): o=int(t*SR);n=min(len(x),len(y)-o);y[o:o+n]+=g*x[:n];return y
def out(x,rms):
    n=int(.003*SR);m=int(.02*SR);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**1.5
    e=np.sqrt(lp(x*x,25).clip(0)).max();x=x/e*rms;L=rms*3.4;return np.tanh(x/L)*L
j=lambda s=.04:float(np.exp(rng.normal(0,s)))
cute=lambda k,g:(note(620*k,820*k,.07,.010,.020,.10,0,0,.8)*g,note(980*k,780*k,.055,.004,.012,.12,0,0,.7)*g)
if __name__=='__main__':
    g={}
    def A(i):                                          # 뽀득뽀득: 눈 알갱이가 주인공, 귀여운 음은 아래에 살짝
        r=1.28*j();y=step(KE,i,r,.100,.115,.8,1.,520,3300,1.4,RY);u,v=cute(r/1.28,.20);y=nz(y);add(y,.012,u,1);add(y,.098,v,1);return y
    g['a']=[out(A(i),.056) for i in range(10)]
    g['ar']=[out(nz(step(KE,i,1.40*j(),.065,.08,.65,1.,600,3500,1.4,RY)),.048) for i in range(8)]
    g['b']=[out(nz(step(KE,i,1.18*j(),.10,.115,.8,1.,480,3400,1.1)),.058) for i in range(10)]              # 사박사박: 갓 내린 눈
    g['br']=[out(nz(step(KE,i,1.32*j(),.065,.08,.6,1.,560,3600,1.1)),.050) for i in range(8)]
    def Cc(i): r=1.12*j();y=step(RY,i,r,.13,.17,.8,1.,460,3000,1.7);return nz(y)                          # 뽀드득: 조금 더 꾹 눌러 밟는 느낌
    g['c']=[out(Cc(i),.054) for i in range(10)];g['cr']=[out(nz(step(RY,i,1.26*j(),.08,.10,.7,1.,540,3200,1.7)),.047) for i in range(8)]
    I=json.load(open('light.json'));o=rd('light.wav');cp=lambda k:[o[int(a*SR):int((a+d)*SR)] for a,d in I[k]]
    g['d'],g['dr']=cp('b'),cp('br');g['e']=cp('d')[:4]
    g['squeeze']=[out(nz(step(RY,i,1.5*j(),.06,.07,.8,1.,620,3600,1.4)),.050) for i in range(4)]
    def roll():
        y=np.zeros(int(.52*SR));t=0
        while t<.40: d=rng.uniform(.10,.14);add(y,t,nz(dehiss(seg(RY,int(rng.integers(5)),d,rng.uniform(.95,1.1)),1.3))*hump(int(d*SR),.4,1),rng.uniform(.5,1));t+=rng.uniform(.06,.09)
        return out(lp(hp(soften(y),380),2800),.042)
    g['roll']=[roll() for _ in range(6)];g['skate'],g['santa']=cp('skate'),cp('santa')
    buf=[];idx={};pos=0;gap=np.zeros(int(.03*SR))
    for k,L in g.items():
        idx[k]=[]
        for x in L: idx[k].append([round(pos/SR,4),round(len(x)/SR,4)]);buf+=[x,gap];pos+=len(x)+len(gap)
    y=np.concatenate(buf);w=wave.open('snowy.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close();json.dump(idx,open('snowy.json','w'),separators=(',',':'))
    subprocess.run(['ffmpeg','-y','-v','error','-i','snowy.wav','-b:a','160k','snowy.mp3'])
