# 원화를 재서 만든 조각. 부위마다 거리함수(SDF)로 빚고, 표면을 뽑아 뼈대 무게를 입힌다.
import numpy as np, struct, base64, json
from skimage.measure import marching_cubes
import fast_simplification as fs
V=lambda *a:np.array(a,float)
def ln(p):return np.sqrt((p*p).sum(-1))
def ell(p,c,r): q=(p-V(*c)); r=V(*r); k0=ln(q/r); k1=ln(q/(r*r)); return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(p,c,r): return ln(p-V(*c))-r
def cap(p,a,b,ra,rb):
    a,b=V(*a),V(*b); ab=b-a; h=np.clip(((p-a)@ab)/(ab@ab),0,1); return ln(p-a-h[...,None]*ab)-(ra+(rb-ra)*h)
def rbox(p,c,h,r): q=np.abs(p-V(*c))-V(*h)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)          # a 에서 b 를 부드럽게 파낸다
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
sx=lambda p:np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1)
# ── 얼굴
def skin(p):
    q=sx(p); d=ell(p,(0,1.238,.012),(.206,.196,.188)); d=su(d,sph(q,(.088,1.180,.105),.098),.07); d=su(d,ell(p,(0,1.10,.09),(.07,.05,.07)),.06)
    return su(d,ell(p,(0,1.206,.206),(.024,.021,.022)),.012)
# ── 머리카락: 이마로 흘러내린 가닥
LOCK=[(-.172,1.262,.6,.036),(-.128,1.290,.55,.042),(-.080,1.312,.5,.043),(-.030,1.298,.35,.046),(.022,1.318,.3,.044),(.070,1.300,.45,.045),(.120,1.296,.5,.042),(.168,1.258,.6,.036)]
def hair(p):
    d=np.full(p.shape[:-1],9.); cc=V(0,1.238,.012); rr=V(.214,.206,.196)
    for x,y,k,r in LOCK:
        pts=[]
        for t in np.linspace(0,1,5):
            X=x*(k+(1-k)*t**.8); Y=1.455+(y-1.455)*t**1.25; u=1-((X/rr[0])**2+((Y-cc[1])/rr[1])**2); Z=cc[2]+rr[2]*np.sqrt(max(u,.02)); pts.append((X,Y,Z+.006*(1-t)))
        e=np.full(p.shape[:-1],9.)
        for i in range(4): e=np.minimum(e,cap(p,pts[i],pts[i+1],r*(1-.62*(i/4)**1.6),r*(1-.62*((i+1)/4)**1.6)))
        d=su(d,e,.007)
    s=ell(p,(0,1.245,.0),(.214,.208,.196)); s=np.maximum(s,1.375-p[...,1]); d=su(d,s,.02)
    q=sx(p); return su(d,cap(q,(.185,1.30,.06),(.180,1.13,.075),.034,.015),.01)
# ── 모자
def hood(p,quilt=True):
    d=ell(p,(0,1.285,-.045),(.282,.285,.262)); d=su(d,cap(p,(0,1.46,-.055),(0,1.650,-.075),.165,.030),.09); d=su(d,cap(p,(0,1.05,-.05),(0,1.12,-.05),.19,.21),.06)
    if quilt:
        a=np.arctan2(p[...,0],-(p[...,2]+.045)); y=p[...,1]; row=np.floor((y-1.02)/.125)
        d=d-.0075*pil((y-1.02)/.125)*pil(a/(TAU/12)+.5*(row%2))
    t=np.sqrt((p[...,0]/.214)**2+((p[...,1]-1.262)/.222)**2)-1; t=np.maximum(t*.2,-(p[...,2]+.10)); d=ss(d,t,.02)
    return np.maximum(d,p[...,2]-.118)
TAU=np.pi*2
def pil(u): u=np.abs(u-np.floor(u)-.5)*2; return .5+.5*np.cos(np.pi*u)**1  if False else (1-u**4)          # 누빔 한 칸이 볼록하게 부푼 모양
def RY(y): return np.interp(y,[.36,.44,.56,.70,.82,.90,.955,1.0,1.03],[.292,.288,.276,.254,.232,.212,.178,.128,.09])
def coat(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.sqrt(x*x+(z/.86)**2); a=np.arctan2(x,z); row=np.floor((y-.40)/.118)
    b=(r-RY(y))*.86; b=np.maximum(b,np.maximum(.405-y,y-1.02))
    qb=.0105*pil((y-.40)/.118)*pil(a/(TAU/13)+.5*(row%2)); b=b-qb
    ax=np.abs(x); q=sx(p); s=cap(q,(.13,.905,0),(.515,.885,0),.112,.099); qs=.0105*pil((ax-.205)/.083); s=s-qs*st(.17,.24,ax); s=np.maximum(s,ax-.535)
    d=su(b,s,.055)
    # 앞여밈 선
    f=np.where(z>0,np.exp(-((x-.012)/.006)**2),0)*.006*st(.98,.9,y); return d+f
# ── 털 (심지 모양. 털 자체는 화면에서 겹겹이 자란다)
def loop(p,n=48):
    t=np.linspace(0,TAU,n+1); d=np.full(p.shape[:-1],9.)
    P=np.stack([.258*np.sin(t),1.272+.262*np.cos(t),.112-.012*np.cos(t)],-1); w=.050-.010*st(-.3,-1,np.cos(t))
    for i in range(n): d=np.minimum(d,cap(p,P[i],P[i+1],w[i],w[i+1]))
    return d
def torY(p,c,R,rz,t,h=1.): q=p-V(*c); r=np.sqrt(q[...,0]**2+(q[...,2]/rz)**2)-R; return np.sqrt((r*(.5+.5*rz))**2+(q[...,1]/h)**2)-t
def fur(p):
    q=sx(p); d=loop(p); d=np.minimum(d,sph(p,(0,1.700,-.078),.058)); d=np.minimum(d,torY(p,(0,.425,0),.262,.87,.044,1.25))
    c=q-V(.545,.885,0); r=np.sqrt(c[...,1]**2+c[...,2]**2)-.070; d=np.minimum(d,np.sqrt((c[...,0]/1.15)**2+r*r)-.036)
    return np.minimum(d,torY(q,(.152,.262,-.004),.058,1.,.031,1.05))
# ── 목도리와 벙어리장갑
def scarf(p):
    a=np.arctan2(p[...,0],p[...,2]); q=p-V(0,0,.012); d=torY(q,(0,1.043+0,0),.142,.98,.053,.92); q2=q.copy(); q2[...,1]=q2[...,1]-.012*np.sin(a); d=su(d,torY(q2,(0,.972,0),.176,.94,.050,.98),.012)
    y=p[...,1]; zc=.178+(1.0-y)*.215-.02*st(.95,1.03,y); t=p.copy(); t[...,2]=t[...,2]-zc+.03*((p[...,0]+.118)/.09)**2; k=rbox(t,(-.118,.835,0),(.086,.185,.021),.02); return np.minimum(d,k)
def mitt(p): q=sx(p); d=ell(q,(.640,.882,0),(.088,.052,.062)); return su(d,cap(q,(.602,.888,.040),(.650,.900,.082),.024,.021),.018)
# ── 장화, 다리, 토글
def boot(p):
    q=sx(p); X=.158; d=cap(q,(X-.004,.13,-.012),(X-.006,.25,-.012),.078,.070); d=su(d,ell(q,(X+.004,.062,.045),(.086,.080,.132)),.045); d=su(d,ell(q,(X,.05,-.045),(.076,.07,.07)),.04)
    f=np.minimum(ell(q,(X+.004,.03,.045),(.094,.2,.142)),ell(q,(X,.03,-.045),(.083,.2,.08))); sole=np.maximum(f,q[...,1]-.030); d=su(d,sole,.006)
    # 신발끈 주름
    d=d-.006*np.exp(-((q[...,1]-.135)/.010)**2)*st(.02,.06,q[...,2])-.006*np.exp(-((q[...,1]-.175)/.010)**2)*st(.02,.05,q[...,2]); return np.maximum(d,-q[...,1])
def leg(p): return cap(sx(p),(.122,.47,0),(.150,.24,-.004),.066,.056)
def togg(p):
    d=np.full(p.shape[:-1],9.)
    for y in (.800,.640):
        z=RY(y)*.86+.012
        d=np.minimum(d,cap(p,(.022,y+.030,z+.010),(.022,y-.030,z+.010),.0145,.0145))
        for x in (-.052,.096): zz=np.sqrt(max(RY(y)**2-x*x,0))*.86+.010; d=np.minimum(d,ell(p,(x,y,zz),(.026,.026,.011))); d=np.minimum(d,cap(p,(x,y,zz+.003),(.022,y,z+.006),.0065,.0065))
    return d
PARTS=[('skin',skin,0,.0125,(-.26,1.0,-.2),(.26,1.46,.25),1500),('coat',coat,1,.0085,(-.57,.38,-.32),(.57,1.05,.32),7600),('hood',hood,1,.0100,(-.33,1.0,-.35),(.33,1.72,.15),3000),('fur',fur,2,.0135,(-.63,.2,-.32),(.63,1.79,.32),3000),
 ('scarf',scarf,3,.0115,(-.26,.60,-.22),(.26,1.13,.33),1900),('mitt',mitt,3,.0125,(-.75,.8,-.09),(.75,.96,.13),700),('hair',hair,4,.0095,(-.25,1.08,-.02),(.25,1.52,.27),2200),('boot',boot,5,.0115,(-.28,-.02,-.16),(.28,.34,.21),1900),
 ('leg',leg,6,.02,(-.24,.17,-.09),(.24,.55,.09),260),('togg',togg,7,.0065,(-.1,.57,.17),(.15,.86,.28),900)]
def total(p):
    d=np.full(p.shape[:-1],9.)
    for n,f,*_ in PARTS: d=np.minimum(d,f(p))
    return d
def weights(n,P):   # 0 골반 1 가슴 2 머리 3·4 왼팔 5·6 오른팔 7·8 왼다리 9·10 오른다리 11 목도리 12 방울
    x,y=P[:,0],P[:,1]; W=np.zeros((len(P),13)); ax=np.abs(x); L=x>0
    if n in('skin','hair'): W[:,2]=1
    elif n=='hood': t=st(1.52,1.64,y)*.9; c=st(1.14,1.02,y)*.6; W[:,12]=t; W[:,1]=c; W[:,2]=1-t-c
    elif n=='scarf': tail=st(1.0,.86,y)*(P[:,2]>.16); W[:,11]=tail; W[:,1]=(1-tail)*.62; W[:,2]=(1-tail)*.38
    elif n=='mitt': W[L,4]=1; W[~L,6]=1
    elif n in('boot',): W[L,8]=1; W[~L,10]=1
    elif n=='leg': s=st(.38,.27,y); W[L,8]=s[L]; W[L,7]=1-s[L]; W[~L,10]=s[~L]; W[~L,9]=1-s[~L]
    else:
        up=st(.50,.78,y); sh=st(.155,.285,ax)*(y>.70); el=st(.335,.435,ax)*(y>.70); b=1-sh; hem=st(.60,.42,y)*.34*st(.0,.13,ax)
        W[:,1]=b*up; W[:,0]=b*(1-up)*(1-hem); t=b*(1-up)*hem; W[L,7]=t[L]; W[~L,9]=t[~L]; W[L,3]=(sh*(1-el))[L]; W[L,4]=(sh*el)[L]; W[~L,5]=(sh*(1-el))[~L]; W[~L,6]=(sh*el)[~L]
        if n=='fur':
            for m,b in((y>1.60,12),((y>.95)&(y<=1.60),2)): W[m]=0; W[m,b]=1
            m=(ax>.45)&(y<1); W[m]=0; W[m&L,4]=1; W[m&~L,6]=1; m=y<.33; W[m]=0; W[m&L,8]=1; W[m&~L,10]=1
    return W/W.sum(1,keepdims=True)
def build():
    vs=[];ns=[];ps=[];ao=[];ws=[];fs_=[];off=0
    for n,f,pid,h,lo,hi,target in PARTS:
        g=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*g,indexing='ij'),-1); v,t,_,_=marching_cubes(f(G),0,spacing=(h,)*3); v=v+V(*lo)
        t=t[:,::-1]; v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=target) if len(t)>target else (v,t)
        v=v.astype(float); e=.0022; N=np.stack([f(v+V(*(e*(np.arange(3)==i))))-f(v-V(*(e*(np.arange(3)==i)))) for i in range(3)],-1); N/=np.maximum(ln(N)[:,None],1e-9)
        c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
        if (c*N[t].mean(1)).sum()<0: t=t[:,[0,2,1]]
        A=np.ones(len(v))
        for d,k in((.012,.9),(.03,1.1),(.065,.9),(.12,.55)): A-=k*np.clip(d-total(v+N*d),0,d)/d*.42
        vs.append(v);ns.append(N);ps.append(np.full(len(v),pid));ao.append(np.clip(A,.12,1));ws.append(weights(n,v));fs_.append(t+off);off+=len(v); print(n,len(v),len(t))
    v,N,p,A,W,T=map(np.concatenate,(vs,ns,ps,ao,ws,fs_)); return v,N,p,A,W,T
if __name__=='__main__':
    v,N,p,A,W,T=build(); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); w8=np.round(w*255).astype(int); w8[:,0]+=255-w8.sum(1)
    q=np.round((v+1)/2*32767*1.0).clip(0,65535)          # 위치는 -1..3 범위를 16비트로
    q=np.round((v+1)/4*65535).clip(0,65535).astype('<u2'); n8=np.round(N*127).astype('i1')
    blob=b''.join([struct.pack('<II',len(v),len(T)),q.tobytes(),T.astype('<u2').tobytes(),n8.tobytes(),o.astype('u1').tobytes(),w8.astype('u1').tobytes(),p.astype('u1').tobytes(),np.round(A*255).astype('u1').tobytes()])
    open('/home/claude/xmas/kid-3.js','w').write('// 눈송이 마을 캐릭터 (tools/kid.py 로 만든 조각)\nexport default "'+base64.b64encode(blob).decode()+'";\n'); print(len(v),'점',len(T),'면',len(blob)//1024,'KB',v.min(0),v.max(0))
