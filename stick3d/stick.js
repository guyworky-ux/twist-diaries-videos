// STICK3D for "Who Gets 100%?": real 3D stick figures (white, clean) in a dark moody world, three.js + engine.js post (bloom/ACES/FXAA).
// Inspired by the TECHNIQUE of the user's liked videos (minimal white stickmen, dark blocks, coloured lights, camera follows); own scenes and characters.
import * as E from '/engine.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
const WHITE=new THREE.MeshStandardMaterial({color:'#ffffff',roughness:.5,metalness:0,emissive:'#3a3a3a'});
function limb(len,r,m){const g=new THREE.Group();const c=new THREE.Mesh(new THREE.CapsuleGeometry(r,len,6,12),m);c.position.y=-len/2;c.castShadow=true;g.add(c);return g}
// figure: height ~1.8; returns {root,parts,label}
export function Stick(name,col,{scale=1,thick=1}={}){
  const m=WHITE.clone(); const acc=new THREE.MeshStandardMaterial({color:col,emissive:col,emissiveIntensity:1.4,roughness:.4});
  const R=.045*thick, root=new THREE.Group(), hip=new THREE.Group(); root.add(hip); hip.position.y=.95;
  const spine=new THREE.Group(); hip.add(spine); const sm_=new THREE.Mesh(new THREE.CapsuleGeometry(R*1.15,.5,6,12),m); sm_.position.y=.25; sm_.castShadow=true; spine.add(sm_);
  const chest=new THREE.Group(); chest.position.y=.5; spine.add(chest);
  const head=new THREE.Mesh(new THREE.SphereGeometry(.16,24,18),m); head.position.y=.24; head.castShadow=true; chest.add(head);
  const band=new THREE.Mesh(new THREE.TorusGeometry(.162,.022,8,32),acc); band.rotation.x=Math.PI/2; band.position.y=.03; head.add(band);   // colour identity
  const mk=(side,arm)=>{const up=limb(arm?.32:.42,R,m), lo=limb(arm?.3:.42,R*.92,m); lo.position.y=arm?-.34:-.44; up.add(lo);
    const end=new THREE.Mesh(new THREE.SphereGeometry(R*1.5,12,10),m); end.position.y=arm?-.32:-.44; lo.add(end);
    if(arm){up.position.set(side*.17,0,0); chest.add(up)} else {up.position.set(side*.1,0,0); hip.add(up)}
    return {up,lo}};
  const P={hip,spine,chest,head,la:mk(1,1),ra:mk(-1,1),ll:mk(1,0),rl:mk(-1,0)};
  // label sprite
  const cv=document.createElement('canvas'); cv.width=512; cv.height=128; const x=cv.getContext('2d'); x.font='bold 74px Anton, Impact, Arial Black, sans-serif'; x.textAlign='center'; x.textBaseline='middle';
  x.lineWidth=12; x.strokeStyle='rgba(0,0,0,.85)'; x.strokeText(name,256,64); x.fillStyle=col; x.fillText(name,256,64);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(cv),depthTest:false,fog:false})); sp.scale.set(1.5,.375,1); sp.position.y=2.3; sp.renderOrder=10; root.add(sp);
  root.scale.setScalar(scale); return {root,P,label:sp,acc}
}
// poses: set joint angles (radians, x = forward swing)
export function run(f,ph,k=1){const P=f.P,s=Math.sin(ph),c=Math.cos(ph);
  P.hip.position.y=.95+.06*Math.abs(c)*k; P.spine.rotation.x=-.28*k; P.head.rotation.x=.18*k;
  P.ll.up.rotation.x= .95*s*k; P.ll.lo.rotation.x=-(.25+.9*Math.max(0,-c))*k; P.rl.up.rotation.x=-.95*s*k; P.rl.lo.rotation.x=-(.25+.9*Math.max(0,c))*k;
  P.la.up.rotation.x=-1.0*s*k; P.la.lo.rotation.x=1.3*k; P.ra.up.rotation.x=1.0*s*k; P.ra.lo.rotation.x=1.3*k; P.la.up.rotation.z=.12; P.ra.up.rotation.z=-.12}
export function fall(f,u){const P=f.P; f.root.rotation.x=lerp(0,-1.45,ss(0,1,u)); P.la.up.rotation.x=-2.6*u; P.ra.up.rotation.x=-2.4*u; P.ll.up.rotation.x=.3; P.rl.up.rotation.x=-.2}
// world pieces
export function corridor(sc,len=260){const G=new THREE.Group();const rock=new THREE.MeshStandardMaterial({color:'#2a2d36',roughness:.85});const dark=new THREE.MeshStandardMaterial({color:'#14161d',roughness:.9});
  const fl=new THREE.Mesh(new THREE.BoxGeometry(9,1,len),rock); fl.position.set(0,-.5,-len/2+20); fl.receiveShadow=true; G.add(fl);
  const R=rng(7);
  for(let z=20;z>-len+20;z-=3.2){for(const s of[-1,1]){const h=4+R()*10;const b=new THREE.Mesh(new THREE.BoxGeometry(2.5+R()*2,h,3.1),dark);b.position.set(s*(5.6+R()*1.2),h/2-.5,z);b.receiveShadow=b.castShadow=true;G.add(b)}
    if(R()<.22){const lc=['#ff3b3b','#ffb030','#3b8bff'][R()*3|0];const l=new THREE.Mesh(new THREE.BoxGeometry(.12,1.4,.12),new THREE.MeshBasicMaterial({color:new THREE.Color(lc).multiplyScalar(6)}));const s=R()<.5?-1:1;l.position.set(s*4.35,1.6,z);G.add(l)}}
  sc.add(G);return G}
export const SCENES={};
// ---- TEST: WHO OUTRUNS THE BOULDER? 4 run at the same time toward the camera, the boulder chases
SCENES.boulder_test=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#05060b');sc.fog=new THREE.Fog('#05060b',12,60);st.env(sc,{sky:'#0b1020',ground:'#101010',hot:'#ffd0a0',hot2:'#5a7dff',k:3});
  corridor(sc);
  const key=new THREE.DirectionalLight('#dfe6ff',2.2);key.position.set(6,12,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:60});sc.add(key);sc.add(key.target);
  sc.add(new THREE.HemisphereLight('#8090b0','#151515',.9));const back=new THREE.DirectionalLight('#6a8cff',1.1);sc.add(back);sc.add(back.target);
  const rim=new THREE.PointLight('#ff6a30',6,14,2);sc.add(rim);
  const C=[['MONEY','#38e07a'],['TALENT','#ffcc22'],['MADNESS','#ff2a3a'],['HARD WORK','#ff7a22']];
  const F=C.map(([n,c],i)=>{const f=Stick(n,c);f.root.position.x=(1.5-i)*1.1;sc.add(f.root);return f});
  const rockM=new THREE.MeshStandardMaterial({color:'#6a6058',roughness:.9});const bd=E.boulder(2.6,rockM,3,4);bd.castShadow=true;const bg=new THREE.Group();bg.add(bd);sc.add(bg);
  const dust=E.puffs({n:30,box:[8,1.5,3],col:'#7a6a5a',lit:'#c8b8a0',size:2.2,op:.35,seed:5});sc.add(dust);
  const SP=6.2;   // forward speed m/s (toward -z)
  return t=>{const Z=-SP*t;
    F.forEach((f,i)=>{let z=Z, ph=t*11+i*1.7, lag=0;
      if(i==0) lag=ss(3,6,t)*3.2;                     // Money slows down (heavy)
      if(i==3) lag=.6+.3*Math.sin(t*.8);              // Hard Work steady
      if(i==1) lag=-.8*ss(1,4,t);                     // Talent pulls ahead
      if(i==2) lag=.4*Math.sin(t*3)-.3;               // Madness zig-zags
      f.root.position.z=z+lag; f.root.position.x=(1.5-i)*1.1+(i==2?.5*Math.sin(t*4):0);
      if(i==0&&t>6.2){fall(f,(t-6.2)/.4); f.root.position.z=Z+3.2-(t-6.2)*0; } else run(f,ph,i==0?lerp(1,.7,ss(3,6,t)):1);
      if(i==0&&t>6.6) f.root.visible=false});
    const bz=Z+5.2-ss(2,6,t)*1.4; bg.position.set(0,2.6,bz); bd.rotation.x=-t*SP/2.6; rim.position.set(0,5.8,bz+1.5);
    dust.position.set(0,.2,bz+1.5);
    cam.position.set(.6+.35*Math.sin(t*.7),1.5+.06*Math.sin(t*11),Z-5.2); cam.lookAt(0,1.7,Z+2.5); cam.fov=x.v?66:42; cam.updateProjectionMatrix();
    key.position.set(4,10,Z-9); key.target.position.set(0,0,Z+2); back.position.set(-3,6,Z+9); back.target.position.set(0,1,Z)}};
