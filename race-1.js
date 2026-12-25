// 썰매 경주. 코스와 썰매, 꼬마들과 겨루기, 결과까지 전부 여기에 있다.
// 썰매의 자리는 (s, l) 두 수로 다룬다. s는 출발선에서 내려온 거리, l은 길 가운데에서 오른쪽으로 벗어난 거리.
import * as THREE from 'three';
import {Kid} from './avatar-4.js';
const {sin,cos,PI,hypot,min,max,abs,atan,atan2,floor,exp,sign}=Math,TAU=PI*2;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sst=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)};
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const FIN=620;const END=720,A0=-46,N=END-A0,OZ=-1000,WALL=5.9;

/* ───────── 길 ───────── */
const T={x:new Float64Array(N+1),y:new Float64Array(N+1),z:new Float64Array(N+1),h:new Float64Array(N+1),k:new Float64Array(N+1)};
{const head=s=>(.60*sin(s/62)+.42*sin(s/31+.8))*sst(8,75,s)*(1-sst(560,640,s)),slope=s=>(.105+.05*sin(s/48+.6)+.03*sin(s/19))*sst(3,24,s)*(1-sst(618,672,s))-.035*sst(655,700,s);
  let x=0,y=0,z=0;const o=-A0;for(let i=0;i<=N;i++){const s=A0+i,h=head(s);T.h[i]=h;T.k[i]=head(s+.5)-head(s-.5);x+=sin(h);z-=cos(h);y-=slope(s);T.x[i]=x;T.y[i]=y;T.z[i]=z}
  const X=T.x[o],Y=T.y[o],Z=T.z[o];for(let i=0;i<=N;i++){T.x[i]-=X;T.y[i]-=Y;T.z[i]+=OZ-Z}}
const at=(a,s)=>{const f=clamp(s-A0,0,N-.001),i=floor(f);return a[i]+(a[i+1]-a[i])*(f-i)};
// 점프대 [s, l, 폭], 빨라지는 발판 [s, l], 길을 막는 것 [s, l, 종류] 0 눈사람 1 선물 2 눈바위 3 작은 나무
const RL=7,RH=1.2,RAMP=[[116,0,5.4],[238,-2.6,5],[346,2.6,5],[466,0,6]];
const PAD=[[46,-3],[46,3],[94,.4],[152,3.2],[204,-3.2],[262,-2.6],[320,-3.4],[320,3.2],[366,2.6],[428,-2.8],[492,0],[540,3],[584,-1.6]];
const OBS=[[68,1.4,0],[80,-2.8,1],[104,3.6,3],[142,-2.2,0],[166,.2,2],[180,2.9,1],[190,-1.2,3],[218,1.6,0],[226,-4.2,2],[280,1.8,1],[292,-1.6,0],[304,3.6,3],[332,0,2],[384,-2.6,0],[398,1.2,1],[412,3.9,2],[418,-.6,3],[446,2.6,0],[452,-3.2,1],[506,2.8,2],[516,-1.8,0],[526,.8,1],[556,-3.4,3],[566,1.4,0],[600,2.4,2]];
const ramp=(s,l)=>{for(const[a,b,w]of RAMP){const u=(s-a)/RL;if(u>0&&u<1&&abs(l-b)<w/2)return RH*u**1.45}return 0};
const gBase=(s,l)=>{const q=abs(l),h=max(0,q-9);return at(T.y,s)-at(T.k,s)*clamp(l,-7.2,7.2)*6.2+1.15*sst(5.6,7.3,q)-.3*sst(7.6,10.5,q)+.19*h+.0034*h*h+.45*sin(s*.13+l*.21)*sst(9,15,q)};
const gy=(s,l)=>gBase(s,l)+ramp(s,l);
const place=(s,l,y,o)=>{const h=at(T.h,s);return o.set(at(T.x,s)+cos(h)*l,y,at(T.z,s)+sin(h)*l)};

/* ───────── 썰매가 움직이는 법 ───────── */
const slot=i=>-4.25+i*1.7;
const sled=l=>({s:0,l,v:0,u:0,y:gy(0,l),vy:0,air:0,boost:0,spin:0,wall:0,st:0,tk:0,sp:0,pad:-1,hop:0});
function step(r,dt,st,tk,bk,ev){
  r.st+=(st-r.st)*(1-exp(-11*dt));r.tk=tk;const s=r.s,k=at(T.k,s),slope=at(T.y,s)-at(T.y,s+1),q=abs(r.l);
  if(r.boost>0)r.boost-=dt;if(r.spin>0)r.spin-=dt;if(r.wall>0)r.wall-=dt;
  let vt=11.6+19*slope+(tk?1.5:0)+(r.boost>0?7.5:0)+r.sp,g=r.v<vt?(r.v<8?1.15:.62):(r.boost>0?.5:.75);if(bk){vt=min(vt,3.5);g=1.3}if(q>4.9){vt-=4*(q-4.9);g=max(g,1.2)}if(s>FIN+4){vt=max(0,9*(1-(s-FIN)/70));g=1.1}
  if(!r.air)r.v+=(vt-r.v)*(1-exp(-g*dt));
  const G=r.air?.7:3.6,want=(r.spin>.15?0:r.st)*8.4*(.35+.65*min(1,r.v/12))*(tk?.74:1);r.u+=(want-r.u)*(1-exp(-G*dt));if(!r.air)r.u-=k*r.v*r.v*.95*dt;
  r.s+=r.v*dt/(1-k*r.l);r.l+=r.u*dt;
  if(abs(r.l)>WALL){r.l=sign(r.l)*WALL;if(r.u*r.l>0){const hard=abs(r.u)>2.2;r.u*=-.38;if(r.wall<=0&&hard){r.wall=.5;r.v*=.88;ev?.('wall')}}}
  // 높이: 점프대에서 떠오르고, 내려앉는다
  const f=gy(r.s,r.l),y=r.y+r.vy*dt;if(y>f+.03&&(r.air||r.vy>-9)){if(!r.air){r.air=1e-3;r.top=y-f}r.air+=dt;r.top=max(r.top,y-f);r.y=y;r.vy-=15*dt}
  else{if(r.air>.22)ev?.('land',r.air);r.air=0;const w=(f-r.y)/dt;r.y=f;r.vy=clamp(w,-14,5.4)}
  for(let i=0;i<PAD.length;i++){const[a,b]=PAD[i];if(r.pad!==i&&r.s>a-2.2&&r.s<a+2.2&&abs(r.l-b)<1.45&&r.y-f<.4){r.pad=i;r.boost=1.5;r.v+=2.4;ev?.('boost')}}
  for(let i=0;i<OBS.length;i++){const[a,b]=OBS[i];if(r.hop!==i+1&&abs(r.s-a)<1&&abs(r.l-b)<1.02&&r.y-f<.95){r.hop=i+1;r.spin=.85;r.v*=.45;r.boost=0;r.u=(sign(r.l-b)||1)*3.4;ev?.('hit',i)}}}
// 꼬마들의 눈. 앞을 내다보고 비어 있는 줄을 고른다
function lane(r,g,nerve){let best=1e9,to=r.l;const s=r.s;for(let c=-4.6;c<=4.61;c+=.92){let q=abs(c-r.l)*.42+abs(c)*.10+g()*nerve;for(const[a,b]of OBS){const d=a-s;if(d>-.5&&d<30){const w=abs(c-b);if(w<1.6)q+=(1.6-w)*9*(1-d/34)}}for(const[a,b]of PAD){const d=a-s;if(d>1&&d<34&&abs(c-b)<1.1)q-=2.6*(1-d/50)}if(q<best){best=q;to=c}}return to}
export function aiRun(id,n){const g=rng(id*131+n*977+7),r=sled(slot(5-n)),h=1/60,rec=[],wait=.12+g()*.3,nerve=[.5,.9,1.3,1.8,2.6][n];r.sp=[.1,-.15,-.45,-.8,-1.2][n]+(g()-.5)*.7;let to=r.l,nx=0,t=0,fin=0,e=0,blind=0;
  for(let i=0;t<130&&r.s<FIN+62;i++,t+=h){if(i%6===0)rec.push([r.s,r.l,r.y,r.u,r.v,(r.boost>0?1:0)|(r.spin>0?2:0)|(r.air?4:0)|(r.tk?8:0)]);if(t<wait)continue;
    if(t>=nx){nx=t+.16+g()*.12;if(blind>0)blind--;else if(g()<.012+nerve*.012)blind=5;if(!blind)to=lane(r,g,nerve)}
    const L=to-r.l;step(r,h,clamp(L*.62-r.u*.13+at(T.k,r.s)*r.v*r.v*.030,-1,1),r.s>5&&abs(L)<1.4?1:0,0);if(!fin&&r.s>=FIN){fin=t}if(fin&&r.v<.4&&e++>30)break}
  return{rec,fin:fin||99}}

/* ───────── 화면에 그리는 것 ───────── */
const CSS=`body.racing #sc,body.racing #tname,body.racing #rg,body.racing #acts,body.racing #view,body.racing #ring,body.racing #deco,body.racing #warn,body.racing #ride,body.racing #inv{display:none!important}
#rh{position:absolute;inset:0}#rh[hidden]{display:none}
#rp{position:absolute;left:18px;top:66px;font:400 20px Jua,sans-serif;text-shadow:0 2px 14px rgba(10,16,50,.6);line-height:1}#rp b{font:400 58px/1 Jua,sans-serif;margin-right:4px}
#rm{position:absolute;left:50%;top:12px;transform:translateX(-50%);width:min(340px,46vw);text-align:center;font:400 27px/1.2 Jua,sans-serif;font-variant-numeric:tabular-nums;text-shadow:0 2px 12px rgba(10,16,50,.6)}
#rl{position:relative;height:8px;margin-top:8px;border-radius:4px;background:rgba(20,30,70,.5)}#rl i{position:absolute;top:50%;width:14px;height:14px;margin:-7px;border-radius:50%;border:2px solid #f5f8ff}#rl i.me{width:20px;height:20px;margin:-10px;border-width:3px;z-index:2}
#rc{position:absolute;left:0;right:0;top:27%;text-align:center;font:400 clamp(88px,17vmin,150px)/1 Jua,sans-serif;text-shadow:0 6px 34px rgba(10,16,50,.6)}#rc small{display:block;font:600 17px/1.5 "IBM Plex Sans KR",sans-serif;text-shadow:0 1px 10px rgba(10,16,50,.8)}
#rc.pop{animation:rpop .5s}@keyframes rpop{from{transform:scale(1.5);opacity:0}}
#rx{position:absolute;right:16px;bottom:22px;height:48px;padding:0 18px;border-radius:24px;background:var(--glass);font-weight:600;font-size:15px}#rx:hover{background:rgba(20,30,70,.78)}
#rs{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(380px,calc(100vw - 28px));pointer-events:auto;max-height:calc(100dvh - 100px);overflow-y:auto}#rs h2{font:400 30px/1.2 Jua,sans-serif;margin:0 0 2px}#rs p{margin:0 0 12px;color:var(--soft);font-size:15px}
#rs ol{list-style:none;margin:0 0 14px;padding:0}#rs li{display:flex;align-items:center;gap:10px;height:40px;padding:0 12px;border-radius:12px;font-weight:600;font-variant-numeric:tabular-nums}#rs li.me{background:#e6ecfb}#rs li b{width:30px;font:400 18px Jua,sans-serif}#rs li i{width:15px;height:15px;border-radius:50%}#rs li span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#rs li em{font-style:normal;color:var(--soft);font-weight:500}
#rs div{display:flex;gap:8px}#rs button{flex:1;height:50px;border-radius:14px;font:400 18px Jua,sans-serif;background:#e6ecfb;color:var(--ink)}#rs #ra{background:var(--red);color:#fff}
@media(max-height:480px){#rs{width:min(600px,calc(100vw - 28px));max-height:calc(100dvh - 16px)}#rs h2{font-size:24px}#rs p{margin:0 0 8px}#rs ol{display:grid;grid-template:repeat(3,34px)/1fr 1fr;grid-auto-flow:column;gap:2px 8px;margin:0 0 10px}#rs li{height:34px}#rs button{height:44px}}
#rf{position:fixed;inset:0;background:#eef3ff;opacity:0;pointer-events:none;transition:opacity .32s}#rf.on{opacity:1}
@media(max-width:760px){#rm{top:66px;width:min(300px,44vw);font-size:24px}#rp b{font-size:46px}#rp{font-size:17px}}.touch #rx{bottom:auto;top:66px;height:42px}`;
const HTML=`<div id="rp"><b>1</b><span></span></div><div id="rm"><span>0:00.0</span><div id="rl"></div></div><div id="rc"></div><button id="rx">마을로</button><div id="rs" class="card" hidden><h2></h2><p></p><ol></ol><div><button id="ra">한 번 더</button><button id="rv">마을로</button></div></div>`;
const clock=t=>`${floor(t/60)}:${(t%60).toFixed(1).padStart(4,'0')}`;

export function makeRace(c){
  const{scene,camera,Bag,toy,glow,snd,puff,label,keys,joy,touch,toast,COL,BOTN,halo,lights,uT,calm}=c,$=i=>document.getElementById(i);
  const v1=new THREE.Vector3(),v2=new THREE.Vector3(),v3=new THREE.Vector3(),SN=0xeef3ff;
  const st=document.createElement('style');st.textContent=CSS;document.head.append(st);const hud=document.createElement('div');hud.id='rh';hud.hidden=true;hud.innerHTML=HTML;$('hud').append(hud);const veil=document.createElement('div');veil.id='rf';document.body.append(veil);
  const Q={on:0,pos:new THREE.Vector3(),clk:0,see,gone,state,off,open,enter,leave,tick,gy,aiRun,step,sled,FIN,get me(){return me},get id(){return id},get riders(){return riders},get fin(){return fin},OBS,PAD,RAMP};
  let world=null,padTex=null,id=0,me=null,ais=[],riders=new Map(),fin=0,lock=0,said=9,hidden=[],busy=0,hold=null,ptr=null,shown='',sent=null,camV={s:-7,l:0,y:3,f:0,a:0,r:0},lastRank='';
  const all=new Map(); // 같은 마을 사람들의 경주 상태

  /* ── 길 짓기 ── */
  function patch(s0,s1,l0,l1,ns,nl,up,rp=1){const P=[],U=[],I=[];for(let i=0;i<=ns;i++)for(let j=0;j<=nl;j++){const s=lerp(s0,s1,i/ns),l=lerp(l0,l1,j/nl);place(s,l,gy(min(s,s1-.02),l)+up,v1);P.push(v1.x,v1.y,v1.z);U.push(j/nl,i/ns*rp)}for(let i=0;i<ns;i++)for(let j=0;j<nl;j++){const a=i*(nl+1)+j,b=a+nl+1;I.push(a,a+1,b,b,a+1,b+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();return g}
  const tex=(w,h,f)=>{const k=document.createElement('canvas');k.width=w;k.height=h;f(k.getContext('2d'),w,h);const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
  const decal=(t,o=1)=>new THREE.MeshBasicMaterial({map:t,transparent:true,opacity:o,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3});
  const Rb=(w,h,d,r)=>new c.RoundedBox(w,h,d,2,r),B=(r,a=12,b=9)=>new THREE.SphereGeometry(r,a,b),Cy=(a,b,h,n=10)=>new THREE.CylinderGeometry(a,b,h,n);
  function build(){
    const W=world=new THREE.Group(),g=rng(2612),rr=(a,b)=>a+g()*(b-a);W.visible=false;scene.add(W);const add=m=>(W.add(m),m);
    /* 눈밭 */
    const L=[-46,-37,-30,-24,-19,-15,-12,-10,-8.7,-7.9,-7.2,-6.5,-5.9,-5.2,-4,-2.6,-1.3,0,1.3,2.6,4,5.2,5.9,6.5,7.2,7.9,8.7,10,12,15,19,24,30,37,46],P=[],U=[],I=[],C=[],n=L.length;let rows=0;
    for(let s=A0+1;s<END-1;s+=2,rows++)for(const l of L){place(s,l,gBase(s,l),v1);P.push(v1.x,v1.y,v1.z);U.push(clamp(l/12+.5,.004,.996),s/14);const q=abs(l),e=sst(4.8,6.6,q),k=.965+.035*sin(s*.7+l*3);C.push(lerp(.80,.93,e)*k,lerp(.88,.95,e)*k,lerp(1.02,1.0,e))}
    for(let i=0;i<rows-1;i++)for(let j=0;j<n-1;j++){const a=i*n+j,b=a+n;I.push(a,a+1,b,b,a+1,b+1)}
    const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));G.setAttribute('color',new THREE.Float32BufferAttribute(C,3));G.setIndex(I);G.computeVertexNormals();
    const t=tex(256,512,(k,w,h)=>{k.fillStyle='#f3f6ff';k.fillRect(0,0,w,h);for(let i=0;i<70;i++){const x=rr(30,226);k.strokeStyle=g()<.55?`rgba(150,176,232,${rr(.10,.30)})`:`rgba(255,255,255,${rr(.3,.8)})`;k.lineWidth=rr(.8,3.2);k.beginPath();const a=rr(0,6),b=rr(1,5);for(let y=-4;y<=h+4;y+=16)k.lineTo(x+sin(y/h*TAU+a)*b,y);k.stroke()}for(let i=0;i<260;i++){k.fillStyle=g()<.5?'rgba(255,255,255,.55)':'rgba(190,206,244,.35)';k.beginPath();k.arc(rr(0,w),rr(0,h),rr(1,5),0,TAU);k.fill()}});t.wrapT=THREE.RepeatWrapping;
    const land=add(new THREE.Mesh(G,new THREE.MeshStandardMaterial({map:t,vertexColors:true,roughness:.86,side:THREE.DoubleSide})));land.receiveShadow=true;land.frustumCulled=false;
    /* 발판, 결승선, 출발선 */
    padTex=tex(128,256,(k,w,h)=>{const q=k.createLinearGradient(0,0,w,0);q.addColorStop(0,'rgba(255,190,70,0)');q.addColorStop(.12,'rgba(255,180,60,.55)');q.addColorStop(.88,'rgba(255,180,60,.55)');q.addColorStop(1,'rgba(255,190,70,0)');k.fillStyle=q;k.fillRect(0,0,w,h);k.strokeStyle='#fffbe0';k.lineWidth=17;k.lineCap=k.lineJoin='round';for(let i=0;i<3;i++){const y=30+i*85.33;k.beginPath();k.moveTo(28,y+34);k.lineTo(64,y);k.lineTo(100,y+34);k.stroke()}});padTex.wrapT=THREE.RepeatWrapping;
    const pm=decal(padTex);pm.color.setRGB(1.7,1.45,1);for(const[s,l]of PAD)add(new THREE.Mesh(patch(s-2.2,s+2.2,l-1.35,l+1.35,5,3,.05),pm)).renderOrder=2;
    const ck=decal(tex(512,64,(k,w,h)=>{for(let i=0;i<32;i++)for(let j=0;j<4;j++){k.fillStyle=(i+j)%2?'#26305c':'#fff';k.fillRect(i*16,j*16,16,16)}}));add(new THREE.Mesh(patch(FIN-.8,FIN+.8,-5.9,5.9,2,14,.04),ck)).renderOrder=2;
    const ln=decal(tex(8,8,(k,w,h)=>{k.fillStyle='#d8434a';k.fillRect(0,0,w,h)}));add(new THREE.Mesh(patch(1.35,1.65,-5.9,5.9,1,14,.04),ln)).renderOrder=2;
    /* 점프대 */
    const rt=tex(256,256,(k,w,h)=>{k.fillStyle='#e9f0ff';k.fillRect(0,0,w,h);k.fillStyle='#d8434a';for(let i=-2;i<12;i++){k.beginPath();k.moveTo(0,i*32);k.lineTo(22,i*32-16);k.lineTo(22,i*32);k.lineTo(0,i*32+16);k.fill();k.beginPath();k.moveTo(w,i*32);k.lineTo(w-22,i*32-16);k.lineTo(w-22,i*32);k.lineTo(w,i*32+16);k.fill()}k.fillRect(0,0,w,14);k.strokeStyle='#6f93e2';k.lineWidth=20;k.lineCap=k.lineJoin='round';for(const y of[70,140])k.beginPath(),k.moveTo(84,y+36),k.lineTo(128,y),k.lineTo(172,y+36),k.stroke()});
    const rm=new THREE.MeshStandardMaterial({map:rt,roughness:.8,emissive:0xffffff,emissiveMap:rt,emissiveIntensity:.16}),sm=new THREE.MeshStandardMaterial({color:0xc9d6f6,roughness:.95,side:THREE.DoubleSide});
    for(const[s,l,w]of RAMP){const a=s+.05,b=s+RL-.05,x0=l-w/2+.02,x1=l+w/2-.02,m=add(new THREE.Mesh(patch(a,b,x0,x1,12,4,.02),rm));m.castShadow=m.receiveShadow=true;const V=[],q=(...p)=>p.forEach(([s,l,y])=>{place(s,l,y,v1);V.push(v1.x,v1.y,v1.z)});
      for(let i=0;i<12;i++){const u=lerp(a,b,i/12),z=lerp(a,b,(i+1)/12);for(const x of[x0,x1])q([u,x,gBase(u,x)-.1],[z,x,gBase(z,x)-.1],[z,x,gy(z,x)],[u,x,gBase(u,x)-.1],[z,x,gy(z,x)],[u,x,gy(u,x)])}for(let j=0;j<4;j++){const e=lerp(x0,x1,j/4),f=lerp(x0,x1,(j+1)/4);q([b,e,gBase(b,e)-.1],[b,f,gBase(b,f)-.1],[b,f,gy(b,f)],[b,e,gBase(b,e)-.1],[b,f,gy(b,f)],[b,e,gy(b,e)])}
      const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(V,3));o.computeVertexNormals();add(new THREE.Mesh(o,sm)).castShadow=true}
    /* 길가: 사탕 기둥 등불, 전구 줄, 나무 */
    const S=new Bag(),E=new Bag(),bulbs=[],XC=[[2.6,.35,.3],[2.4,1.5,.4],[.35,1.9,.6],[.4,.9,2.7],[2.3,.6,1.6],[2.7,1.65,.6]],put=(b,s,l,y=0)=>{place(s,l,gBase(s,l)+y,v1);b.at(v1.x,v1.y,v1.z,PI-at(T.h,s))},prev={};
    for(let s=-10,i=0;s<FIN+60;s+=22,i++)for(const d of[-1,1]){const l=d*7.7;put(S,s,l);put(E,s,l);for(let j=0;j<8;j++)S.add(Cy(.105,.105,.45,9),j%2?0xd5383d:0xfdf6ee,0,.2+j*.45,0);S.add(B(.2),SN,0,3.86,0,0,0,0,1.5,.7,1.5);E.add(Rb(.34,.42,.34,.07),[2.7,1.6,.6],0,3.42,0);if(i%2===0){place(s,l,gBase(s,l)+3.45,v1);W.add(halo(v1.x,v1.y,v1.z,3.6,0xffb35c,.5))}
      const p=place(s,l,gBase(s,l)+3.7,new THREE.Vector3()),o=prev[d];if(o){const w=[];for(let j=0;j<=11;j++){const f=j/11,y=lerp(o.y,p.y,f)-.9*4*f*(1-f)*.8,x=lerp(o.x,p.x,f),z=lerp(o.z,p.z,f);w.push(new THREE.Vector3(x,y,z));if(j&&j<11)bulbs.push([x,y-.1,z,XC[floor(g()*6)],1.7])}add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(w),new THREE.LineBasicMaterial({color:0x26304f})))}prev[d]=p}
    /* 문: 출발, 중간, 도착 */
    const gate=(s,txt,cA,big)=>{put(S,s,0);put(E,s,0);const w=7.2,h=big?5.6:4.9;for(const d of[-1,1]){for(let j=0;j<h/.6;j++)S.add(Cy(.24,.24,.6,12),j%2?cA:0xfdf6ee,d*w,.3+j*.6,0);S.add(B(.42),SN,d*w,h+.25,0,0,0,0,1.2,.8,1.2)}
      for(let j=0;j<=26;j++){const f=j/26,x=lerp(-w,w,f),y=h-.1+sin(f*PI)*1.5;S.add(B(.36,8,6),j%2?0x2c6b48:0x24583c,x,y,0);if(j%2)bulbsAt(s,x,y-.05,.4);if(j%5===2)S.add(B(.17,8,6),[0xd5383d,0xf2b843,0xdfe7f5][j%3],x,y-.28,-.32)}
      if(txt){const b=tex(1024,220,(k,W,H)=>{k.fillStyle='#fff3dc';k.beginPath();k.roundRect(6,6,W-12,H-12,54);k.fill();k.lineWidth=10;k.strokeStyle='#d8434a';k.stroke();k.fillStyle='#4a2b22';k.font='130px Jua, "Apple SD Gothic Neo", sans-serif';k.textAlign='center';k.textBaseline='middle';k.fillText(txt,W/2,H/2+8)});
        const m=add(new THREE.Mesh(new THREE.PlaneGeometry(6.6,1.42),new THREE.MeshBasicMaterial({map:b,transparent:true,color:0xf0ece8})));place(s,0,gBase(s,0)+h-.35,v1);m.position.copy(v1);m.rotation.y=-at(T.h,s);const n=add(m.clone());n.rotation.y+=PI}};
    const bulbsAt=(s,x,y,f)=>{place(s-f,-x,gBase(s,0)+y,v1);bulbs.push([v1.x,v1.y,v1.z,XC[floor(g()*6)],2.2])};
    gate(11,'눈송이 마을 썰매 경주',0xd5383d,1);gate(196,'',0x2f7a5c);gate(404,'',0x3f77c4);gate(FIN,'도착',0xd5383d,1);
    /* 길을 막는 것들 */
    const m4=new THREE.Matrix4(),q4=new THREE.Quaternion(),e4=new THREE.Euler();
    const man=(s,l,r)=>{const o=c.manGeo({r:[.56*r,.42*r,.31*r],h:floor(g()*4),f:floor(g()*3),c:floor(g()*6),st:3});place(s,l,gBase(s,l)-.05,v1);o.applyMatrix4(m4.compose(v1,q4.setFromEuler(e4.set(0,-at(T.h,s)+rr(-.4,.4)+(abs(l)>6?-sign(l)*.9:0),0)),v2.setScalar(1)));S.l.push(o)};
    for(const[s,l,k]of OBS){if(k===0)man(s,l,1);else{put(S,s,l);if(k===1){const a=[0xd5383d,0x2f7a5c,0x3f77c4,0xc86fa0][floor(g()*4)];S.add(Rb(1.25,1.05,1.25,.07),a,0,.5,0).add(new THREE.BoxGeometry(1.28,1.07,.24),0xfff3dc,0,.5,0).add(new THREE.BoxGeometry(.24,1.07,1.28),0xfff3dc,0,.5,0).add(new THREE.TorusGeometry(.2,.06,8,14),0xfff3dc,.18,1.16,0,0,0,.5).add(new THREE.TorusGeometry(.2,.06,8,14),0xfff3dc,-.18,1.16,0,0,0,-.5)}
      if(k===2){S.add(B(.8,16,12),SN,0,.35,0,0,rr(0,3),0,1.12,.86,1).add(B(.5,12,9),0xe2eafc,.45,.22,.2).add(B(.42,12,9),0xdbe5fa,-.5,.16,-.1)}if(k===3){S.add(Cy(.1,.14,.5),0x5b3b2c,0,.2,0);for(let i=0;i<3;i++)S.add(new THREE.ConeGeometry(.82-i*.2,.95,12),[0x2a6552,0x245a4c][i%2],0,.75+i*.5,0,0,i).add(new THREE.ConeGeometry(.6-i*.16,.6,12),SN,0,.96+i*.5,0,0,i)}}}
    for(let s=20;s<FIN+30;s+=rr(24,46))man(s,(g()<.5?-1:1)*rr(8.8,11),rr(1,1.9));
    const sm1=add(S.mesh(toy));sm1.frustumCulled=false;const em=add(E.mesh(glow,false,false));em.frustumCulled=false;lights(bulbs,g,W);
    for(let part=0;part<8;part++){const a=lerp(A0+4,END-6,part/8),b=lerp(A0+4,END-6,(part+1)/8);c.trees.forEach(tg=>{const ls=[];for(let i=0;i<24;i++){const s=rr(a,b),d=g()<.5?-1:1,l=d*(9.6+g()**1.5*32),z=rr(.95,1.9);place(s,l,gBase(s,l)-.12,v1);ls.push([v1.x,v1.y,v1.z,z])}const m=new THREE.InstancedMesh(tg,toy,ls.length);ls.forEach(([x,y,z,k],i)=>m.setMatrixAt(i,m4.compose(v1.set(x,y,z),q4.setFromEuler(e4.set(0,rr(0,6),0)),v2.setScalar(k))));m.castShadow=m.receiveShadow=true;m.computeBoundingSphere();add(m)})}
  }

  /* ── 썰매 탄 아이 ── */
  const SZ=.94;
  class Rider{
    constructor(name,ci,mine){this.name=name;this.ci=ci;this.mine=mine;const g=this.g=new THREE.Group();g.rotation.order='YXZ';world.add(g);this.k=new Kid(COL[ci]);this.k.group.scale.setScalar(SZ);g.add(this.k.group);this.lean=this.pit=this.yaw=this.tk=0;this.t0=Math.random()*9;
      const b=new Bag(),w=new THREE.Color(COL[ci]).lerp(new THREE.Color(0xffffff),.06).getHex(),W=0xa9683c,W2=0xc58552;b.at();
      for(let i=-2;i<=2;i++)b.add(Rb(.135,.05,1.36,.02),i%2?W:W2,i*.142,.235,-.04);for(const z of[-.52,.02,.5])b.add(Rb(.74,.05,.12,.02),W,0,.195,z);
      for(const d of[-1,1]){b.add(Rb(.055,.07,1.42,.025),w,d*.33,.055,-.06).add(new THREE.TorusGeometry(.17,.034,8,14,PI*.95),w,d*.33,.225,.65,0,-PI/2,-PI*.5);for(const z of[-.52,.02,.5])b.add(Rb(.05,.16,.07,.02),0x7c4a2a,d*.33,.13,z)}
      b.add(Rb(.74,.06,.07,.02),w,0,.40,.72);const m=this.sled=b.mesh(toy);g.add(m);if(!mine){this.tag=label(name);this.tag.position.y=2.0;g.add(this.tag)}}
    drop(){world.remove(this.g);this.k.dispose();this.sled.geometry.dispose()}
    // o: s l y u v st tk air spin boost, happy: 결승선을 지난 뒤
    show(o,dt,happy=0){const g=this.g,k=this.k,b=k.bones,R=k.rest,t=uT.value+this.t0,h=at(T.h,o.s),A=1-exp(-9*dt);place(o.s,o.l,o.y,g.position);
      const sl=o.air?clamp(-(o.vy||0)*.045,-.3,.35):atan((gy(o.s-.7,o.l)-gy(o.s+.7,o.l))/1.4),ln=clamp((o.st||0)*.24+(o.u||0)*.012,-.3,.3)-at(T.k,o.s)*6;this.pit+=(sl-this.pit)*(1-exp(-13*dt));this.lean+=(ln-this.lean)*A;this.yaw+=(clamp(atan2(o.u||0,max(6,o.v))*.85,-.6,.6)-this.yaw)*A;this.tk+=((o.tk&&!happy?1:0)-this.tk)*A;
      const sp=o.spin>0?sst(0,1,1-o.spin/.85)*TAU:0;g.rotation.set(this.pit,PI-h-this.yaw-sp,this.lean+(o.v>4&&!o.air?sin(t*31)*.010:0));
      const X=(i,x,y,z)=>b[i].rotation.set(x,y,z),q=this.tk,w=happy?1:0,jo=sin(t*11),bump=o.v>3&&!o.air?sin(t*23)*.008:0,up=o.air?min(1,o.air*5):0;
      k.group.position.set(0,.18+bump,-.20);b[0].position.set(0,R[0].y-.225+.05*up,0);X(0,-.10,0,0);X(1,-.02+.62*q-.12*up,0,this.lean*.7);X(2,-.06-.42*q,clamp((o.st||0)*-.25,-.3,.3),0);
      if(w||up>.3){const e=w?1:up;X(3,-.2,0,lerp(-1.1,.85+.22*jo,e));X(4,0,-.2,0);X(5,-.2,0,lerp(1.1,-.85-.22*jo,e));X(6,0,.2,0)}else{X(3,-1.02-.25*q,0,-1.12);X(4,0,-.42,0);X(5,-1.02-.25*q,0,1.12);X(6,0,.42,0)}
      k.foot(0,.135,.10,.52,-.95,.10);k.foot(1,-.135,.10,.52,-.95,-.10);k.legs();
      const u=k.u;u.uFace.value=o.spin>0?3:w||o.boost>0||o.air?2:t%3.7<.12?1:0;u.uSnow.value=0;u.uPile.value=0;u.uWind.value.set(sin(t*3)*.15,0,-.16-.045*o.v);k.blades[0].visible=k.blades[1].visible=false;
      const d=camera.position.distanceTo(g.position);k.detail(d+(c.level()>1?6:0));if(this.tag)this.tag.visible=d<60&&d>3.5;
      // 눈가루
      if(!o.air&&o.v>5&&d<34&&Math.random()<dt*(o.boost>0?34:7+22*abs(o.st||0))){place(o.s-.75,o.l+(Math.random()-.5)*.7,o.y+.06,v1);puff(v1.x,v1.y,v1.z,o.boost>0?2:1,o.boost>0?1.7:1.1,o.boost>0?[1.5,1.15,.5]:undefined)}}
  }

  /* ── 겨루기 ── */
  const num=(v,a,b,d=0)=>typeof v==='number'&&isFinite(v)?clamp(v,a,b):d,now=()=>performance.now()/1000;
  function see(k,name,ci,q){const o=all.get(k);if(!q||typeof q!=='object'){if(o){all.delete(k);unride(k)}return}const e={k,name,ci,i:num(q.i,1,2e9)|0,t:num(q.t,-40,200),s:num(q.s,-4,END-4),l:num(q.l,-6.5,6.5),v:num(q.v,0,40),u:num(q.u,-16,16),tk:q.k?1:0,b:q.b?1:0,sp:q.p?1:0,f:num(q.f,0,200),at:now()};
    if(!o&&e.t<-2.5&&!Q.on)toast(`${name}님이 썰매 경주를 기다려요. 같이 타요!`,4200);all.set(k,e);if(Q.on&&e.i!==id)unride(k)}
  function gone(k){all.delete(k);unride(k)}
  const unride=k=>{const r=riders.get(k);if(r&&k!=='me'){r.drop();riders.delete(k)}};
  // 지금 같이 탈 수 있는 경주가 있으면 남은 시간
  function open(){for(const e of all.values()){const t=e.t+now()-e.at;if(t<-1.4&&t>-30)return{i:e.i,t}}return null}
  const mates=()=>[...all.values()].filter(e=>e.i===id);
  function fresh(){for(const r of riders.values())r.drop();riders.clear();let o=open();if(!o&&hold&&hold.t+now()-hold.at<1.6)o={i:hold.i,t:hold.t+now()-hold.at};hold=null;if(o){id=o.i;Q.clk=o.t}else{id=1+floor(Math.random()*1.9e9);Q.clk=c.crowd()>0?-9.4:-4.2}
    fin=0;lock=0;said=9;shown='';sent=null;lastRank='';me=sled(slot(0));riders.set('me',new Rider(c.name(),c.color(),1));const used=[c.color()],pool=[1,2,3,4,5,6,8,0,7,9];ais=[0,1,2,3,4].map(n=>{const ci=pool.find(x=>!used.includes(x));used.push(ci);return{n,name:BOTN[(n+id)%BOTN.length],ci,...aiRun(id,n)}});
    Object.assign(camV,{s:-7,l:0,y:gy(0,0)+3,a:1,f:0,r:0});$('rs').hidden=true;$('rx').hidden=false;$('rc').textContent='';c.dirty()}
  const reserve=()=>{const o=open();hold=o?{...o,at:now()}:null};
  function enter(){if(Q.on||busy)return;busy=1;reserve();veil.classList.add('on');setTimeout(()=>{if(!world)build();const keep=c.keep();hidden=[];for(const o of scene.children)if(!keep.has(o)&&o!==world&&!o.isLight){hidden.push([o,o.visible]);o.visible=false}
      world.visible=true;Q.on=1;$('toast').textContent='';document.body.classList.add('racing');hud.hidden=false;fresh();tick(.001);setTimeout(()=>{veil.classList.remove('on');busy=0},120)},calm?60:340)}
  function leave(){if(!Q.on||busy)return;busy=1;veil.classList.add('on');setTimeout(()=>{Q.on=0;for(const r of riders.values())r.drop();riders.clear();world.visible=false;for(const[o,v]of hidden)o.visible=v;hidden=[];document.body.classList.remove('racing');hud.hidden=true;snd.slide(0);c.back();c.dirty();setTimeout(()=>{veil.classList.remove('on');busy=0},90)},calm?60:340)}
  $('rx').onclick=$('rv').onclick=leave;$('ra').onclick=()=>{if(busy)return;busy=1;reserve();veil.classList.add('on');setTimeout(()=>{fresh();setTimeout(()=>{veil.classList.remove('on');busy=0},90)},300)};
  // 화면을 누르고 있으면 누른 쪽으로 튼다
  const cv=$('c'),grab=e=>{if(!Q.on)return;e.stopImmediatePropagation();if(e.type==='pointerdown'){ptr={id:e.pointerId,x:e.clientX};try{cv.setPointerCapture(e.pointerId)}catch{}}else if(ptr&&e.pointerId===ptr.id){if(e.type==='pointermove')ptr.x=e.clientX;else ptr=null}};for(const n of['pointerdown','pointermove','pointerup','pointercancel'])cv.addEventListener(n,grab,true);

  const r2=v=>Math.round(v*100)/100;
  function state(){return Q.on?{i:id,t:r2(Q.clk),s:r2(me.s),l:r2(me.l),v:r2(me.v),u:r2(me.u),k:me.tk?1:0,b:me.boost>0?1:0,p:me.spin>0?1:0,f:r2(fin)}:null}
  function off(){if(!sent)return true;const a=min(now()-sent.at,1.6);if(sent.f!==fin||(sent.p!==(me.spin>0)))return true;return Q.clk>0&&(abs(sent.s+sent.v*a-me.s)>1.1||abs(sent.l+sent.u*min(a,.35)-me.l)>.5)}
  Q.mark=()=>{sent={at:now(),s:me.s,l:me.l,v:me.v,u:me.u,f:fin,p:me.spin>0}};
  const EV={wall(){snd.bump(.5);spray(me,8,1.6)},land(a){snd.bump(min(.8,.35+a*.4));spray(me,14,2.2)},boost(){snd.zip()},hit(i){snd.oof();const[s,l]=OBS[i];place(s,l,gBase(s,l)+.7,v1);puff(v1.x,v1.y,v1.z,26,3);camV.shake=.35}};
  const spray=(o,n,p)=>{place(o.s,o.l,o.y+.1,v1);puff(v1.x,v1.y,v1.z,n,p)};

  function tick(raw){
    const dt=min(raw,.25);Q.clk+=raw;const t=Q.clk;padTex.offset.y=-(uT.value*1.5%1);
    const K=(...a)=>a.some(k=>keys.has(k));let sx=joy.x,sy=joy.y;if(K('KeyD','ArrowRight','KeyL','Numpad6'))sx+=1;if(K('KeyA','ArrowLeft','KeyJ','Numpad4'))sx-=1;if(K('KeyW','ArrowUp','KeyI','Numpad8','ShiftLeft','ShiftRight'))sy+=1;if(K('KeyS','ArrowDown','KeyK','Numpad2','Numpad5'))sy-=1;if(ptr)sx+=(ptr.x/innerWidth-.5)*3.2;sx=clamp(sx,-1,1);
    if(Q.auto){const a=Q.auto(me);sx=a[0];sy=a[1]}
    const P=mates();
    if(t<0){const ids=[c.me(),...P.map(p=>p.k)].sort(),i=min(5,ids.indexOf(c.me()));me.l=slot(i);me.y=gy(0,me.l);me.s=0;me.v=0}
    else{if(!lock){lock=1;c.dirty()}let n=Math.ceil(dt*120);for(let i=0;i<n;i++)step(me,dt/n,fin?0:sx,sy>.4&&!fin?1:0,sy<-.5||fin?1:0,(e,a)=>EV[e](a));
      if(!fin&&me.s>=FIN){fin=t-(me.s-FIN)/max(me.v,1);c.dirty();done()}}
    // 다른 썰매들
    const list=[{k:'me',name:c.name(),ci:c.color(),s:me.s,l:me.l,f:fin,me:1}],room=5-P.length;
    for(const e of P){const a=clamp(now()-e.at,0,1.6);let o=e.o;if(!o||e.o0!==id){o=e.o=riders.get(e.k)?.st||{...sled(e.l),s:e.s};e.o0=id}const s=e.t<0&&t<0?0:e.s+e.v*a,l=clamp(e.l+e.u*min(a,.35),-WALL,WALL),k=abs(s-o.s)>9?1:1-exp(-9*dt),ps=o.s;o.s=min(END-4,o.s+e.v*dt*(1-k)+(s-o.s)*k);o.l+=(l-o.l)*k;o.u=e.u;o.v=e.v;o.tk=e.tk;o.boost=e.b;o.st=clamp(e.u/7,-1,1);o.spin=e.sp?max(.001,(o.spin||.85)-dt):0;
      const f=gy(o.s,o.l),y=o.y+o.vy*dt;if(y>f+.03&&o.vy>-12&&abs(o.s-ps)<4){o.air+=dt;o.y=y;o.vy-=15*dt}else{const w=(f-o.y)/max(dt,.004);o.air=0;o.y=f;o.vy=clamp(w,-14,5.4)}
      let r=riders.get(e.k);if(!r){r=new Rider(e.name,e.ci);riders.set(e.k,r)}r.st=o;r.show(o,dt,e.f>0);list.push({k:e.k,name:e.name,ci:e.ci,s:e.f?FIN+9-e.f*.01:o.s,l:o.l,f:e.f})}
    for(const a of ais){const k='ai'+a.n;if(a.n>=room){unride(k);continue}let r=riders.get(k);if(!r){r=new Rider(a.name,a.ci);riders.set(k,r)}const f=clamp(t*10,0,a.rec.length-1.001),i=floor(f),q=f-i,A=a.rec[i],C=a.rec[i+1],F=A[5],o=r.o||(r.o={air:0,spin:0});o.s=lerp(A[0],C[0],q);o.l=lerp(A[1],C[1],q);const g=gy(o.s,o.l);o.y=F&4||C[5]&4?max(g,lerp(A[2],C[2],q)):g;o.u=lerp(A[3],C[3],q);o.v=lerp(A[4],C[4],q);o.st=clamp(o.u/7,-1,1);o.boost=F&1;o.tk=F&8;o.vy=(C[2]-A[2])*10;o.air=F&4?o.air+dt:0;o.spin=F&2?max(.001,(o.spin||.85)-dt):0;
      r.show(o,dt,t>a.fin);list.push({k,name:a.name,ci:a.ci,s:t>a.fin?FIN+9-a.fin*.01:o.s,l:o.l,f:t>a.fin?a.fin:0,run:1})}
    // 부딪히면 살짝 밀린다
    if(t>0&&!fin&&!me.air)for(const o of list){if(o.me||o.f)continue;const ds=o.s-me.s,dl=o.l-me.l;if(abs(ds)<1.35&&abs(dl)<.92){const d=sign(dl)||1;me.l=clamp(me.l-d*(.92-abs(dl))*.6,-WALL,WALL);me.u-=d*1.5;if(!(me.bmp>t)){me.bmp=t+.5;snd.bump(.3)}}}
    riders.get('me').show(me,dt,fin>0);place(me.s,me.l,me.y,Q.pos);
    snd.slide(t>0&&!me.air?clamp(me.v/17,0,1)*(fin?.5:1)*(.75+.35*abs(me.st)):0,me.v);
    camera_(dt,t);board(list,t)}

  /* ── 카메라: 만질 것 없이 늘 뒤에서 따라간다 ── */
  function camera_(dt,t){
    const V=camV,k=1-exp(-6*dt),kl=1-exp(-4.2*dt);V.f+=((fin?0:clamp((me.v-12)*.9,0,6)+(me.boost>0?6:0))-V.f)*(1-exp(-3*dt));V.l+=(me.l*.80-V.l)*kl;V.r+=(-me.st*.025-V.r)*k;V.a+=((fin?1:0)-V.a)*(1-exp(-1.6*dt));
    const back=6.1+V.f*.06,s=me.s-back,y=max(me.y*.55+gBase(me.s,V.l)*.45,gBase(s,V.l)+.4)+2.55;V.y+=(y-V.y)*(1-exp(-9*dt));if(abs(y-V.y)>7)V.y=y;
    place(s,V.l,V.y,v1);place(me.s+6.5,lerp(V.l,me.l,.5)+me.u*.10,gBase(me.s+6.5,me.l)*.6+(me.y-.10*6.5)*.4+1.1,v2);
    if(t<-2.6&&!calm){const e=sst(-4.2,-2.6,t),a=lerp(2.5,0,e),r=lerp(9,back,e);place(me.s-cos(a)*r,lerp(sin(a)*r,V.l,e),me.y+lerp(2.1,2.55,e),v1);place(me.s+lerp(0,6.5,e),lerp(0,me.l*.9,e),me.y+1.0,v2)}
    if(V.a>.01){const a=PI*.80*V.a+.25*sin(uT.value*.3)*V.a,r=lerp(back,5.0,V.a);place(me.s-cos(a)*r,me.l+sin(a)*r,0,v3);v3.y=max(me.y+1.7,gBase(me.s-cos(a)*r,me.l+sin(a)*r)+.8);v1.lerp(v3,sst(0,.6,V.a));place(me.s,me.l,me.y+.95,v3);v2.lerp(v3,sst(0,.5,V.a))}
    camera.position.copy(v1);if(V.shake>0){V.shake-=dt;const q=V.shake*.22;camera.position.x+=(Math.random()-.5)*q;camera.position.y+=(Math.random()-.5)*q}camera.up.set(0,1,0);camera.lookAt(v2);camera.rotateZ(V.r);const fv=c.fov()+V.f;if(abs(camera.fov-fv)>.02){camera.fov=fv;camera.updateProjectionMatrix()}}

  /* ── 순위판 ── */
  const order=l=>l.sort((a,b)=>(a.f||1e9)-(b.f||1e9)||b.s-a.s);
  function board(list,t){
    order(list);const r=list.findIndex(o=>o.me)+1,n=list.length;
    if(t<0){const left=Math.ceil(-t);if(said!==left){said=left;const e=$('rc');if(left<=3){e.textContent=left;e.classList.remove('pop');void e.offsetWidth;e.classList.add('pop');snd.note(659,.085)}else e.innerHTML=`<small>${c.crowd()>0?`같이 탈 사람을 기다려요. ${left}`:'곧 출발해요'}<br>${touch?'왼쪽 동그라미로 방향, 위로 밀면 웅크려서 빨라져요':'A와 D로 방향, W는 웅크려서 빠르게, S는 천천히'}</small>`}}
    else if(said>0){said=0;const e=$('rc');e.textContent='출발!';e.classList.remove('pop');void e.offsetWidth;e.classList.add('pop');snd.note(1047,.10);setTimeout(()=>{if(said===0){e.textContent=''}},900)}
    const p=t<0?`<b>${n}</b><span>명</span>`:`<b>${r}</b><span>위 / ${n}</span>`;if(p!==lastRank)$('rp').innerHTML=lastRank=p;$('rm').firstChild.textContent=clock(max(0,fin||t));
    const L=$('rl');while(L.children.length<n)L.append(document.createElement('i'));while(L.children.length>n)L.lastChild.remove();list.forEach((o,i)=>{const e=L.children[i];e.className=o.me?'me':'';e.style.background=COL[o.ci];e.style.left=clamp(o.s/FIN,0,1)*100+'%'});
    if(fin&&t>fin+1.5){const key=list.map(o=>o.k+(o.f?o.f.toFixed(1):'')).join();if(key!==shown){shown=key;const b=c.best(),m=['','1등이에요!','2등이에요!','3등이에요!'][r]||`${r}등으로 들어왔어요`;$('rs').querySelector('h2').textContent=m;$('rs').querySelector('p').textContent=Q.rec?`내 최고 기록을 새로 썼어요. ${clock(fin)}`:`내 최고 기록은 ${clock(b)}`;
        const ol=$('rs').querySelector('ol');ol.textContent='';list.forEach((o,i)=>{const li=document.createElement('li');if(o.me)li.className='me';const x=[document.createElement('b'),document.createElement('i'),document.createElement('span'),document.createElement('em')];x[0].textContent=i+1;x[1].style.background=COL[o.ci];x[2].textContent=o.name;x[3].textContent=o.f?clock(o.f):'달리는 중';li.append(...x);ol.append(li)})}
      if($('rs').hidden){$('rs').hidden=false;$('rx').hidden=true}}}
  function done(){const b=c.best();Q.rec=!b||fin<b-.04;if(Q.rec)c.best(r2(fin));snd.tada()}
  return Q}
