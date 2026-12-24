# 듣기 좋은 뽀득 소리. 실제 눈 녹음의 결은 남기고, 날카로운 고음과 튀는 봉우리를 깎고, '뽀'와 '득'의 입모양(공명)을 입힌다.
# 재료: Ryding "Footsteps in hard snow"(CC0), Kenney Impact Sounds / RPG Audio(CC0). 방울과 첼레스타: MuseScore General 음원(MIT)
import numpy as np,wave,glob,json,subprocess,mido
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
from fractions import Fraction
SR=44100;W='/home/claude/real/w/'
def rd(f): w=wave.open(f);c=w.getnchannels();return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,c).mean(1)/32768
hp=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),'high',output='sos'),x)
lp=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),output='sos'),x)
def pitch(x,r): f=Fraction(1/r).limit_denominator(60);return resample_poly(x,f.numerator,f.denominator)
u=lambda x:x/(np.sqrt((x*x).mean())+1e-9)
def flat(x,k=.8): e=np.maximum(lp(np.abs(x),35),1e-4);return x/e**k                 # 튀는 봉우리를 눌러 고르게
def env(n,a,r,hold=0.): t=np.arange(n)/n;e=np.where(t<a,.5-.5*np.cos(np.pi*t/a),1);d=t>a+hold;e[d]=(.5+.5*np.cos(np.pi*(t[d]-a-hold)/(1-a-hold)))**r;return e
def reso(x,f0,f1,q):                                                                  # 움직이는 공명 하나
    n=len(x);y=np.zeros(n);x1=x2=y1=y2=0.
    for i in range(n):
        if i%32==0: f=f0*(f1/f0)**(i/n);w=2*np.pi*f/SR;al=np.sin(w)/(2*q);a0=1+al;b=al/a0;c1=-2*np.cos(w)/a0;c2=(1-al)/a0
        v=b*x[i]-b*x2-c1*y1-c2*y2;x2=x1;x1=x[i];y2=y1;y1=v;y[i]=v
    return y
S=[u(flat(hp(rd(f),160))) for f in sorted(glob.glob(W+'default_snow*.wav'))]
C=[rd(W+'creak%d.wav'%i) for i in(1,2,3)]
SQ=[u(C[0][int(.33*SR):int(.44*SR)]),u(C[1][int(.50*SR):int(.60*SR)]),u(C[2][int(.05*SR):int(.17*SR)]),u(C[1][int(.0*SR):int(.09*SR)])]
rng=np.random.default_rng(11)
def cut(L,i,n,r=1.): x=pitch(L[i%len(L)],r);o=int(rng.uniform(0,max(1,len(x)-n)*.6)) if len(x)>n else 0;x=x[o:o+n];return np.pad(x,(0,n-len(x)))
def ppo(i,d,p,sq):                 # 뽀: 동그랗게 눌리며 살짝 올라간다
    n=int(d*SR);x=cut(S,i,n,.86*p);y=u(reso(x,430*p,600*p,3.2))+.75*u(reso(x,900*p,1200*p,4.))+.16*u(lp(hp(x,1500),3200));y=u(y)*env(n,.30,1.5)
    if sq: z=cut(SQ,i,n,.62*p)*env(n,.35,2.2);y=y+sq*u(lp(z,2600))*env(n,.4,1.8)
    return y
def deuk(i,d,p,sq):                # 득: 조금 높게 시작해 짧게 닫힌다
    n=int(d*SR);x=cut(S,i+2,n,1.02*p);y=u(reso(x,620*p,440*p,3.2))+.95*u(reso(x,1650*p,1350*p,4.5))+.22*u(lp(hp(x,1800),3800));y=u(y)*env(n,.18,1.1,.22)
    if sq: z=cut(SQ,i+1,n,.88*p);y=y+sq*u(lp(z,3200))*env(n,.3,1.6)
    return y
def put(L,tot): y=np.zeros(int(tot*SR));[y.__setitem__(slice(int(t*SR),int(t*SR)+len(x)),y[int(t*SR):int(t*SR)+len(x)]+g*x) for t,x,g in L];return y
def fin(x,rms,top=5200): x=lp(hp(x,140),top,2);x=u(x)*rms;m=np.abs(x).max();lim=rms*4.2;x=np.where(np.abs(x)>lim*.6,np.sign(x)*(lim*.6+lim*.4*np.tanh((np.abs(x)-lim*.6)/(lim*.4))),x);n=int(.012*SR);x[:n//3]*=np.linspace(0,1,n//3);x[-n:]*=np.linspace(1,0,n);return x
G={}
v=lambda k:np.exp(rng.normal(0,.045))
G['a']=[fin(put([(0,ppo(i,.115,v(i),.34),.9),(.105,deuk(i,.12,v(i),.42),1.)],.25),.075) for i in range(9)]
G['ar']=[fin(put([(0,ppo(i,.075,1.08*v(i),.30),.8),(.06,deuk(i,.085,1.1*v(i),.40),1.)],.16),.070) for i in range(7)]
G['b']=[fin(put([(0,ppo(i,.12,.92*v(i),0),1.),(.10,deuk(i,.13,.90*v(i),0),.75)],.25),.080,3600) for i in range(9)]
G['br']=[fin(put([(0,ppo(i,.08,v(i),0),1.),(.06,deuk(i,.085,v(i),0),.7)],.16),.075,3600) for i in range(7)]
def sab(i,d,p): n=int(d*SR);x=cut(S,i,n,1.1*p);y=u(lp(hp(x,700),4200))*env(n,.22,1.7);return y
G['c']=[fin(put([(0,sab(i,.12,v(i)),.7),(.085,sab(i+3,.13,1.08*v(i)),1.)],.23),.055,4600) for i in range(9)]
G['cr']=[fin(put([(0,sab(i,.12,1.06*v(i)),1.)],.13),.055,4600) for i in range(7)]
G['squeeze']=[fin(put([(0,ppo(i,.07,1.25,.45),.9),(.075,deuk(i,.08,1.3,.5),1.)],.17),.060) for i in range(3)]
def roll(k):
    L=[];t=0.
    while t<.44: d=rng.uniform(.09,.13);L.append((t,(ppo if rng.random()<.6 else deuk)(int(rng.integers(5)),d,rng.uniform(.72,.9),.22),rng.uniform(.6,1)));t+=d*rng.uniform(.6,.85)
    return fin(put(L,.62),.060,3400)
G['roll']=[roll(k) for k in range(6)]
old=json.load(open('snow.json'));o=rd('snow.wav') if wave.open('snow.wav').getframerate()==SR else resample_poly(rd('snow.wav'),441,320)
G['skate']=[lp(o[int(a*SR):int((a+d)*SR)],6000)*.8 for a,d in old['skate']]
# ── 산타: 실제 썰매 방울 녹음을 말발굽 박자로 흔들고, 첼레스타로 징글벨 첫 소절을 얹는다
bt=60/172
mel=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(79,1),(79,1),(77,1),(74,1),(72,4)];t=.05+4*bt;me=[]
for n,l in mel: me.append((t,n,62 if l>=1 else 54,l*bt*.95));t+=l*bt
def mid(path,ev,ch,prog=None):
    m=mido.MidiFile(ticks_per_beat=1000);T=mido.MidiTrack();m.tracks.append(T);T.append(mido.MetaMessage('set_tempo',tempo=1000000))
    if prog is not None: T.append(mido.Message('program_change',channel=ch,program=prog))
    L=[];[L.extend([(s,1,n,int(v)),(s+d,0,n,0)]) for s,n,v,d in ev];L.sort();p=0
    for s,on,n,v in L: T.append(mido.Message('note_on' if on else 'note_off',channel=ch,note=n,velocity=v,time=int(round((s-p)*1000))));p=s
    m.save(path)
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
def syn(ev,ch,prog,out): mid('t.mid',ev,ch,prog);subprocess.run(['fluidsynth','-ni','-R','1','-C','0','-o','synth.reverb.room-size=0.6','-o','synth.reverb.level=0.5','-g','1','-r','44100','-F',out,SF,'t.mid'],capture_output=True);return rd(out)
h=rd('jb_ms.wav');h=h[int(.1*SR):int(1.2*SR)];c=syn(me,0,8,'sc.wav');n=int(14.2*SR);c=np.pad(c,(0,n))[:n];b=np.zeros(n+SR*2)
for i in range(33):                                   # 방울은 박자마다 한 번씩만 톡, 금방 잦아든다
    g=[1,.30,.62,.34][i%4]*rng.uniform(.9,1.08);z=lp(pitch(h,.84*rng.uniform(.985,1.015)),5200);z=z*np.exp(-np.arange(len(z))/SR/(.085+.05*g));k=int((.05+i*bt)*SR);b[k:k+len(z)]+=g*z
b=b[:n];mx=.34*b/np.abs(b).max()+.95*c/np.abs(c).max();f=int(1.2*SR);mx[-f:]*=np.linspace(1,0,f)**2;G['santa']=[mx/np.abs(mx).max()*.6]
buf=[];idx={};pos=0;gap=np.zeros(int(.03*SR))
for k,L in G.items():
    idx[k]=[]
    for x in L: idx[k].append([round(pos/SR,4),round(len(x)/SR,4)]);buf+=[x,gap];pos+=len(x)+len(gap)
y=np.concatenate([np.zeros(0)]+buf);
def wr(p,y): w=wave.open(p,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
wr('soft.wav',y);json.dump(idx,open('soft.json','w'),separators=(',',':'));subprocess.run(['ffmpeg','-y','-v','error','-i','soft.wav','-b:a','160k','soft.mp3'])
def info(x):
    X=np.abs(np.fft.rfft(x))**2;fr=np.fft.rfftfreq(len(x),1/SR);b=lambda a,c:10*np.log10(X[(fr>=a)&(fr<c)].sum()/X.sum()+1e-9);return 'rms %.3f peak %.2f 무게중심 %d Hz | <300:%.0f 300-1k:%.0f 1-2.5k:%.0f 2.5-5k:%.0f >5k:%.0f'%(np.sqrt((x*x).mean()),np.abs(x).max(),(np.sqrt(X)*fr).sum()/np.sqrt(X).sum(),b(0,300),b(300,1e3),b(1e3,2500),b(2500,5000),b(5000,2e4))
for k in 'a b c ar squeeze roll santa'.split(): print(k,info(G[k][0]))
p=json.load(open('step.json'));q=rd('step.wav');a,d=p['b'][0];print('지난번 단단한 눈',info(q[int(a*SR):int((a+d)*SR)]));a,d=p['a'][0];print('지난번 뽀득',info(q[int(a*SR):int((a+d)*SR)]))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,7,figsize=(24,6))
for i,(nm,x) in enumerate([('a0',G['a'][0]),('a3',G['a'][3]),('b0',G['b'][0]),('c0',G['c'][0]),('ar0',G['ar'][0]),('roll',G['roll'][0]),('santa',G['santa'][0])]): ax[0,i].plot(np.arange(len(x))/SR,x,lw=.4);ax[0,i].set_title(nm);ax[1,i].specgram(x+1e-9,NFFT=512 if i<6 else 2048,Fs=SR,noverlap=448,cmap='magma',vmin=-130);ax[1,i].set_ylim(0,7000)
plt.tight_layout();plt.savefig('spec3.png',dpi=52)
