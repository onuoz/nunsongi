# 가볍고 귀여운 발소리. 아주 짧은 두 음 '뽀'와 '득'을 부드러운 음으로 새로 만들고, 눈 결은 공기처럼 살짝만 얹는다.
import numpy as np,json,glob,importlib.util,sys,io,contextlib
from scipy.signal import butter,sosfiltfilt
SR=44100;W='/home/claude/real/w/';rng=np.random.default_rng(5)
import wave
def rd(f): w=wave.open(f);c=w.getnchannels();return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,c).mean(1)/32768
hp=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),'high',output='sos'),x)
lp=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),output='sos'),x)
S=[rd(f) for f in sorted(glob.glob(W+'default_snow*.wav'))]
def air(n,a,b):                                        # 눈 결: 고르게 편 뒤 가벼운 윗부분만
    s=S[rng.integers(len(S))];o=int(rng.uniform(.1,.5)*max(1,len(s)-n));x=s[o:o+n];x=np.pad(x,(0,n-len(x)));x=x/np.maximum(lp(np.abs(x),40),2e-3)**.85;x=lp(hp(x,a),b);return x/(np.abs(x).max()+1e-9)
def note(f0,f1,d,att,dec,h2=.16,h3=.03,breath=.0,curve=1.,tail=.35):   # 매끈한 짧은 음. 음높이가 살짝 미끄러진다
    n=int(d*SR);t=np.arange(n)/SR;u=np.clip(t/(d*.75),0,1)**curve;f=f0*(f1/f0)**u;f=f*(1+.006*lp(rng.normal(0,1,n),60)*30)
    p=2*np.pi*np.cumsum(f)/SR;y=np.sin(p)+h2*np.sin(2*p+.4)+h3*np.sin(3*p+1.1)
    e=np.where(t<att,.5-.5*np.cos(np.pi*t/att),np.exp(-(t-att)/dec));e*=np.clip((d-t)/(.25*d),0,1)**1.5
    y=y*e
    if breath: y+=breath*air(n,1800,5200)*e**.7
    return y
def mix(L,tot): y=np.zeros(int(tot*SR));[y.__setitem__(slice(int(t*SR),int(t*SR)+len(x)),y[int(t*SR):int(t*SR)+len(x)]+g*x) for t,x,g in L];return y
def out(x,pk): x=lp(hp(x,260),6500);x=x/np.abs(x).max()*pk;n=int(.002*SR);x[:n]*=np.linspace(0,1,n);m=int(.008*SR);x[-m:]*=np.linspace(1,0,m);return x
j=lambda s=.035:float(np.exp(rng.normal(0,s)))
# 뽀: 동그랗게 올라가는 음. 득: 살짝 높은 데서 톡 닫히는 음
bbo=lambda k,b=.28:note(560*k,800*k,.075,.010,.020,.14,.02,b,.8)
deuk=lambda k,b=.34:note(930*k,720*k,.060,.004,.013,.20,.05,b,.7)
def G():
    g={}
    g['a']=[out(mix([(0,bbo(p:=j()),.85),(.072,deuk(p*j(.02)),1.)],.145),.20) for _ in range(8)]
    g['ar']=[out(mix([(0,bbo(p:=1.06*j(),.2),.7),(.050,deuk(p),1.)],.115),.17) for _ in range(6)]
    pop=lambda k:note(430*k,900*k,.070,.005,.015,.08,.0,.08,1.3)                                          # 물방울처럼 뽁
    g['b']=[out(mix([(0,pop(j(.06)),1.)],.08),.20) for _ in range(8)];g['br']=[out(mix([(0,pop(1.1*j(.06)),1.)],.08),.17) for _ in range(6)]
    def saf(d,a,b): n=int(d*SR);t=np.arange(n)/n;return air(n,a,b)*np.sin(np.pi*t**.55)**2
    g['c']=[out(mix([(0,saf(.075,1500,4600),.55),(.060,saf(.075,1900,5200),.8)],.145),.095) for _ in range(8)];g['cr']=[out(mix([(0,saf(.075,1700,5000),1.)],.085),.085) for _ in range(6)]
    puf=lambda k:note(300*k,235*k,.10,.012,.022,.10,.0,0)
    def pok(k): return mix([(0,puf(k),1.),(0,saf(.085,900,2600),.30)],.11)
    g['d']=[out(pok(j(.05)),.24) for _ in range(8)];g['dr']=[out(pok(1.1*j(.05)),.20) for _ in range(6)]
    g['squeeze']=[out(mix([(0,bbo(1.3*j()),.8),(.06,deuk(1.35*j()),1.)],.13),.16) for _ in range(3)]
    def roll():
        L=[];t=0.
        while t<.36: L.append((t,saf(.09,900,3000),rng.uniform(.5,.8)));t+=rng.uniform(.045,.07)
        L.append((rng.uniform(.03,.1),bbo(.8*j(),.1),.32));L.append((rng.uniform(.2,.28),deuk(.8*j(),.1),.28));return out(mix(L,.5),.12)
    g['roll']=[roll() for _ in range(6)]
    return g
if __name__=='__main__':
    g=G();old=json.load(open('soft.json'));o=rd('soft.wav')
    for k in('skate','santa'): g[k]=[o[int(a*SR):int((a+d)*SR)] for a,d in old[k]]
    buf=[];idx={};pos=0;gap=np.zeros(int(.03*SR))
    for k,L in g.items():
        idx[k]=[]
        for x in L: idx[k].append([round(pos/SR,4),round(len(x)/SR,4)]);buf+=[x,gap];pos+=len(x)+len(gap)
    y=np.concatenate(buf);w=wave.open('light.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close();json.dump(idx,open('light.json','w'),separators=(',',':'))
    import subprocess;subprocess.run(['ffmpeg','-y','-v','error','-i','light.wav','-b:a','160k','light.mp3'])
