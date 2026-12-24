# 산타 썰매와 순록. 앞이 +x
import numpy as np, struct, base64
from kid import *
R_=(.62,.05,.06);W_=(.96,.95,.93);SK=(.93,.62,.46);GO=(.95,.62,.16);BR=(.33,.17,.09);DB=(.11,.055,.035);TN=(.56,.36,.21)
z2=lambda p:np.stack([p[...,0],p[...,1],np.abs(p[...,2])],-1)
def mn(*a):
    d=a[0]
    for b in a[1:]: d=np.minimum(d,b)
    return d
def poly(p,pts,r0,r1=None,k=None):
    r1=r0 if r1 is None else r1; n=len(pts)-1; d=np.full(p.shape[:-1],9.)
    for i in range(n): e=cap(p,pts[i],pts[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n); d=np.minimum(d,e) if k is None else su(d,e,k)
    return d
# 순록
def dbody(p):
    q=z2(p); d=cap(p,(-.42,.96,0),(.32,1.0,0),.225,.245); d=su(d,cap(p,(.36,1.04,0),(.62,1.42,0),.175,.125),.12); d=su(d,cap(p,(.64,1.50,0),(.90,1.41,0),.128,.082),.06)
    for a,b,c in(((.30,.86,.13),(.37,.50,.13),(.30,.10,.13)),((-.42,.86,.12),(-.50,.50,.13),(-.42,.10,.13))): d=su(d,cap(q,a,b,.095,.058),.05); d=su(d,cap(q,b,c,.058,.042),.02)
    d=su(d,ell(q,(.545,1.60,.155),(.045,.05,.115)),.03); return su(d,cap(p,(-.62,1.06,0),(-.74,1.13,0),.07,.045),.05)
def dfluff(p): return mn(ell(p,(.47,1.05,0),(.17,.21,.15)),sph(p,(-.75,1.13,0),.062))
def antl(p):
    q=z2(p); return mn(poly(q,[(.58,1.60,.07),(.50,1.80,.15),(.46,2.0,.24),(.55,2.18,.28)],.030,.018),cap(q,(.50,1.80,.15),(.66,1.94,.19),.022,.014),cap(q,(.46,1.98,.23),(.32,2.12,.30),.021,.013))
def hoof(p): q=z2(p); return mn(cap(q,(.30,.10,.13),(.31,.03,.13),.050,.056),cap(q,(-.42,.10,.13),(-.41,.03,.13),.050,.056))
def eye(p): q=z2(p); return sph(q,(.745,1.515,.105),.026)
def nose(p): return sph(p,(.985,1.415,0),.056)
def harn(p): 
    q=p-V(.12,1.0,0); r=np.sqrt((q[...,1]/1.)**2+q[...,2]**2); d=np.maximum(np.abs(r-.262)-.012,np.abs(q[...,0])-.05); q=p-V(.50,1.24,0); c,s=np.cos(.95),np.sin(.95); u=q[...,0]*c+q[...,1]*s; w=-q[...,0]*s+q[...,1]*c; r=np.sqrt(w*w+q[...,2]**2); return mn(d,np.maximum(np.abs(r-.165)-.011,np.abs(u)-.035))
def bells(p):
    d=np.full(p.shape[:-1],9.)
    for a in np.linspace(-1.2,1.2,5): d=np.minimum(d,sph(p,(.18,1.0-.285*np.cos(a),.285*np.sin(a)),.034))
    return d
# 썰매: 옆모습 곡선을 두께로 밀어 만든다
def sled(p):
    x,y,z=p[...,0],p[...,1],np.abs(p[...,2]); top=np.interp(x,[-1.15,-.95,-.6,-.1,.35,.75,1.0],[1.42,1.28,1.0,.82,.80,.98,1.18]); bot=np.interp(x,[-1.15,-.8,-.3,.4,.8,1.0],[.95,.55,.40,.40,.60,.95])
    out=np.maximum(np.maximum((y-top)*.75,(bot-y)*.75),np.maximum(z-.56,np.abs(x+.07)-1.08)); inn=np.maximum(np.maximum((bot+.10-y)*.75,z-.49),np.abs(x+.07)-1.0); return ss(out,inn,.03)-.015
def rim(p):
    q=z2(p); xs=np.linspace(-1.14,1.0,15); T=lambda x:float(np.interp(x,[-1.15,-.95,-.6,-.1,.35,.75,1.0],[1.42,1.28,1.0,.82,.80,.98,1.18]))
    d=poly(q,[(x,T(x)+.01,.525) for x in xs],.034); a=np.linspace(0,4.6,12); return mn(d,poly(q,[(1.0+.13*np.sin(t)*(1-t/7),1.31-.13*np.cos(t)*(1-t/7),.525) for t in a],.032,.022))
def runr(p):
    q=z2(p); a=np.linspace(0,2.5,8); d=poly(q,[(-1.05,.10,.47),(.95,.10,.47)]+[(.95+.26*np.sin(t),.36-.26*np.cos(t),.47) for t in a],.030)
    for x in(-.7,0,.6): d=np.minimum(d,cap(q,(x,.10,.47),(x*.92,.48,.44),.022,.022))
    return d
def sack(p): d=ell(p,(-.66,1.22,0),(.40,.44,.42)); d=su(d,ell(p,(-.70,1.62,0),(.17,.10,.17)),.12); return d+.012*np.sin(np.arctan2(p[...,2],p[...,0]+.66)*11)
def gift(c,h): return lambda p:rbox(p,c,h,.018)
def rib(c,h): return lambda p:mn(rbox(p,c,(h[0]+.006,h[1]+.006,.026),.008),rbox(p,c,(.026,h[1]+.006,h[2]+.006),.008))
def sbody(p): q=z2(p); d=ell(p,(.02,1.12,0),(.30,.34,.32)); d=su(d,cap(q,(.03,1.27,.24),(.24,1.06,.33),.105,.090),.05); d=su(d,cap(q,(.10,.86,.15),(.42,.90,.17),.14,.12),.06); return d
def sfur(p): q=z2(p); return mn(sph(q,(.285,1.02,.345),.082),torY(p,(.02,.96,0),.275,1.03,.045,1.),torY(p,(.05,1.66,0),.172,1.02,.052,.95),sph(p,(-.30,1.86,0),.075))
def beard(p): d=su(ell(p,(.17,1.40,0),(.115,.17,.155)),ell(p,(.12,1.50,0),(.12,.10,.185)),.06); q=z2(p); return su(d,ell(q,(.235,1.485,.055),(.045,.030,.070)),.012)
def shead(p): return su(ell(p,(.05,1.54,0),(.185,.18,.182)),sph(p,(.245,1.535,0),.036),.015)
def shat(p): return su(cap(p,(.03,1.68,0),(-.10,1.88,0),.168,.10),cap(p,(-.10,1.88,0),(-.28,1.87,0),.095,.035),.05)
def smit(p): q=z2(p); return ell(q,(.36,.985,.355),(.085,.07,.06))
def seye(p): q=z2(p); return ell(q,(.222,1.575,.062),(.018,.026,.018))
D=[(dbody,TN,.017,(-.85,-.0,-.32),(1.05,1.75,.32),2100),(dfluff,W_,.022,(-.86,.8,-.2),(.7,1.3,.2),260),(antl,(.80,.62,.40),.0125,(.25,1.5,-.36),(.72,2.24,.36),620),(hoof,DB,.02,(-.55,-.05,-.22),(.4,.2,.22),180),(eye,(.03,.02,.02),.011,(.70,1.47,-.15),(.79,1.56,.15),120),(nose,DB,.014,(.9,1.33,-.08),(1.06,1.5,.08),120),(harn,R_,.011,(-.05,.7,-.3),(.75,1.45,.3),520),(bells,GO,.013,(.13,.68,-.32),(.24,1.0,.32),260)]
Z=[(sled,R_,.022,(-1.3,.3,-.64),(1.15,1.5,.64),2000),(rim,GO,.017,(-1.25,.7,-.6),(1.25,1.52,.6),1000),(runr,GO,.017,(-1.15,.0,-.55),(1.3,.72,.55),800),(sack,(.42,.26,.14),.026,(-1.15,.7,-.5),(-.2,1.8,.5),700),
 (gift((-.42,1.60,.20),(.13,.12,.13)),(.12,.42,.30),.02,(-.6,1.44,.03),(-.26,1.76,.37),120),(rib((-.42,1.60,.20),(.13,.12,.13)),W_,.011,(-.58,1.45,.03),(-.26,1.75,.37),200),(gift((-.52,1.64,-.18),(.12,.14,.12)),(.16,.34,.72),.02,(-.68,1.46,-.34),(-.36,1.82,-.02),120),(rib((-.52,1.64,-.18),(.12,.14,.12)),GO,.011,(-.67,1.47,-.33),(-.37,1.81,-.03),200),
 (sbody,R_,.02,(-.35,.65,-.5),(.6,1.5,.5),1200),(sfur,W_,.016,(-.42,.85,-.46),(.4,1.98,.46),1000),(beard,W_,.014,(-.05,1.18,-.22),(.32,1.63,.22),700),(shead,SK,.015,(-.16,1.33,-.21),(.31,1.75,.21),420),(shat,R_,.017,(-.36,1.6,-.2),(.24,2.0,.2),420),(smit,(.16,.34,.27),.018,(.25,.88,-.44),(.47,1.08,.44),160),(seye,(.03,.02,.02),.009,(.19,1.54,-.09),(.25,1.61,.09),80)]
def mk(PS,legs):
    tot=lambda p:np.min([f(p) for f,*_ in PS],0); vs=[];cs=[];ns=[];ts=[];ls=[];o=0
    for f,c,h,lo,hi,tg in PS:
        G=np.stack(np.meshgrid(*[np.arange(a,b+h,h) for a,b in zip(lo,hi)],indexing='ij'),-1); v,t,_,_=marching_cubes(f(G),0,spacing=(h,)*3); v=v+V(*lo); 
        if len(t)>tg: v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=tg)
        v=v.astype(float); e=.003; N=np.stack([f(v+V(*(e*(np.arange(3)==i))))-f(v-V(*(e*(np.arange(3)==i)))) for i in range(3)],-1); N/=np.maximum(ln(N)[:,None],1e-9)
        k=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        if (k*N[t].mean(1)).sum()<0: t=t[:,[0,2,1]]
        A=np.ones(len(v))
        for d,w in((.03,.9),(.08,1.),(.16,.8)): A-=w*np.clip(d-tot(v+N*d),0,d)/d*.36
        C=np.array(c)[None]*(.35+.65*np.clip(A,.1,1))[:,None]; L=np.zeros(len(v))
        if legs: L=st(.85,.2,v[:,1])*np.where(v[:,0]>0,1,-1)*(np.where(v[:,2]>0,1,.72))
        vs.append(v);ns.append(N);cs.append(C);ls.append(L);ts.append(t+o);o+=len(v)
    v,N,C,L,T=map(np.concatenate,(vs,ns,cs,ls,ts)); print(len(v),len(T))
    return struct.pack('<II',len(v),len(T))+np.round((v+2)/5*65535).clip(0,65535).astype('<u2').tobytes()+T.astype('<u2').tobytes()+np.round(N*127).astype('i1').tobytes()+np.round(C/2*255).clip(0,255).astype('u1').tobytes()+np.round(L*127).astype('i1').tobytes()
if __name__=='__main__':
    a,b=mk(D,1),mk(Z,0); open('/home/claude/xmas/santa.js','w').write('// 산타 썰매와 순록 (tools/santa.py 로 만든 조각)\nexport const deer="'+base64.b64encode(a).decode()+'";\nexport const sled="'+base64.b64encode(b).decode()+'";\n'); print((len(a)+len(b))//1024,'KB')
