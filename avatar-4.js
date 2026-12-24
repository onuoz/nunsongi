// 캐릭터 한 벌. 모양은 하나를 같이 쓰고, 사람마다 외투 색과 표정과 자세만 다르다.
import * as THREE from 'three';
import DATA from './kid-3.js';
const BONES=[[0,.42,0,-1],[0,.66,0,0],[0,1.07,0,1],[.175,.905,0,1],[.385,.89,0,3],[-.175,.905,0,1],[-.385,.89,0,5],[.122,.46,0,0],[.148,.30,0,-2],[-.122,.46,0,0],[-.148,.30,0,-2],[-.118,.99,.17,1],[0,1.55,-.07,2]];
let geo=null,furs=null,face=null;const E=new THREE.Euler(),V=new THREE.Vector3(),M=new THREE.Matrix4(),D=new THREE.Vector3(0,-1,0),I=new THREE.Quaternion();
function load(){
  const s=atob(DATA),b=new Uint8Array(s.length);for(let i=0;i<b.length;i++)b[i]=s.charCodeAt(i);
  const h=new DataView(b.buffer),n=h.getUint32(0,true),t=h.getUint32(4,true);let o=8;const cut=(T,c)=>{const l=c*T.BYTES_PER_ELEMENT,a=new T(b.buffer.slice(o,o+l));o+=l;return a};
  const q=cut(Uint16Array,n*3),ix=cut(Uint16Array,t*3),nr=cut(Int8Array,n*3),bi=cut(Uint8Array,n*4),bw=cut(Uint8Array,n*4),pt=cut(Uint8Array,n),ao=cut(Uint8Array,n);
  const p=new Float32Array(n*3);for(let i=0;i<p.length;i++)p[i]=q[i]/65535*4-1;
  const f=new Float32Array(n*3);for(let i=0;i<f.length;i++)f[i]=nr[i]/127;
  geo=new THREE.BufferGeometry();const A=(g,k,a,c,z)=>g.setAttribute(k,new THREE.BufferAttribute(a,c,z));
  A(geo,'position',p,3);A(geo,'normal',f,3);A(geo,'skinIndex',new Uint16Array(bi),4);A(geo,'skinWeight',bw,4,true);A(geo,'part',new Float32Array(pt),1);A(geo,'ao',ao,1,true);geo.setIndex(new THREE.BufferAttribute(ix,1));
  geo.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,.9,0),1.6);
  // 털은 심지를 여러 겹으로 부풀려서 만든다. 멀면 겹을 줄인다
  const map=new Map(),src=[],tri=[];for(let i=0;i<ix.length;i+=3)if(pt[ix[i]]===2)for(let j=0;j<3;j++){const v=ix[i+j];if(!map.has(v)){map.set(v,src.length);src.push(v)}tri.push(map.get(v))}
  const L=13,m=src.length,P=new Float32Array(m*L*3),N=new Float32Array(m*L*3),I=new Uint16Array(m*L*4),W=new Uint8Array(m*L*4),Y=new Float32Array(m*L),O=new Uint8Array(m*L),T=new Uint32Array(tri.length*L);
  // 바깥 겹부터 섞어 놓으면 앞쪽 몇 겹만 그려도 두께가 유지된다
  const order=[12,6,9,3,11,5,8,2,10,4,7,1,0];
  order.forEach((lv,k)=>{for(let i=0;i<m;i++){const v=src[i],d=k*m+i;for(let c=0;c<3;c++){P[d*3+c]=p[v*3+c];N[d*3+c]=f[v*3+c]}for(let c=0;c<4;c++){I[d*4+c]=bi[v*4+c];W[d*4+c]=bw[v*4+c]}Y[d]=(lv+1)/L;O[d]=ao[v]}for(let i=0;i<tri.length;i++)T[k*tri.length+i]=tri[i]+k*m});
  const F=new THREE.BufferGeometry();A(F,'position',P,3);A(F,'normal',N,3);A(F,'skinIndex',I,4);A(F,'skinWeight',W,4,true);A(F,'layer',Y,1);A(F,'ao',O,1,true);F.setIndex(new THREE.BufferAttribute(T,1));F.boundingSphere=geo.boundingSphere;
  furs=[13,8,4].map(k=>{const g=new THREE.BufferGeometry();for(const a in F.attributes)g.setAttribute(a,F.attributes[a]);g.setIndex(F.index);g.setDrawRange(0,tri.length*k);g.boundingSphere=geo.boundingSphere;return g});
}
function drawFace(){
  const S=512,k=document.createElement('canvas');k.width=k.height=S*2;const g=k.getContext('2d'),px=S/.42;
  for(let f=0;f<4;f++){g.save();g.beginPath();g.rect(f%2*S,(f>>1)*S,S,S);g.clip();g.translate(f%2*S,(f>>1)*S);const X=x=>(x+.21)*px,Y=y=>(1.45-y)*px;
    g.fillStyle='#f7cfb3';g.fillRect(0,0,S,S);
    for(const s of[-1,1]){const r=g.createRadialGradient(X(s*.122),Y(1.163),4,X(s*.122),Y(1.163),76);r.addColorStop(0,'rgba(240,122,104,.78)');r.addColorStop(.45,'rgba(240,128,108,.5)');r.addColorStop(1,'rgba(240,140,120,0)');g.fillStyle=r;g.fillRect(0,0,S,S)}
    const r=g.createRadialGradient(X(0),Y(1.206),2,X(0),Y(1.206),34);r.addColorStop(0,'rgba(236,140,118,.42)');r.addColorStop(1,'rgba(236,140,118,0)');g.fillStyle=r;g.fillRect(0,0,S,S);
    g.lineCap='round';g.lineJoin='round';
    for(const s of[-1,1]){const x=X(s*.092),y=Y(1.232);
      if(f===0){g.fillStyle='#fffaf4';g.beginPath();g.ellipse(x+s*5,y+1,30,46,0,0,7);g.fill();g.fillStyle='#231a1c';g.beginPath();g.ellipse(x,y,26,45,0,0,7);g.fill();const q=g.createLinearGradient(0,y,0,y+42);q.addColorStop(0,'rgba(120,72,48,0)');q.addColorStop(1,'rgba(136,84,56,.85)');g.fillStyle=q;g.beginPath();g.ellipse(x,y+8,19,33,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.ellipse(x+8,y-18,10,13,0,0,7);g.fill();g.beginPath();g.ellipse(x-8,y+17,4.500,5.500,0,0,7);g.fill()}
      else{g.strokeStyle='#2b2022';g.lineWidth=9;g.beginPath();if(f===1){g.arc(x,y-10,23,.35,Math.PI-.35)}else if(f===2){g.arc(x,y+16,25,Math.PI+.25,-.25)}else{g.moveTo(x-s*17,y-19);g.lineTo(x+s*15,y);g.lineTo(x-s*17,y+19)}g.stroke()}
      g.strokeStyle='#5a3b30';g.lineWidth=7;g.beginPath();const by=Y(1.302)-(f===2?6:0);if(f===3){g.moveTo(x-20,by+(s>0?-6:8));g.lineTo(x+20,by+(s>0?8:-6))}else g.arc(x+s*2,by+30,34,-Math.PI/2-.52,-Math.PI/2+.52);g.stroke()}
    g.strokeStyle='#8c3f36';g.lineWidth=7;g.beginPath();const my=Y(1.138);
    if(f===2){g.fillStyle='#8c3f36';g.beginPath();g.moveTo(X(-.034),my-6);g.quadraticCurveTo(X(0),my+4,X(.034),my-6);g.quadraticCurveTo(X(.026),my+38,X(0),my+38);g.quadraticCurveTo(X(-.026),my+38,X(-.034),my-6);g.fill();g.fillStyle='#ef8d82';g.beginPath();g.ellipse(X(0),my+28,17,9,0,0,7);g.fill()}
    else if(f===3){g.beginPath();g.ellipse(X(0),my+6,13,15,0,0,7);g.fillStyle='#8c3f36';g.fill()}
    else{g.arc(X(0),my-34,48,Math.PI/2-.82,Math.PI/2+.82);g.stroke()}
    g.restore()}
  face=new THREE.CanvasTexture(k);face.colorSpace=THREE.SRGBColorSpace;face.anisotropy=8}
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
function bodyMat(u){const m=new THREE.MeshStandardMaterial({roughness:.85});m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float part,ao;varying float vP,vA;varying vec3 vR,vRN;').replace('#include <begin_vertex>','#include <begin_vertex>\nvP=part;vA=ao;vR=position;vRN=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying float vP,vA;varying vec3 vR,vRN;uniform vec3 uCoat;uniform float uFace,uSnow,uPile;uniform vec3 uHit;uniform sampler2D uTex;${NOISE}
float knit(vec2 p){float x=fract(p.x)-.5;float v=.5+.5*cos(6.2832*(p.y+abs(x)*.95));return (v*.75+.25)*(1.-pow(abs(x)*2.,3.));}
float hgt(int k){vec3 r=vR;float far=length(vViewPosition);float fd=smoothstep(14.,5.,far);
 if(k==1){float s1,s2;if(r.y>1.06){float y=(r.y-1.02)/.125;s1=y;s2=atan(r.x,-(r.z+.045))/(6.2832/12.)+.5*mod(floor(y),2.);}else if(abs(r.x)>.26&&r.y>.74){s1=(abs(r.x)-.205)/.083;s2=.5;}else{float y=(r.y-.40)/.118;s1=y;s2=atan(r.x,r.z)/(6.2832/13.)+.5*mod(floor(y),2.);}
  float e1=min(fract(s1),1.-fract(s1)),e2=min(fract(s2),1.-fract(s2));float crease=min(smoothstep(0.,.13,e1),smoothstep(0.,.10,e2));float wr=n3(vec3(r.x*40.,r.y*22.,r.z*40.))*(1.-min(e1*2.4,1.));
  float zip=r.z>0.&&r.y<.95&&abs(r.x)<.2?smoothstep(0.,.008,abs(r.x-.012)):1.;return (crease*.0052+wr*.0035+zip*.003)*fd+n3(r*380.)*.00035*smoothstep(6.,2.,far);}
 if(k==3){vec2 q;if(abs(r.x)>.5)q=vec2(r.x*62.,(r.z+r.y)*46.);else if(r.y<.94&&r.z>.13)q=vec2((r.x+.118)*52.,r.y*44.);else q=vec2(r.y*40.,atan(r.x,r.z)*9.);return knit(q)*.0085*fd;}
 if(k==4){return n3(vec3(r.x*210.-r.y*60.,r.y*16.,r.z*60.))*.0032*fd;}
 if(k==5){return (n3(r*130.)*.5+n3(r*34.)*.5)*.0016*fd;}
 return 0.;}`)
  .replace('#include <color_fragment>',`int k=int(vP+.5);vec3 c=vec3(1.);float rough=.86;float A=vA;
if(k==0){vec2 q=vec2((vR.x+.21)/.42,(1.45-vR.y)/.42);vec3 sk=vec3(.93,.62,.45);if(vR.z>.0){vec2 o=vec2(mod(uFace,2.),floor(uFace/2.))*.5;vec2 w=o+clamp(q,.004,.996)*.5;c=mix(sk,texture2D(uTex,vec2(w.x,1.-w.y)).rgb,smoothstep(.0,.05,vR.z));}else c=sk;rough=.62;A=mix(1.,A,.7);}
else if(k==1){c=uCoat;rough=.8;}
else if(k==2){c=vec3(.86,.78,.66)*.6;}
else if(k==3){float kn=hgt(3)/.0085;c=vec3(.90,.81,.68)*mix(.62,1.05,clamp(kn,0.,1.));rough=.95;}
else if(k==4){float st=n3(vec3(vR.x*210.-vR.y*60.,vR.y*16.,vR.z*60.));c=mix(vec3(.055,.028,.018),vec3(.17,.085,.05),st);rough=.55;}
else if(k==5){c=vR.y<.034?vec3(.12,.055,.03):vec3(.36,.15,.07)*(.85+.3*n3(vR*30.));rough=.55;}
else if(k==6){c=vec3(.84,.76,.64);rough=.9;}
else {c=vec3(.33,.13,.055);rough=.45;}
float sn=0.;{float nz=n3(vR*26.)*.65+n3(vR*70.)*.35;float hr=.27*sqrt(uSnow);sn=max((1.-smoothstep(hr-.05,hr+.01,distance(vR,uHit)+(nz-.5)*.2))*step(.01,uSnow)*(k==0?.4:1.),smoothstep(.25,.6,(vRN.y-.38)*uPile*1.6+(nz-.5)*uPile)*step(.01,uPile));if(k==0)sn*=.75;}
c=mix(c,vec3(.93,.96,1.),sn);rough=mix(rough,.95,sn);
diffuseColor.rgb=c*mix(vec3(.42,.38,.5),vec3(1.),A);`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=rough;')
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
{float H=hgt(k);vec2 dH=vec2(dFdx(H),dFdy(H));vec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition),R1=cross(sY,normal),R2=cross(normal,sX);float D=dot(sX,R1);vec3 G=sign(D)*(dH.x*R1+dH.y*R2);normal=normalize(abs(D)*normal-G);}`)
  .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{float rim=pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),2.6);totalEmissiveRadiance+=diffuseColor.rgb*rim*(k==0?.16:.34)*vec3(.82,.9,1.2)*A;totalEmissiveRadiance+=diffuseColor.rgb*(k==0?vec3(.40,.27,.20):k==1?vec3(.17,.14,.09):vec3(.20,.16,.11));}`)};
  m.customProgramCacheKey=()=>'kidbody';return m}
function furMat(u){const m=new THREE.MeshStandardMaterial({roughness:1});m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float layer,ao;uniform vec3 uWind;varying float vL,vA;varying vec3 vR;').replace('#include <begin_vertex>',`vec3 transformed=position;vL=layer;vA=ao;vR=position;
float len=position.y>1.62?.040:position.y<.33?.021:abs(position.x)>.45&&position.y>.7?.026:.034;transformed+=(normal*layer+vec3(0.,-.42,0.)*layer*layer+uWind*layer*layer)*len;`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying float vL,vA;varying vec3 vR;uniform float uPile,uSnow;uniform vec3 uHit;${NOISE}`)
  .replace('#include <color_fragment>',`float cl=n3(vR*74.);float hh=n3(vR*240.)*.62+cl*.38;if(hh<vL*.66+.12)discard;
vec3 c=mix(vec3(.50,.42,.36),vec3(1.,.93,.82),smoothstep(.0,.85,vL+.25*(cl-.5)));c=mix(c,vec3(.95,.98,1.),clamp(uPile*.6+(1.-smoothstep(.27*sqrt(uSnow)-.05,.27*sqrt(uSnow)+.01,distance(vR,uHit)))*step(.01,uSnow)*.8,0.,.85)*vL);diffuseColor.rgb=c*mix(vec3(.55,.5,.6),vec3(1.),vA);`)
  .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*(.10+.24*vL)*vec3(1.12,1.,.84);')};m.customProgramCacheKey=()=>'kidfur';return m}
export class Kid{
  constructor(color){
    if(!geo){load();drawFace()}
    this.u={uCoat:{value:new THREE.Color()},uFace:{value:0},uSnow:{value:0},uHit:{value:new THREE.Vector3(0,1,.3)},uPile:{value:0},uTex:{value:face},uWind:{value:new THREE.Vector3()}};
    this.group=new THREE.Group();const b=this.bones=BONES.map(()=>new THREE.Bone());BONES.forEach(([x,y,z,p],i)=>{if(p<0){b[i].position.set(x,y,z);this.group.add(b[i])}else{const q=BONES[p];b[i].position.set(x-q[0],y-q[1],z-q[2]);b[p].add(b[i])}});
    this.rest=b.map(q=>q.position.clone());
    this.group.updateMatrixWorld(true);const sk=new THREE.Skeleton(b);
    this.body=new THREE.SkinnedMesh(geo,bodyMat(this.u));this.body.castShadow=true;this.body.receiveShadow=true;this.fur=new THREE.SkinnedMesh(furs[0],furMat(this.u));this.fur.receiveShadow=true;
    for(const m of[this.body,this.fur]){m.bind(sk,new THREE.Matrix4());m.frustumCulled=false;this.group.add(m)}
    // 스케이트 날. 빙판에서만 보인다
    this.blades=[8,10].map(i=>{const g=new THREE.Group(),s=i===8?1:-1,mt=Kid.steel||(Kid.steel=new THREE.MeshStandardMaterial({color:0xf4f8ff,metalness:.25,roughness:.3,emissive:0x8fa8d8,emissiveIntensity:.35}));const a=new THREE.Mesh(new THREE.BoxGeometry(.020,.060,.35),mt),c=new THREE.Mesh(new THREE.TorusGeometry(.040,.010,6,10,Math.PI*.6),mt);a.position.set(0,-.035,.03);c.rotation.y=Math.PI/2;c.rotation.x=0;c.position.set(0,-.024,.192);g.add(a,c);for(const z of[-.06,.12]){const p=new THREE.Mesh(new THREE.BoxGeometry(.03,.03,.02),mt);p.position.set(0,-.008,z);g.add(p)}g.position.set(s*.010,-.30,0);g.visible=false;b[i].add(g);a.castShadow=true;return g});
    this.color(color)}
  // 발 놓기. (x,y,z)는 발바닥 가운데, pitch가 +면 앞볼을 딛고 뒤꿈치가 들리고, -면 뒤꿈치를 딛고 앞코가 들린다
  foot(side,x,y,z,pitch=0,yaw=0,roll=0){const b=this.bones[side?10:8],p=pitch>0?.11:-.085;b.quaternion.setFromEuler(E.set(pitch,yaw,roll,'YXZ'));V.set(0,.30,-p).applyQuaternion(b.quaternion);b.position.set(x+V.x,y+V.y,z+p+V.z)}
  // 허벅지는 골반과 장화 목을 이어 준다. 외투 자락이 같이 살짝 끌려온다
  legs(){const h=this.bones[0];h.updateMatrix();M.copy(h.matrix).invert();for(const[t,f]of[[7,8],[9,10]]){const b=this.bones[f];V.set(0,-.03,0).applyQuaternion(b.quaternion).add(b.position).applyMatrix4(M).sub(this.rest[t]).normalize();this.bones[t].quaternion.setFromUnitVectors(D,V).slerp(I,.42)}}
  color(hex){this.u.uCoat.value.set(hex)}
  detail(d){const f=d<7?0:d<15?1:2;if(this.fd!==f){this.fd=f;this.fur.geometry=furs[f]}this.fur.visible=d<48}
  dispose(){this.body.material.dispose();this.fur.material.dispose();this.body.skeleton.dispose()}
}
