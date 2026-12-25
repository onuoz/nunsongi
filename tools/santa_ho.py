# 산타 웃음소리 "호! 호! 호!" 하늘 멀리서 울리는 느낌으로 다듬는다
# 재료: Kokoro 82M 음성 모델(Apache 2.0)의 산타 목소리와 낮은 남자 목소리를 섞어 만든 소리
# 쓰는 법: python3 santa_ho.py 모델.onnx 목소리폴더   (npm의 kokoro-q8-shards 여섯 조각을 이은 파일과 kokoro-js의 voices 폴더)
import sys,wave,subprocess,json
import numpy as np,onnxruntime as ort
from fractions import Fraction
from scipy.signal import butter,sosfiltfilt,resample_poly,fftconvolve
V={'!':5,'?':6,',':3,'.':4,'…':10,' ':16,'O':31,'h':50,'o':57,'ʊ':135,'ˈ':156,'ˌ':157,'ː':158,'ə':83,'ɔ':76,'u':63,'w':65,'ʌ':138,'m':55,'ɹ':123,'ɪ':102,'s':61,'k':53,'ɛ':86,'ɚ':85,'~':16}
S=ort.InferenceSession(sys.argv[1],providers=['CPUExecutionProvider'])
def voice(n): return np.fromfile(sys.argv[2]+'/%s.bin'%n,'<f4').reshape(-1,1,256)
def say(ph,mix,speed=1.):
    ids=[V[c] for c in ph];st=sum(w*voice(n)[len(ids)] for n,w in mix.items())/sum(mix.values())
    I=S.get_inputs();f={I[0].name:np.array([[0,*ids,0]],np.int64),I[1].name:st.astype(np.float32),I[2].name:np.array([speed],np.float32)}
    return S.run(None,f)[0].reshape(-1)
SR=44100;rng=np.random.default_rng(24)
def filt(x,f,k,o=2): return sosfiltfilt(butter(o,f/(SR/2),k,output='sos'),x)
def deep(x,r):  # 조금 느리고 낮게: 몸집이 커진다
    f=Fraction(147,80)*Fraction(1/r).limit_denominator(50);return resample_poly(x,f.numerator,f.denominator)
def trim(x):
    e=np.sqrt(np.convolve(x*x,np.ones(441)/441,'same'));i=np.where(e>.02*e.max())[0];x=x[max(0,i[0]-400):i[-1]+1500];n=600;x[:200]*=np.linspace(0,1,200);x[-n:]*=np.linspace(1,0,n);return x
def even(x,p=.22):  # 세 번의 '호'가 고르게 들리도록 큰 곳만 살짝 누른다
    k=np.hanning(int(.12*SR));e=np.sqrt(np.convolve(x*x,k/k.sum(),'same')+1e-7);return x*(e/e.max())**(-p)*(1/(1+(.03*e.max()/e)**4))
def warm(x):  # 가슴 울림은 살리고 치찰음과 디지털 티는 덜어 낸다
    x=filt(x,75,'high');lo=filt(x,260,'low');hi=filt(x,3200,'high');return filt(x+.35*lo-.45*hi,6800,'low')
def sky(x,wet=.07):  # 겨울 밤하늘: 산에 부딪혀 돌아오는 메아리 두 번과 옅은 잔향
    T=1.7;n=int(T*SR);t=np.arange(n)/SR;h=rng.standard_normal(n)*np.exp(-t/.26)*np.clip(t/.03,0,1);h=filt(h,2300,'low');h=filt(h,180,'high');h/=np.sqrt((h*h).sum())
    for d,g in ((.27,.15),(.54,.06)):
        k=int(d*SR);b=np.hanning(160);h[k:k+160]+=g/wet*b/np.sqrt((b*b).sum())*1.0
    w=fftconvolve(x,h);y=np.concatenate([x,np.zeros(len(w)-len(x))]);w=filt(w,2600,'low');return y+wet*w
def make(ph,mix,sp,r): return sky(warm(even(trim(deep(say(ph,mix,sp).astype(float),r)))))
MIX={'am_santa':1,'am_onyx':1,'am_fenrir':1};TAKES=[("hˈOː! hˈOː! hˈOː!",MIX,.72,.92),("hˈO! hˈO! hˈO!",MIX,.74,.945)]
def save(n,x):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    L=[];I=[];p=.05
    for a in TAKES:
        x=make(*a);x=x/np.abs(x).max()*.8;e=np.sqrt(np.convolve(x*x,np.ones(2205)/2205,'same'));k=np.where(e>.004)[0][-1];x=x[:min(len(x),k+2000)];x[-3000:]*=np.linspace(1,0,min(3000,len(x)))[:3000];I.append([round(p,3),round(len(x)/SR,3)]);L+=[x,np.zeros(int(.12*SR))];p+=len(x)/SR+.12
    y=np.concatenate([np.zeros(int(.05*SR))]+L);save('ho.wav',y);json.dump(I,open('ho.json','w'))
    subprocess.run(['ffmpeg','-y','-v','error','-i','ho.wav','-b:a','96k','ho.mp3'],check=True);print(I,round(len(y)/SR,2),'초')
