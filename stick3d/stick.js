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

// ===================== STORY 1: "They laughed at him" =====================
// extra figure controls: fat k (0 slim .. 1 heavy), poses
export function fatify(f,k){const P=f.P;if(!f.belly){const m=f.P.spine.children[0].material;f.belly=new THREE.Mesh(new THREE.SphereGeometry(.26,24,18),m);f.belly.castShadow=true;f.belly.position.set(0,.2,-.06);P.spine.add(f.belly);
  f.lm=[];f.root.traverse(o=>{if(o.isMesh&&o.geometry.type=='CapsuleGeometry')f.lm.push(o)})}
  f.belly.visible=k>.02;f.belly.scale.set(1.05*k,.95*k,1.15*k);f.belly.position.set(0,.16,-.1*k);f.lm.forEach(o=>{o.scale.x=o.scale.z=1+.55*k});P.head.scale.setScalar(1+.12*k)}
const Z0={x:0,y:0,z:0};
export function rest(f){const P=f.P;f.root.rotation.set(0,f.root.rotation.y,0);P.hip.position.y=.95;for(const k of['spine','head','chest'])P[k].rotation.set(0,0,0);for(const s of['la','ra','ll','rl']){P[s].up.rotation.set(0,0,s=='la'?.12:s=='ra'?-.12:0);P[s].lo.rotation.set(0,0,0)}}
export function walk(f,ph,k=1){run(f,ph,.45*k);f.P.hip.position.y=.95+.025*Math.abs(Math.cos(ph));f.P.spine.rotation.x=-.05;f.P.la.lo.rotation.x=.35;f.P.ra.lo.rotation.x=.35}
export function sit(f){const P=f.P;rest(f);P.hip.position.y=.55;P.ll.up.rotation.x=1.5;P.rl.up.rotation.x=1.5;P.ll.lo.rotation.x=-1.5;P.rl.lo.rotation.x=-1.5;P.spine.rotation.x=.12}
export function eat(f,t){const P=f.P;const u=.5+.5*Math.sin(t*5);P.ra.up.rotation.x=.55+.55*u;P.ra.lo.rotation.x=1.2+1.0*u;P.la.up.rotation.x=.5;P.la.lo.rotation.x=1.1;P.head.rotation.x=-.1*u}
export function laugh(f,t,i=0){const P=f.P;rest(f);const b=Math.abs(Math.sin(t*9+i));P.spine.rotation.x=.3+.15*b;P.head.rotation.x=-.4;P.ra.up.rotation.x=1.45;P.ra.lo.rotation.x=.1;P.la.up.rotation.x=.4;P.la.lo.rotation.x=1.7;P.hip.position.y=.95-.03*b}
export function sad(f,u=1){const P=f.P;rest(f);P.head.rotation.x=.55*u;P.spine.rotation.x=.18*u;P.la.up.rotation.z=.04;P.ra.up.rotation.z=-.04}
export function fists(f,u=1){const P=f.P;rest(f);P.la.up.rotation.x=.35*u;P.ra.up.rotation.x=.35*u;P.la.lo.rotation.x=2.1*u;P.ra.lo.rotation.x=2.1*u;P.spine.rotation.x=-.05*u}
export function knees(f){const P=f.P;rest(f);P.hip.position.y=.86;P.spine.rotation.x=.95;P.head.rotation.x=-.6;P.la.up.rotation.x=.7;P.ra.up.rotation.x=.7;P.la.lo.rotation.x=.3;P.ra.lo.rotation.x=.3;P.ll.up.rotation.x=.35;P.rl.up.rotation.x=.35;P.ll.lo.rotation.x=-.45;P.rl.lo.rotation.x=-.45}
export function victory(f,t){const P=f.P;rest(f);P.la.up.rotation.x=2.9;P.ra.up.rotation.x=2.9;P.la.up.rotation.z=.35;P.ra.up.rotation.z=-.35;P.la.lo.rotation.x=.2+.2*Math.sin(t*6);P.ra.lo.rotation.x=.2;P.spine.rotation.x=-.12;P.head.rotation.x=-.35}
function box(w,h,d,c,{e=0,x=0,y=0,z=0,sh=true}={}){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),e?new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(e)}):new THREE.MeshStandardMaterial({color:c,roughness:.8}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=sh;return m}
function burger(){const G=new THREE.Group();[['#c98a3a',.09,.05],['#4a2a18',.1,.03],['#f2c230',.105,.012],['#4ab040',.11,.012],['#c98a3a',.09,.045]].reduce((y,[c,r,h])=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r*1.02,h,20),new THREE.MeshStandardMaterial({color:c,roughness:.7}));m.position.y=y+h/2;G.add(m);return y+h},0);return G}
function lights(sc,{key='#dfe6ff',k=2.2,back='#6a8cff',kb=1.1,hemi=.9}={}){const L=new THREE.DirectionalLight(key,k);L.castShadow=true;L.shadow.mapSize.set(2048,2048);Object.assign(L.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:.5,far:60});sc.add(L);sc.add(L.target);
  const Bk=new THREE.DirectionalLight(back,kb);sc.add(Bk);sc.add(Bk.target);sc.add(new THREE.HemisphereLight('#8090b0','#151515',hemi));return [L,Bk]}
function room(sc){const G=new THREE.Group();G.add(box(10,.2,10,'#2b2420',{y:-.1}));G.add(box(10,5,.2,'#3a3a46',{y:2.4,z:-2.2}));G.add(box(.2,5,10,'#33333d',{x:-3.6,y:2.4}));
  G.add(box(2.6,.5,1,'#5a3f6a',{y:.25,z:-1.4}));G.add(box(2.6,.9,.3,'#5a3f6a',{y:.75,z:-1.95}));                       // couch
  G.add(box(1.6,1,.12,'#111',{y:1.3,z:2.6,sh:false}));const scr=box(1.45,.85,.02,'#9ec7ff',{e:3,y:1.3,z:2.53,sh:false});G.add(scr);G.add(box(1.2,.5,.6,'#222',{y:.25,z:2.6}));
  for(let i=0;i<7;i++){const w=box(.25,.05,.3,['#d33','#fc3','#e83'][i%3],{x:-1.3+i*.4,y:.03,z:-.4+((i*37)%5)*.12});w.rotation.y=i;G.add(w)}   // wrappers on the floor
  sc.add(G);return scr}
function street(sc,len=200,{rain=0}={}){const G=new THREE.Group();G.add(box(8,.2,len,'#24262c',{y:-.1,z:-len/2+20}));G.add(box(1.6,.3,len,'#3a3c44',{x:-4.6,y:.05,z:-len/2+20}));G.add(box(1.6,.3,len,'#3a3c44',{x:4.6,y:.05,z:-len/2+20}));
  const R=rng(3);for(let z=20;z>-len+20;z-=6){for(const s of[-1,1]){const h=6+R()*12;G.add(box(4,h,5.5,'#15171e',{x:s*8,y:h/2,z}));for(let k=0;k<3;k++)if(R()<.5)G.add(box(.6,.8,.05,'#ffcf7a',{e:2.2*R()+.6,x:s*5.98,y:2+k*2.2,z:z+R()*3-1.5,sh:false}))}
   if((z/6|0)%2==0){G.add(box(.12,4,.12,'#555',{x:3.9,y:2,z}));const l=new THREE.PointLight('#ffd9a0',8,9,2);l.position.set(3.4,3.8,z);G.add(l);G.add(box(.6,.12,.3,'#ffe6b0',{e:6,x:3.6,y:3.95,z,sh:false}))}}
  sc.add(G);if(rain){const r=E.sparks({n:1500,box:[14,10,30],at:[0,5,0],col:'#9fb8ff',size:.035,vel:[0,-9,0],turb:.1,seed:9,op:.6});sc.add(r);return r}}
const HERO='#ff8a2a';
SCENES.s_couch=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#06070c');sc.fog=new THREE.Fog('#06070c',8,30);st.env(sc,{sky:'#0b1020',ground:'#101010',hot:'#ffd0a0',hot2:'#5a7dff',k:2});
  const scr=room(sc);const[L]=lights(sc,{k:.6,kb:.4,hemi:.35});L.position.set(2,6,6);const tv=new THREE.PointLight('#8fbaff',14,9,2);tv.position.set(0,1.4,2.2);sc.add(tv);
  const h=Stick('',HERO);h.label.visible=false;fatify(h,1);h.root.position.set(0,0,-1.3);h.root.rotation.y=Math.PI;sc.add(h.root);const bg=burger();h.P.ra.lo.children[1].add(bg);bg.position.set(0,-.05,-.05);
  return t=>{sit(h);eat(h,t);tv.intensity=12+5*Math.sin(t*23)*Math.sin(t*7);cam.position.set(.4-.1*t,1.25,2.0-.25*t);cam.lookAt(0,1.1,-1.3);cam.fov=x.v?60:40;cam.updateProjectionMatrix()}};
SCENES.s_laugh=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#141a2e');sc.fog=new THREE.Fog('#141a2e',14,55);st.env(sc,{sky:'#2a3560',ground:'#151515',hot:'#ffb080',hot2:'#5a7dff',k:2.5});
  street(sc);const[L,Bk]=lights(sc,{key:'#ffd2a8',k:2.0});L.position.set(6,10,8);Bk.position.set(-4,6,-10);
  const h=Stick('',HERO);h.label.visible=false;fatify(h,1);sc.add(h.root);const bg=burger();h.P.ra.lo.children[1].add(bg);
  const G=[0,1,2,3].map(i=>{const f=Stick('','#ffffff');f.label.visible=false;f.acc.color.set('#cccccc');f.acc.emissiveIntensity=.2;f.root.position.set(1.2+(i%2)*.9,0,-2.2-i*.8);f.root.rotation.y=-Math.PI/2+.25*(i-1.5);sc.add(f.root);return f});
  return t=>{const stop=ss(1.4,2.2,t);h.root.position.set(-1.0,0,.6-1.3*Math.min(t,1.8));h.root.rotation.y=lerp(0,-Math.PI/2,stop);
    if(t<1.8)walk(h,t*7);else sad(h,ss(1.8,2.6,t));
    G.forEach((f,i)=>laugh(f,t,i*.8));cam.position.set(-3.4+.15*t,1.7,2.6-.2*t);cam.lookAt(.6,1.2,-2.4);cam.fov=x.v?62:42;cam.updateProjectionMatrix()}};
SCENES.s_decide=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#04050a');sc.fog=new THREE.Fog('#04050a',6,25);st.env(sc,{sky:'#0b1020',ground:'#0a0a0a',hot:'#a0b8ff',hot2:'#5a7dff',k:1.5});
  room(sc);const[L]=lights(sc,{key:'#a8bcff',k:1.2,kb:.6,hemi:.25});L.position.set(-3,6,3);
  const h=Stick('',HERO);h.label.visible=false;fatify(h,1);h.root.position.set(.3,0,0);h.root.rotation.y=Math.PI*.85;sc.add(h.root);const bg=burger();sc.add(bg);
  const bin=new THREE.Mesh(new THREE.CylinderGeometry(.25,.2,.6,20,1,true),new THREE.MeshStandardMaterial({color:'#666',side:2}));bin.position.set(1.0,.3,.6);sc.add(bin);
  return t=>{if(t<1.2){sad(h,1);h.P.ra.up.rotation.x=.9;h.P.ra.lo.rotation.x=.4}else fists(h,ss(1.6,2.2,t));
    const u=ss(.9,1.5,t);bg.position.set(lerp(.55,1.0,u),lerp(1.05,.45,u)-.5*Math.sin(Math.PI*u)*0,lerp(.35,.6,u));bg.rotation.z=u*4;
    cam.position.set(2.5-.15*t,1.55,2.3-.15*t);cam.lookAt(.2,1.1,-.1);cam.fov=x.v?58:40;cam.updateProjectionMatrix()}};
// running montage: opt {fat, rain, fall, speed, tint}
SCENES.s_run=async(x)=>{const{sc,cam,st}=x;const o=x.opt;const night=o.night??1;sc.background=new THREE.Color(night?'#05060c':'#1c2440');sc.fog=new THREE.Fog(sc.background,10,50);st.env(sc,{sky:night?'#0b1020':'#4a5a90',ground:'#101010',hot:'#ffd0a0',hot2:'#5a7dff',k:2});
  const rain=street(sc,220,{rain:o.rain});const[L,Bk]=lights(sc,{k:night?1.4:2.4,key:night?'#cfd8ff':'#ffe2c0'});
  const h=Stick('',HERO);h.label.visible=false;fatify(h,o.fat);sc.add(h.root);
  const sp=o.speed||3;
  return t=>{let z=-sp*t;h.root.position.set(0,0,z);rest(h);
    if(o.fall&&t>1.3){const u=(t-1.3);if(u<.5){fall(h,u/.4);h.root.position.z=-sp*1.3}else if(u<1.4){h.root.rotation.x=0;knees(h);h.root.position.z=-sp*1.3}else{run(h,t*8,.8);h.root.position.z=-sp*1.3-sp*(u-1.4)}z=h.root.position.z}
    else if(o.tired&&t>1.6){knees(h);h.root.position.z=-sp*1.6;z=h.root.position.z}
    else run(h,t*(6+sp),Math.min(1,.55+sp*.12));
    if(rain)rain.position.set(0,5,z);L.position.set(4,10,z-8);L.target.position.set(0,0,z);Bk.position.set(-3,6,z+8);Bk.target.position.set(0,1,z);
    const side=o.side??1;cam.position.set(2.6*side,1.3+.05*Math.sin(t*12),z-1.2+(o.cz||0));cam.lookAt(0,1.1,z-.2);cam.fov=x.v?55:40;cam.updateProjectionMatrix()}};
SCENES.s_race=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#2a3a6a');sc.fog=new THREE.Fog('#2a3a6a',20,80);st.env(sc,{sky:'#5a70b0',ground:'#203018',hot:'#ffd090',hot2:'#80a0ff',k:3});
  const G=new THREE.Group();G.add(box(9,.2,200,'#8a3a2a',{y:-.1,z:-80}));for(let i=-2;i<=2;i++)G.add(box(.06,.01,200,'#eee',{x:i*1.6+.8,y:.01,z:-80,sh:false}));G.add(box(30,.15,200,'#2f5a2a',{x:19.5,y:-.12,z:-80}));G.add(box(30,.15,200,'#2f5a2a',{x:-19.5,y:-.12,z:-80}));sc.add(G);
  const tapeZ=-38;const tape=box(8,.04,.04,'#ff2a2a',{e:2,y:1.2,z:tapeZ,sh:false});sc.add(tape);const tl=box(.1,1.3,.1,'#ddd',{x:-4.1,y:.65,z:tapeZ});const tr=box(.1,1.3,.1,'#ddd',{x:4.1,y:.65,z:tapeZ});sc.add(tl,tr);
  const[L,Bk]=lights(sc,{key:'#ffe0b8',k:2.6});
  const h=Stick('',HERO);h.label.visible=false;fatify(h,0);sc.add(h.root);
  const R=[0,1,2].map(i=>{const f=Stick('','#ffffff');f.label.visible=false;f.acc.color.set('#bbbbbb');f.acc.emissiveIntensity=.2;sc.add(f.root);return f});
  const W=[0,1,2,3].map(i=>{const f=Stick('','#ffffff');f.label.visible=false;f.acc.color.set('#cccccc');f.acc.emissiveIntensity=.2;f.root.position.set(5.6+(i%2)*.8,0,tapeZ+2-i*1.1);f.root.rotation.y=Math.PI/2+.3;sc.add(f.root);return f});
  return t=>{const hz=-(5.6*t+ .9*ss(1.5,4,t)*t);h.root.position.set(.8,0,Math.max(hz,tapeZ-8));
    if(h.root.position.z>tapeZ-.5)run(h,t*13,1);else{victory(h,t);h.root.position.z=Math.max(hz,tapeZ-3.0)}
    R.forEach((f,i)=>{f.root.position.set(-2.4+i*1.6+(i>0?1.6:0),0,-(5.6*t)+.6-i*.3+(t>2?-(t-2)*.0:0)+ss(1.5,4,t)*2.5);run(f,t*12+i,.95)});
    const cut=h.root.position.z<=tapeZ;tape.visible=!cut;
    W.forEach((f,i)=>{if(!cut){laugh(f,t,i);f.root.rotation.y=Math.PI/2+.3}else{sad(f,.8);f.root.rotation.y=Math.PI/2+.5}});
    const z=h.root.position.z;L.position.set(6,12,z-10);L.target.position.set(0,0,z);Bk.position.set(-4,8,z+10);Bk.target.position.set(0,1,z);
    if(x.opt.endcam){R.forEach(f=>f.root.visible=false);cam.position.set(.2,1.55,z-5.2);cam.lookAt(2.9,1.25,z+2.2)}else{cam.position.set(3.6,1.6,z-3.8);cam.lookAt(.6,1.2,z+.6)}cam.fov=x.v?60:40;cam.updateProjectionMatrix()}};
SCENES.s_end=async(x)=>{const f=await SCENES.s_race(x);return t=>f(t+6)};
