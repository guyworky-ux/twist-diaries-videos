// gods3d engine: real-time 3D (three.js, headless Chromium/llvmpipe). Bodies = CC0 MakeHuman/MPFB2 (see bake_bodies.py); everything else procedural.
import * as THREE from 'three';
export {THREE};
export const V3=(x,y,z)=>new THREE.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// ---------- CPU noise ----------
const h3=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)};
export function noise(x,y,z=0){const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);let f=x-i,g=y-j,h=z-k;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);
 const L=lerp;return L(L(L(h3(i,j,k),h3(i+1,j,k),f),L(h3(i,j+1,k),h3(i+1,j+1,k),f),g),L(L(h3(i,j,k+1),h3(i+1,j,k+1),f),L(h3(i,j+1,k+1),h3(i+1,j+1,k+1),f),g),h)}
export function fbm(x,y,z=0,o=5){let a=0,s=.5;for(let i=0;i<o;i++){a+=noise(x,y,z)*s;x*=2.03;y*=2.03;z*=2.03;s*=.5}return a}
export function ridge(x,y,o=6){let a=0,s=.5,w=1;for(let i=0;i<o;i++){let n=1-Math.abs(noise(x,y,i*7.1)*2-1);n*=n*w;w=clamp(n*1.6);a+=n*s;x*=2.07;y*=2.07;s*=.5}return a}
// ---------- GLSL ----------
export const U={time:{value:0}};
const GN=`
float gh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float gn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(gh(i),gh(i+vec3(1,0,0)),f.x),mix(gh(i+vec3(0,1,0)),gh(i+vec3(1,1,0)),f.x),f.y),mix(mix(gh(i+vec3(0,0,1)),gh(i+vec3(1,0,1)),f.x),mix(gh(i+vec3(0,1,1)),gh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float gf(vec3 p){return gn(p)*.53+gn(p*2.1)*.27+gn(p*4.3)*.13+gn(p*8.7)*.07;}
float gf2(vec3 p){return gn(p)*.65+gn(p*2.3)*.35;}
float crackF(vec3 p){vec3 q=p+.35*vec3(gn(p*1.7),gn(p*1.7+9.),gn(p*1.7+17.));float a=abs(gn(q)*2.-1.),b=abs(gn(q*2.1+5.)*2.-1.);return min(a,b*1.25+.02);}
float stars(vec3 p,float s,float th){vec3 q=p*s,i=floor(q),f=fract(q)-.5;float h=gh(i);if(h<th)return 0.;vec3 o=(vec3(gh(i+3.1),gh(i+7.7),gh(i+11.3))-.5)*.6;float d=length(f-o);
 return smoothstep(.2*(.3+.7*gh(i+1.7)),0.,d)*(.6+.4*sin(uT*(1.+4.*gh(i+5.))+h*90.));}
`;
// material kinds: each body writes: C (albedo), R (rough), M (metal), E (emission), H (height for bump)
const KINDS={
 skin:`float n=gf(P*9.);C=mix(uA*.72,uA*1.12,n);C=mix(C,uB,smoothstep(.52,.8,gn(P*4.+3.))*.25);R=.46+.25*n;H=n*.006+gn(P*70.)*.0012;`,
 star:`float n=gf(P*2.6+vec3(0,-uT*.05,0));float n2=gf(P*5.+vec3(3.,uT*.04,1.));C=mix(uA*.25,uA,n);R=.35;M=.1;
   E=uB*pow(n,3.)*1.5+uC*pow(n2,5.)*4.;E+=vec3(.8,.9,1.)*(stars(P,26.,.8)*2.2+stars(P+4.,60.,.82)*1.3+stars(P+9.,13.,.9)*3.5);H=n*.01;E+=uB*fres*fres*2.2;`,
 lava:`float n=gf(P*5.);float c=crackF(P*uS);float g=smoothstep(.1,.0,c)*smoothstep(.34,.62,gn(P*uS*.5+7.)+.1);C=mix(uA*.5,uA*1.3,n);R=.9;E=(uB*g*.9+uC*pow(g,4.)*1.6)*(.75+.35*sin(uT*2.2+P.y*5.+n*6.));H=n*.03-g*.02;`,
 rock:`float n=gf(P*uS);float c=crackF(P*uS*.8);C=mix(uA*.45,uB,n*n*1.5);R=.93;H=n*.05*(3./uS)-smoothstep(.1,0.,c)*.02*(3./uS);C*=.55+.45*smoothstep(0.,.14,c);`,
 metal:`float n=gf(P*14.);C=mix(uA*.55,uA,smoothstep(.25,.6,n));R=.24+.3*n;M=1.;H=n*.003+gn(P*38.)*.0012;`,
 cloth:`float f=sin(P.x*uS*7.+gn(vec3(P.x*6.,P.y*2.,P.z*6.))*7.)*.5+.5;float n=gn(P*60.);C=mix(uA*.5,uA,f)*(.85+.25*n);R=.85;H=f*.012;float b=smoothstep(uC.x,uC.x+.004,P.y)*smoothstep(uC.x+uC.y+.004,uC.x+uC.y,P.y);C=mix(C,uB,b);`,
 hair:`float n=gn(vec3(vK.x*13.,vK.y*2.5,vK.z*50.));C=mix(uA*.4,uB,n*(.3+.7*vK.y)*(.35+.9*fract(vK.z*7.31)));R=.55;H=0.;E=uC*(.3+.7*vK.y)*(n*.7+.3);`,
 ice:`float n=gf(P*6.);C=mix(uA,uB,n);R=.15;E=uC*fres;H=n*.02;`,
 petrify:`float n=gf(P*9.);C=mix(uA*.72,uA*1.12,n);R=.5;H=n*.006;float l=P.y+gf(P*7.)*.35-uL;float k=smoothstep(.03,-.03,l);float nr=gf(P*11.);float c=crackF(P*9.);
   vec3 rk=mix(vec3(.13,.12,.12),vec3(.5,.48,.45),nr*nr*1.7)*(.45+.55*smoothstep(0.,.12,c));C=mix(C,rk,k);R=mix(R,.95,k);H=mix(H,nr*.03-smoothstep(.1,0.,c)*.02,k);E=uB*smoothstep(.07,.0,abs(l))*2.5;`,
 terrain:`float n=gf(W*uS);float sl=abs((vec4(normalize(vNormal),0.)*viewMatrix).y);C=mix(uA*.5,uA*1.2,n);C=mix(C,uB,smoothstep(.45,.75,sl+n*.4-.2)*smoothstep(uC.x,uC.x+uC.y,W.y+n*uC.y));R=.9;H=n*.1/uS;`,
 lavaground:`vec3 q=W*uS;float n=gf(q*1.5);float c=crackF(q+vec3(0,uT*.015,0));float g=smoothstep(.13,.01,c)*smoothstep(.36,.6,gn(q*.45+3.)+.12);C=mix(uA*.4,uA*1.4,n);R=.95;E=(uB*g*.9+uC*pow(g,4.)*1.5)*(.8+.3*sin(uT*1.6+q.x*2.+n*5.));H=(n*.12-g*.1)/uS;`,
 sea:`float a=gf2(W*uS+vec3(uT*.35,uT*.2,uT*.15));float b=gf2(W*uS*2.7-vec3(uT*.5,0,uT*.3));C=uA;R=.12;M=.0;H=(a*.5+b*.2)/uS*.8;E=uB*pow(a*b*1.9,4.);`,
};
export function mat(kind,o={}){
 const m=new THREE.MeshStandardMaterial({side:o.side??THREE.FrontSide,transparent:!!o.transparent,envMapIntensity:o.env??1});
 const u={uA:{value:new THREE.Color(o.a??'#888')},uB:{value:new THREE.Color(o.b??'#fff')},uC:{value:o.c instanceof THREE.Vector3?o.c:new THREE.Color(o.c??'#000')},uS:{value:o.s??3},uL:{value:o.l??0},uG:{value:o.glow??0},uGC:{value:new THREE.Color(o.gc??'#7af')},uT:U.time};
 m.userData.u=u;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
  s.vertexShader='varying vec3 vP;varying vec3 vK;varying vec3 vWP;attribute vec3 strand;uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vP=position;vK=strand;${kind=='hair'?'{float w=strand.y*strand.y;transformed.x+=sin(uT*1.7+strand.z*9.+position.y*5.)*.028*w;transformed.z+=cos(uT*1.3+strand.z*13.)*.022*w;}':''}`)
   .replace('#include <project_vertex>','#include <project_vertex>\n{vec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;vP=position+instanceMatrix[3].xyz;\n#endif\nvWP=(modelMatrix*wq).xyz;}');
  s.fragmentShader='varying vec3 vP;varying vec3 vK;varying vec3 vWP;uniform vec3 uA,uB,uC,uGC;uniform float uS,uT,uL,uG;\n'+GN+s.fragmentShader
   .replace('#include <color_fragment>',`vec3 P=vP,W=vWP,C=uA,E=vec3(0.);float R=.6,M=0.,H=0.;float fres=pow(1.-abs(dot(normalize(vNormal),normalize(vViewPosition))),2.);${KINDS[kind]}${o.extra||''}
     E+=uGC*uG*fres;diffuseColor.rgb=C;${o.alpha?`diffuseColor.a=${o.alpha};`:''}`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(R,.05,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=M;')
   .replace('#include <normal_fragment_maps>',`{vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);vec2 dh=vec2(dFdx(H),dFdy(H))*${(o.bump??1).toFixed(2)};vec3 r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dh.x*r1+dh.y*r2);
      vec3 nn=abs(dt)*normal-gr;float ln=length(nn);if(ln>1e-12)normal=nn/ln;}`)
   .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=E;');};
 m.customProgramCacheKey=()=>kind+(o.extra||'')+(o.alpha||'')+(o.bump??1);
 return m}
export const setU=(m,k,v)=>{const x=m.userData.u[k];x.value.isColor?x.value.set(v):x.value=v};
// ---------- bodies ----------
const CACHE={};
async function loadBody(n){if(CACHE[n])return CACHE[n];const j=await(await fetch('/assets/'+n+'.json')).json();const b=await(await fetch('/assets/'+n+'.bin')).arrayBuffer();
 const P={};for(const k in j.parts){const q=j.parts[k];let o=q.off;const f=(c,T,s)=>{const a=new T(b.slice(o,o+c*s));o+=c*s;return a};
  P[k]={pos:f(q.nv*3,Float32Array,4),nor:f(q.nv*3,Float32Array,4),w:f(q.nv*4,Float32Array,4),b:f(q.nv*4,Uint16Array,2),i:f(q.ni,Uint32Array,4)}}
 return CACHE[n]={bones:j.bones,P}}
function geom(p,tri){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p.pos,3));g.setAttribute('normal',new THREE.BufferAttribute(p.nor,3));
 g.setAttribute('skinWeight',new THREE.BufferAttribute(p.w,4));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(p.b,4));g.setAttribute('strand',new THREE.BufferAttribute(new Float32Array(p.pos.length),3));g.setIndex(new THREE.BufferAttribute(tri??p.i,1));return g}
export class God{
 constructor(body,o){this.o=o;this.body=body;this.B={};this.root=new THREE.Group();this.tick=[];
  const bs=body.bones.map(b=>{const x=new THREE.Bone();x.name=b.n;x.userData={h:V3(...b.h),t:V3(...b.t),p:b.p};this.B[b.n]=x;return x});
  body.bones.forEach((b,i)=>{const x=bs[i];if(b.p>=0){bs[b.p].add(x);x.position.copy(x.userData.h).sub(bs[b.p].userData.h)}else{this.root.add(x);x.position.copy(x.userData.h)}});
  this.root.updateMatrixWorld(true);this.skel=new THREE.Skeleton(bs);this.bs=bs;this.names=body.bones.map(b=>b.n);}
 skin(g,m){const s=new THREE.SkinnedMesh(g,m);s.bind(this.skel,new THREE.Matrix4());s.frustumCulled=false;s.castShadow=s.receiveShadow=true;this.root.add(s);return s}
 dom(p,v){let b=0,w=-1;for(let k=0;k<4;k++)if(p.w[v*4+k]>w){w=p.w[v*4+k];b=p.b[v*4+k]}return this.names[b]}
 // shell of the body (armour / clothing): pred(x,y,z,bone)->bool, offset outward
 shell(pred,off,m,flare){const p=this.body.P.body,n=p.pos.length/3,ok=new Uint8Array(n);for(let v=0;v<n;v++)ok[v]=pred(p.pos[v*3],p.pos[v*3+1],p.pos[v*3+2],this.dom(p,v))?1:0;
  const t=[];for(let i=0;i<p.i.length;i+=3)if(ok[p.i[i]]&&ok[p.i[i+1]]&&ok[p.i[i+2]])t.push(p.i[i],p.i[i+1],p.i[i+2]);
  const pos=p.pos.slice();for(let v=0;v<n;v++)if(ok[v]){const d=typeof off=='function'?off(pos[v*3],pos[v*3+1],pos[v*3+2]):off;for(let k=0;k<3;k++)pos[v*3+k]+=p.nor[v*3+k]*d}
  m.side=THREE.DoubleSide;return this.skin(geom({...p,pos},new Uint32Array(t)),m)}
 onlyBones(re,m){const p=this.body.P.body,t=[];for(let i=0;i<p.i.length;i+=3)if(re.test(this.dom(p,p.i[i])))t.push(p.i[i],p.i[i+1],p.i[i+2]);return this.skin(geom(p,new Uint32Array(t)),m)}
 clumps(list,m,bone){ // list of {pts:[V3],r,seed}
  const pos=[],nor=[],st=[],idx=[],wi=[],ww=[];const K=6;for(const c of list){const n=c.pts.length,base=pos.length/3;for(let i=0;i<n;i++){const p=c.pts[i],a=c.pts[Math.max(0,i-1)],b=c.pts[Math.min(n-1,i+1)];const T=b.clone().sub(a).normalize();
    const out=c.out.clone().sub(T.clone().multiplyScalar(c.out.dot(T))).normalize(),sd=T.clone().cross(out);const f=i/(n-1);const r=c.r*(Math.sin(Math.PI*Math.min(1,f*.82+.18))**.7+.02);
    for(let k=0;k<K;k++){const a=k/K*6.2832,x=Math.cos(a),y=Math.sin(a);const q=p.clone().addScaledVector(sd,x*r).addScaledVector(out,y*r*.5);pos.push(q.x,q.y,q.z);const N=sd.clone().multiplyScalar(x*.6).addScaledVector(out,y).normalize();nor.push(N.x,N.y,N.z);st.push(k/K,f,c.seed);
     const bi=(c.bone??bone);wi.push(this.names.indexOf(bi),this.names.indexOf('spine_03'),0,0);const w2=clamp((this.B.neck_01.userData.h.y-q.y)*3.5,0,.75)*(c.follow??1);ww.push(1-w2,w2,0,0)}
    if(i)for(let k=0;k<K;k++){const a=base+(i-1)*K+k,b2=base+(i-1)*K+(k+1)%K,c2=a+K,d=b2+K;idx.push(a,c2,b2,b2,c2,d)}}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('strand',new THREE.Float32BufferAttribute(st,3));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(wi,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(ww,4));g.setIndex(idx);m.side=THREE.DoubleSide;return this.skin(g,m)}
 headInfo(){if(this._h)return this._h;const p=this.body.P.body,e=this.body.P['helper-l-eye'],e2=this.body.P['helper-r-eye'];const c=V3(0,0,0);for(const q of[e,e2])for(let i=0;i<q.pos.length;i+=3)c.add(V3(q.pos[i],q.pos[i+1],q.pos[i+2]));c.multiplyScalar(3/(e.pos.length+e2.pos.length));
  let top=0,zf=-9,zb=9,xm=0;const vs=[];for(let v=0;v<p.pos.length/3;v++)if(this.dom(p,v)=='head'){const y=p.pos[v*3+1],z=p.pos[v*3+2];top=Math.max(top,y);zf=Math.max(zf,z);zb=Math.min(zb,z);if(y>c.y)xm=Math.max(xm,Math.abs(p.pos[v*3]));vs.push(v)}
  return this._h={eye:c,top,zf,zb,xm,vs,hh:top-c.y,mid:V3(0,c.y+(top-c.y)*.15,(zf+zb)/2-.005)}}
 hair({len=.35,n=620,r=.0095,m,curl=.5,seed=3,wild=0,line=.5}={}){const H=this.headInfo(),p=this.body.P.body,R=rng(seed),L=[];const C=H.mid,rad=V3(H.xm+.004,H.top-C.y,(H.zf-H.zb)/2);
  const pool=H.vs.filter(v=>{const x=p.pos[v*3],y=p.pos[v*3+1],z=p.pos[v*3+2];const front=(z-C.z)/rad.z;return y>H.eye.y+H.hh*(front>.1?line+.12*Math.abs(x)/H.xm*0:-.55+Math.max(0,front+.35)*1.6)&&!(front>.15&&y<H.eye.y+H.hh*line)});
  for(let i=0;i<n;i++){const v=pool[R()*pool.length|0];const N=V3(p.nor[v*3],p.nor[v*3+1],p.nor[v*3+2]),q=V3(p.pos[v*3],p.pos[v*3+1],p.pos[v*3+2]);const l=len*(.6+.6*R()),S=11,pts=[q.clone().addScaledVector(N,-.004)];let d=N.clone().multiplyScalar(.28+wild).add(V3(q.x*3.5,-.12,-.55-R()*.35)).normalize();const ph=R()*6.28,cf=9+R()*8,R0=R();
   for(let s=1;s<S;s++){const f=s/(S-1);d.add(V3(Math.sin(ph+f*cf)*curl*.3,-.42+wild*.2,Math.cos(ph+f*cf)*curl*.3)).normalize();const np=pts[s-1].clone().addScaledVector(d,l/(S-1));
    const e=np.clone().sub(C).divide(rad);const k=e.length();const kk0=1.05+.13*R0;if(np.y>H.eye.y-H.hh*1.1&&k<kk0)np.copy(e.multiplyScalar(kk0/k).multiply(rad).add(C));
    if(np.z>C.z+.01&&np.y<H.eye.y+H.hh*.62&&np.y>H.eye.y-H.hh*1.5){const mx=H.xm*(1.0+.22*R0);if(Math.abs(np.x)<mx)np.x=lerp(np.x,(q.x||R0-.5)>0?mx:-mx,.8);np.z=lerp(np.z,Math.min(np.z,C.z+.05*R0),.7)}
    const ny=this.B.neck_01.userData.h.y;if(np.y<ny+.03){const sh=V3(np.x/.2,0,(np.z+.01)/.1);const kk=sh.length();if(kk<1){sh.multiplyScalar(1/Math.max(kk,.2));np.x=lerp(np.x,sh.x*.2,.35);np.z=sh.z*.1-.01}}
    pts.push(np)}
   L.push({pts,r:r*(.7+.6*R()),seed:R(),out:N})}
  return this.clumps(L,m,'head')}
 beard({len=.2,n=260,r=.009,m,seed=8,curl=.5,point=.5,must=true}={}){const H=this.headInfo(),p=this.body.P.body,R=rng(seed),L=[];const my=H.eye.y-H.hh*.62; // mouth height approx
  const pool=H.vs.filter(v=>{const x=Math.abs(p.pos[v*3]),y=p.pos[v*3+1],z=p.pos[v*3+2];return z>H.mid.z+.012&&p.nor[v*3+2]>-.3&&y<my+(x/H.xm)**2*H.hh*.75-H.hh*.06&&y>H.eye.y-H.hh*1.35&&!(x<.022&&y>my-H.hh*.2)});
  const mu=H.vs.filter(v=>{const x=Math.abs(p.pos[v*3]),y=p.pos[v*3+1],z=p.pos[v*3+2];return z>H.mid.z+.05&&x<.026&&y>my+H.hh*.0&&y<my+H.hh*.12});
  for(let i=0;i<n+(must?50:0);i++){const M=i>=n&&mu.length;const pl=M?mu:pool;const v=pl[R()*pl.length|0];const N=V3(p.nor[v*3],p.nor[v*3+1],p.nor[v*3+2]),q=V3(p.pos[v*3],p.pos[v*3+1],p.pos[v*3+2]);const cx=1-Math.abs(q.x)/H.xm;const l=M?.05+.03*R():len*(.35+.75*cx)*(.75+.5*R()),S=9,pts=[q.clone().addScaledVector(N,-.003)];
   let d=M?V3(Math.sign(q.x||R()-.5)*1.1,-.5,.35).normalize():N.clone().multiplyScalar(.6).add(V3(0,-.7,.25)).normalize();const ph=R()*6.28,cf=8+R()*7;for(let s=1;s<S;s++){const f=s/(S-1);d.add(V3(Math.sin(ph+f*cf)*curl*.28-q.x*point*3*f,-.3,Math.cos(ph+f*cf)*curl*.2+.02)).normalize();pts.push(pts[s-1].clone().addScaledVector(d,l/(S-1)))}
   L.push({pts,r:r*(M?.6:.7+.6*R()),seed:R(),out:N,follow:.35})}
  return this.clumps(L,m,'head')}
 brows(m,k=1){const H=this.headInfo(),L=[],R=rng(5);for(const s of[-1,1])for(let i=0;i<14;i++){const f=i/13;const a=V3(s*lerp(.012,.052,f),H.eye.y+.02+Math.sin(f*2.2)*.009,H.eye.z+.026-f*f*.02);const pts=[];for(let j=0;j<5;j++)pts.push(a.clone().add(V3(s*j*.0055,.001*j-.0004*j*j,-.0012*j)));L.push({pts,r:.0048*k,seed:R(),out:V3(0,.3,1),follow:0})}return this.clumps(L,m,'head')}
 eyes(m){for(const k of['helper-l-eye','helper-r-eye'])this.skin(geom(this.body.P[k]),m).castShadow=false}
 attach(bone,obj,at){ // obj placed in bind-space coordinates relative to bone head
  const b=this.B[bone];b.add(obj);if(at)obj.position.copy(at);return obj}
 handPos(s){const B=this.B;return B['middle_01_'+s].userData.h.clone().sub(B['hand_'+s].userData.h)}
 ground(y=0){this.root.position.y=0;this.root.updateMatrixWorld(true);let m=1e9;const v=V3(0,0,0);for(const s of['l','r'])for(const n of['foot_','ball_','calf_']){const b=this.B[n+s];const k=(n=='calf_'?.06:n=='foot_'?b.userData.h.y*.95:.025)*this.root.scale.y;v.setFromMatrixPosition(b.matrixWorld);m=Math.min(m,v.y-k)}this.root.position.y=y-m;this.root.updateMatrixWorld(true);return this}
 wp(n){this.root.updateMatrixWorld(true);return V3(0,0,0).setFromMatrixPosition(this.B[n].matrixWorld)}
 // pose: {bone:[dx,dy,dz]} = desired world(character)-space direction for the bone; or bone:{e:[x,y,z]} euler added in parent space; fist_l/fist_r: 0..1
 pose(P){const Q={};for(let i=0;i<this.bs.length;i++){const b=this.bs[i],n=b.name,pi=b.userData.p,pq=pi>=0?Q[pi]:new THREE.Quaternion();let w=pq.clone();const c=P[n];
   if(c){if(Array.isArray(c)){const bd=b.userData.t.clone().sub(b.userData.h).normalize();const cur=bd.applyQuaternion(w);w.premultiply(new THREE.Quaternion().setFromUnitVectors(cur,V3(...c).normalize()))}
     if(c.e)w.premultiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...c.e)))}
   const m=/^(index|middle|ring|pinky|thumb)_0(\d)_(l|r)$/.exec(n);if(m){const s=m[3],f=P['fist_'+s]??.25;const K=this.B['pinky_01_'+s].userData.h.clone().sub(this.B['index_01_'+s].userData.h).normalize();const d=this.B['middle_01_'+s].userData.h.clone().sub(this.B['hand_'+s].userData.h).normalize();
     const ang=(m[1]=='thumb'?(m[2]=='1'?.25:.7):1.35)*f;const ax=(m[1]=='thumb'?d.clone().multiplyScalar(s=='l'?1:1).add(K.clone().multiplyScalar(.6)).normalize():K).clone().applyQuaternion(w);w.premultiply(new THREE.Quaternion().setFromAxisAngle(ax,(s=='l'?1:-1)*ang*(this.o.fs??1)))}
   Q[i]=w;b.quaternion.copy(pq.clone().invert().multiply(w))}
  return this}
}
export const mixPose=(a,b,t)=>{const o={};for(const k of new Set([...Object.keys(a),...Object.keys(b)])){const x=a[k],y=b[k];if(typeof x=='number'||typeof y=='number')o[k]=lerp(x??.25,y??.25,t);else if(Array.isArray(x)&&Array.isArray(y)){const u=V3(...x).normalize().lerp(V3(...y).normalize(),t);o[k]=[u.x,u.y+1e-4,u.z]}else if((x??y).e){const X=x?.e??[0,0,0],Y=y?.e??[0,0,0];o[k]={e:X.map((v,i)=>lerp(v,Y[i],t))}}else o[k]=x??y}return o};
export async function god(body='titan',o={}){return new God(await loadBody(body),o)}
// ---------- environment pieces ----------
export function skyDome({a='#02030c',b='#1a2a6e',c='#6a2bb0',h='#0a1030',star=1,neb=1,band=.5,r=400,sun=null}={}){
 const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{uT:U.time,A:{value:new THREE.Color(a)},B:{value:new THREE.Color(b)},C:{value:new THREE.Color(c)},HZ:{value:new THREE.Color(h)},st:{value:star},ne:{value:neb},bd:{value:band}},
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec3 d;uniform float uT,st,ne,bd;uniform vec3 A,B,C,HZ;'+GN+`void main(){vec3 p=normalize(d);float n=gf(p*3.+vec3(0,uT*.012,0));float m=gf(p*6.5+n*1.5+4.);float ba=exp(-pow((p.y*.8+p.x*.45-.35+n*.3)/.32,2.));
  vec3 c=A+B*pow(n,2.2)*1.3*ne+C*pow(m,3.)*3.2*ba*ne*bd*2.;c=mix(c,HZ,pow(1.-clamp(p.y+.02,0.,1.),7.));
  float up=smoothstep(-.02,.2,p.y);c+=st*up*(vec3(.75,.85,1.)*stars(p,60.,.86)*1.6+vec3(1.,.9,.8)*stars(p+3.,120.,.84)*.9+vec3(.8,.9,1.)*stars(p+7.,27.,.955)*3.)*(.5+ba);gl_FragColor=vec4(c,1.);}`});
 const s=new THREE.Mesh(new THREE.SphereGeometry(r,48,32),m);s.frustumCulled=false;s.renderOrder=-10;return s}
export function terrain({size=160,seg=220,f,m,y=0}){const g=new THREE.PlaneGeometry(size,size,seg,seg);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,f(p.getX(i),p.getZ(i)));g.computeVertexNormals();const o=new THREE.Mesh(g,m);o.position.y=y;o.receiveShadow=true;return o}
export function boulder(r,m,seed=1,det=4){const g=new THREE.IcosahedronGeometry(r,det);const p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V3(p.getX(i),p.getY(i),p.getZ(i));const n=v.clone().normalize();const k=.72+.55*fbm(n.x*1.7+seed*5,n.y*1.7,n.z*1.7+seed)+.1*ridge(n.x*3+seed,n.y*3+n.z*3,3);v.multiplyScalar(k);p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();const o=new THREE.Mesh(g,m);o.castShadow=true;o.receiveShadow=true;return o}
export function sparks({n=300,box=[10,8,10],at=[0,3,0],col='#ff8a30',size=.06,vel=[0,.6,0],turb=.5,seed=4,soft=0,op=1}){const R=rng(seed),p=new Float32Array(n*3),s=new Float32Array(n*3);for(let i=0;i<n;i++){for(let k=0;k<3;k++)p[i*3+k]=R();s[i*3]=R();s[i*3+1]=R();s[i*3+2]=R()}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('sd',new THREE.BufferAttribute(s,3));
 const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:soft==2?THREE.NormalBlending:THREE.AdditiveBlending,uniforms:{uT:U.time,bx:{value:V3(...box)},at:{value:V3(...at)},vl:{value:V3(...vel)},c:{value:new THREE.Color(col)},sz:{value:size},tb:{value:turb},op:{value:op},H:U.H},
 vertexShader:'attribute vec3 sd;uniform float uT,sz,tb,H;uniform vec3 bx,at,vl;varying float a;void main(){vec3 q=fract(position+vl*uT*(.5+sd.x)/bx);vec3 e=min(q,1.-q);a=smoothstep(0.,.12,min(e.x,min(e.y,e.z)))*(.55+.45*sin(uT*(2.+6.*sd.y)+sd.z*30.));vec3 w=(q-.5)*bx+at+tb*vec3(sin(uT*.9+sd.x*40.),sin(uT*.7+sd.y*40.)*.4,cos(uT*.8+sd.z*40.));vec4 v=viewMatrix*vec4(w,1.);a*=smoothstep(.8,2.2,-v.z);gl_Position=projectionMatrix*v;gl_PointSize=min(40.,max(2.,.62*sz*(.4+1.2*sd.y)*H*projectionMatrix[1][1]/max(.3,-v.z)));}',
 fragmentShader:`uniform vec3 c;uniform float op;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;float k=${soft?'pow(max(0.,1.-d),1.6)':'smoothstep(1.,.15,d)'};gl_FragColor=vec4(c*${soft==2?'1.':'2.'},k*a*op);}`});
 const o=new THREE.Points(g,m);o.frustumCulled=false;return o}
U.H={value:1280};
export function puffs({n=24,box=[30,4,20],at=[0,0,0],col='#8899cc',lit='#ffffff',size=9,op=.5,seed=2,drift=.3,add=false}){const R=rng(seed),G=new THREE.Group();const geo=new THREE.PlaneGeometry(1,1);
 for(let i=0;i<n;i++){const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,uniforms:{uT:U.time,c:{value:new THREE.Color(col)},l:{value:new THREE.Color(lit)},o:{value:op*(.6+.6*R())},s:{value:R()*50}},
  vertexShader:'varying vec2 u;uniform float uT;void main(){u=uv;vec4 v=modelViewMatrix*vec4(0,0,0,1);v.xy+=position.xy*vec2(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz));gl_Position=projectionMatrix*v;}',
  fragmentShader:'varying vec2 u;uniform float uT,o,s;uniform vec3 c,l;'+GN+'void main(){vec2 p=u-.5;float r=length(p)*2.;if(r>1.)discard;float n=gf2(vec3(p*3.2+s,s+uT*.12))*.75+gn(vec3(p*13.+s,s+uT*.2))*.25;float a=smoothstep(.25,.85,n+(1.-r)*.75-.35)*(1.-r*r);gl_FragColor=vec4(mix(c,l,smoothstep(.3,.8,n+p.y*.7)),a*o);}'});
  const q=new THREE.Mesh(geo,m);q.position.set(at[0]+(R()-.5)*box[0],at[1]+(R()-.5)*box[1],at[2]+(R()-.5)*box[2]);const s=size*(.6+.9*R());q.scale.set(s*1.5,s,1);q.userData.x=q.position.x;q.userData.k=(R()-.3)*drift;G.add(q)}
 G.userData.tick=t=>{for(const q of G.children)q.position.x=q.userData.x+q.userData.k*t};return G}
export function bolt(a,b,{r=.05,col='#bfe0ff',seg=14,jag=.35,seed=1,branch=3,pow=6}={}){const G=new THREE.Group();const m=new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(pow),fog:false});G.userData={a,b,r,seg,jag,branch,m,s:-1};
 G.userData.set=s=>{if(s==G.userData.s)return;G.userData.s=s;G.traverse(x=>x.geometry&&x.geometry.dispose());G.clear();const R=rng(s*97+seed);const path=(p,q,n,j)=>{const L=p.distanceTo(q),o=[];for(let i=0;i<=n;i++){const f=i/n,e=Math.sin(Math.PI*f)**.5*j*L*.2;o.push(p.clone().lerp(q,f).add(V3((R()-.5)*e,(R()-.5)*e*.6,(R()-.5)*e)))}return o};
  const tube=(pts,r)=>{for(let i=0;i<pts.length-1;i++){const L=pts[i].distanceTo(pts[i+1]);const c=new THREE.Mesh(new THREE.CylinderGeometry(r*(1-(i+1)/pts.length*.6),r*(1-i/pts.length*.6),L*1.04,5,1),m);c.position.copy(pts[i]).lerp(pts[i+1],.5);c.quaternion.setFromUnitVectors(V3(0,1,0),pts[i+1].clone().sub(pts[i]).normalize());G.add(c)}};
  const main=path(a,b,seg,jag);tube(main,r);for(let k=0;k<branch;k++){const i=2+(R()*(seg-4)|0),L=a.distanceTo(b);tube(path(main[i],main[i].clone().add(V3((R()-.5)*.8,(R()-.7)*.5,(R()-.5)*.5).multiplyScalar(L*.45)),6,jag),r*.45)}};
 G.userData.set(0);return G}
export function column(h,r,m,broken=0){const g=new THREE.CylinderGeometry(r*.84,r,h,60,10);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),a=Math.atan2(z,x),k=1-.06*Math.abs(Math.sin(a*10));p.setX(i,x*k);p.setZ(i,z*k);if(broken&&p.getY(i)>h/2-.01)p.setY(i,h/2-broken*fbm(x*3+h,z*3)*1.5)}g.computeVertexNormals();const G=new THREE.Group();const c=new THREE.Mesh(g,m);c.position.y=h/2;G.add(c);
 if(!broken){const t=new THREE.Mesh(new THREE.CylinderGeometry(r*1.35,r*.9,r*.5,32),m);t.position.y=h+r*.25;G.add(t);const q=new THREE.Mesh(new THREE.BoxGeometry(r*2.9,r*.4,r*2.9),m);q.position.y=h+r*.7;G.add(q)}const bb=new THREE.Mesh(new THREE.BoxGeometry(r*2.8,r*.4,r*2.8),m);bb.position.y=.1;G.add(bb);G.traverse(o=>{o.castShadow=o.receiveShadow=true});return G}
export function tubeAlong(pts,r,m,seg=60,rad=8,taper){const c=new THREE.CatmullRomCurve3(pts);const g=new THREE.TubeGeometry(c,seg,r,rad,false);if(taper){const p=g.attributes.position;for(let i=0;i<=seg;i++){const o=c.getPointAt(i/seg),k=taper(i/seg);for(let j=0;j<=rad;j++){const q=i*(rad+1)+j;p.setXYZ(q,o.x+(p.getX(q)-o.x)*k,o.y+(p.getY(q)-o.y)*k,o.z+(p.getZ(q)-o.z)*k)}}g.computeVertexNormals()}const o=new THREE.Mesh(g,m);o.castShadow=true;return o}
// ---------- renderer + post ----------
export class Stage{
 constructor(W,H,ms=0){this.W=W;this.H=H;const r=this.r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.NoToneMapping;document.body.appendChild(r.domElement);
  U.H.value=H;const T=(w,h,s)=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:s||0,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});this.main=T(W,H,ms);this.lv=[4,8,16,32].map(k=>[T(W/k|0,H/k|0),T(W/k|0,H/k|0)]);
  this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.qs=new THREE.Scene();this.qs.add(this.q);this.qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);const M=(f,u)=>new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0,1);}',fragmentShader:'varying vec2 u;'+f});
  this.br=M('uniform sampler2D t;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec3 q=min(texture2D(t,u+d*(vec2(x,y)*2.-1.)).rgb,vec3(14.));float l=max(q.r,max(q.g,q.b));c+=q*smoothstep(th,th+1.,l);}gl_FragColor=vec4(c*.25,1);}',{t:{value:null},d:{value:new THREE.Vector2(1/W,1/H)},th:{value:.95}});
  this.bl=M('uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.227;c+=(texture2D(t,u+d*1.385).rgb+texture2D(t,u-d*1.385).rgb)*.316;c+=(texture2D(t,u+d*3.231).rgb+texture2D(t,u-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1);}',{t:{value:null},d:{value:new THREE.Vector2()}});
  this.co=M(`uniform sampler2D t,a,b,c,e;uniform float bm,ex,vg,sd,fl,sat,fade;uniform vec3 gr,tint;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23))+sd)*43758.5);}
   vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
   void main(){vec3 k=texture2D(t,u).rgb;vec3 g=texture2D(a,u).rgb*.5+texture2D(b,u).rgb*.6+texture2D(c,u).rgb*.7+texture2D(e,u).rgb*.8;k+=g*bm;k+=fl*vec3(.75,.85,1.);k*=ex*tint;k=aces(k);float l=dot(k,vec3(.3,.59,.11));k=mix(vec3(l),k,sat);k=pow(k,vec3(1./2.2));k=mix(k,k*k*(3.-2.*k),.35);vec2 q=u-.5;k*=1.-vg*dot(q,q)*1.9;k+=(h(u)-.5)*.025;gl_FragColor=vec4(k*fade,1);}`,{t:{value:null},a:{value:null},b:{value:null},c:{value:null},e:{value:null},bm:{value:.34},ex:{value:1.1},vg:{value:.75},sd:{value:0},fl:{value:0},sat:{value:1.12},fade:{value:1},gr:{value:V3(0,0,0)},tint:{value:new THREE.Color('#fff')}});
  this.ldr=new THREE.WebGLRenderTarget(W,H,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
  this.fx=M(`uniform sampler2D t;uniform vec2 d;float L(vec3 c){return dot(c,vec3(.299,.587,.114));}void main(){vec3 m=texture2D(t,u).rgb;float a=L(texture2D(t,u+d*vec2(-1,-1)).rgb),b=L(texture2D(t,u+d*vec2(1,-1)).rgb),c=L(texture2D(t,u+d*vec2(-1,1)).rgb),e=L(texture2D(t,u+d*vec2(1,1)).rgb),o=L(m);float mn=min(o,min(min(a,b),min(c,e))),mx=max(o,max(max(a,b),max(c,e)));
   vec2 v=vec2(-((a+b)-(c+e)),((a+c)-(b+e)));float r=max((a+b+c+e)*.03125,.0078);v=clamp(v/(min(abs(v.x),abs(v.y))+r),-8.,8.)*d;vec3 A=.5*(texture2D(t,u+v*(1./3.-.5)).rgb+texture2D(t,u+v*(2./3.-.5)).rgb);vec3 B=A*.5+.25*(texture2D(t,u-v*.5).rgb+texture2D(t,u+v*.5).rgb);float l=L(B);gl_FragColor=vec4((l<mn||l>mx)?A:B,1.);}`,{t:{value:this.ldr.texture},d:{value:new THREE.Vector2(1/W,1/H)}});
  this.flash=0}
 env(scene,{sky='#16224a',ground='#1a0d06',hot='#ffd9a0',hot2='#4a7dff',k=6}={}){const s=new THREE.Scene();s.background=new THREE.Color(sky).multiplyScalar(.5);const add=(c,k,x,y,z,w,h)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};add(hot,k,6,5,5,5,5);add(hot2,k*.8,-8,3,-2,4,9);add(ground,1.5,0,-6,0,30,30);add(hot,k*.4,-2,8,3,3,3);const p=new THREE.PMREMGenerator(this.r);scene.environment=p.fromScene(s,.04).texture}
 pass(m,t){this.q.material=m;this.r.setRenderTarget(t);this.r.render(this.qs,this.qc)}
 render(scene,cam,i){const r=this.r;r.setRenderTarget(this.main);r.render(scene,cam);this.br.uniforms.t.value=this.main.texture;this.pass(this.br,this.lv[0][0]);
  let src=this.lv[0][0];for(let k=0;k<4;k++){const[A,B]=this.lv[k];this.bl.uniforms.t.value=src.texture;this.bl.uniforms.d.value.set(1/A.width,0);this.pass(this.bl,B);this.bl.uniforms.t.value=B.texture;this.bl.uniforms.d.value.set(0,1/A.height);this.pass(this.bl,A);src=A}
  const u=this.co.uniforms;u.t.value=this.main.texture;['a','b','c','e'].forEach((n,k)=>u[n].value=this.lv[k][0].texture);u.sd.value=i*.137%10;u.fl.value=this.flash;this.pass(this.co,this.ldr);this.pass(this.fx,null)}
}
