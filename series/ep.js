// "ZERO PERCENT" Ep 1 - our own blocky-3D narrated series for Who Gets 100%? (three.js + engine.js post). Shots chosen by opt.shot.
import * as E from '/engine.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
const M=(c,r=.8,e)=>new THREE.MeshStandardMaterial({color:c,roughness:r,...(e?{emissive:c,emissiveIntensity:e}:{})});
function bx(w,h,d,m,x=0,y=0,z=0){const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o}
function numTex(txt,col){const c=document.createElement('canvas');c.width=512;c.height=200;const g=c.getContext('2d');g.font='bold 150px Anton, Impact, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
  g.shadowColor=col;g.shadowBlur=14;g.lineWidth=16;g.strokeStyle='rgba(0,0,0,.9)';g.strokeText(txt,256,104);g.shadowBlur=0;g.fillStyle=col;g.fillText(txt,256,104);return new THREE.CanvasTexture(c)}
export function Blocky({shirt='#4a7bd0',pants='#2a2f45',skin='#f0c8a0',hair='#3a2a1a',pct=50,pcol='#ffffff',s=1,extra}={}){
  const R=new THREE.Group(),H=new THREE.Group();R.add(H);H.position.y=0;const sk=M(skin,.7),sh=M(shirt),pa=M(pants),eye=M('#111',.4);
  const hip=new THREE.Group();hip.position.y=.75;H.add(hip);
  const torso=bx(.56,.72,.32,sh,0,.36,0);hip.add(torso);
  const neck=new THREE.Group();neck.position.y=.74;hip.add(neck);const head=new THREE.Group();neck.add(head);
  head.add(bx(.5,.5,.5,sk,0,.27,0));head.add(bx(.52,.14,.52,M(hair),0,.5,-.01));head.add(bx(.52,.3,.1,M(hair),0,.38,-.22));
  const eL=bx(.07,.09,.02,eye,-.11,.3,.255),eR=bx(.07,.09,.02,eye,.11,.3,.255);head.add(eL,eR);const mouth=bx(.14,.025,.02,eye,0,.16,.255);head.add(mouth);
  const arm=(sd)=>{const g=new THREE.Group();g.position.set(sd*.37,.68,0);hip.add(g);const a=bx(.17,.62,.18,sh,0,-.26,0);g.add(a);g.add(bx(.16,.14,.17,sk,0,-.62,0));return g};
  const leg=(sd)=>{const g=new THREE.Group();g.position.set(sd*.14,0,0);hip.add(g);g.add(bx(.22,.72,.24,pa,0,-.36,0));g.add(bx(.23,.1,.32,M('#222'),0,-.72,.04));return g};
  const P={hip,neck,head,la:arm(1),ra:arm(-1),ll:leg(1),rl:leg(-1),eL,eR,mouth};
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:numTex(pct+'%',pcol),depthTest:false,fog:false,transparent:true}));sp.scale.set(.95,.37,1);sp.position.y=2.05;sp.renderOrder=20;R.add(sp);
  const f={root:R,P,sp,pct,pcol,set(p,c){if(p===this.pct&&c===this.pcol)return;this.pct=p;this.pcol=c||this.pcol;sp.material.map.dispose();sp.material.map=numTex(p+'%',this.pcol)}};
  if(extra)extra(f,M,bx);R.scale.setScalar(s);return f}
export function idle(f,t,ph=0){const P=f.P;P.hip.position.y=.75+.008*Math.sin(t*2+ph);for(const k of['la','ra','ll','rl'])P[k].rotation.set(0,0,0);P.la.rotation.z=.06;P.ra.rotation.z=-.06;P.neck.rotation.set(0,0,0);P.hip.rotation.set(0,0,0);f.root.rotation.x=0}
export function walk(f,t,k=1){idle(f,t);const P=f.P,s=Math.sin(t*7);P.ll.rotation.x=.55*s*k;P.rl.rotation.x=-.55*s*k;P.la.rotation.x=-.5*s*k;P.ra.rotation.x=.5*s*k;P.hip.position.y=.75+.03*Math.abs(Math.cos(t*7))*k}
export function sitP(f){const P=f.P;idle(f,0);P.hip.position.y=.48;P.ll.rotation.x=-1.5;P.rl.rotation.x=-1.5;P.la.rotation.x=-.5;P.ra.rotation.x=-.5}
function blink(f,t,seed=0){const b=((t+seed)%3.1)<.12;f.P.eL.scale.y=f.P.eR.scale.y=b?.15:1}
// ---------------- world ----------------
function town(sc,{night=0}={}){const G=new THREE.Group();const R=rng(11);
  G.add(bx(80,.2,80,M('#7fa05a'),0,-.1,0));G.add(bx(6,.02,80,M('#9a9a9a',.9),0,.005,0));
  const wall=['#e9d8b4','#c98f6a','#b9c9d9','#e6b8a2','#d9d2c0'],roof=['#a94a3a','#6a4a8a','#3a6a9a','#8a5a2a'];
  for(const s of[-1,1])for(let z=-34;z<34;z+=7.5){const w=5+R()*1.5,h=3.5+R()*3;const x=s*(6.5+R());const hs=new THREE.Group();hs.position.set(x,0,z);
    hs.add(bx(w,h,6,M(wall[R()*5|0]),0,h/2,0));const rf=bx(w+.6,.5,6.6,M(roof[R()*4|0]),0,h+.25,0);hs.add(rf);hs.add(bx(w*.75,.5,5.6,M(roof[R()*4|0]),0,h+.75,0));
    for(const dz of[-1.6,1.6]){const win=bx(.06,1,1,new THREE.MeshStandardMaterial({color:night?'#ffd27a':'#9fd0ff',emissive:night?'#ffb040':'#203040',emissiveIntensity:night?2:.3}),-s*w/2,h*.6,dz);hs.add(win)}
    hs.add(bx(.06,1.6,1,M('#5a3a22'),-s*w/2,.8,0));G.add(hs)}
  for(let i=0;i<14;i++){const x=(R()<.5?-1:1)*(3.6+R()*.4),z=-34+i*5+R();const tr=new THREE.Group();tr.position.set(x,0,z);tr.add(bx(.25,1.2,.25,M('#6a4a2a'),0,.6,0));tr.add(bx(1.1,1.1,1.1,M('#4a8a3a'),0,1.6,0));tr.add(bx(.7,.6,.7,M('#5a9a44'),0,2.35,0));G.add(tr)}
  sc.add(G);return G}
function sky(sc,st,{col='#8ec5ff',fog='#cfe6ff',dusk=0,night=0}={}){sc.background=new THREE.Color(night?'#0b1430':dusk?'#f0a070':col);sc.fog=new THREE.Fog(night?'#0b1430':dusk?'#f0b080':fog,18,70);
  st.env(sc,{sky:night?'#1a2a5a':dusk?'#f0a070':'#9ac8ff',ground:'#405030',hot:dusk?'#ffb070':'#fff2d8',hot2:'#9ac8ff',k:night?1.2:3});
  const sun=new THREE.DirectionalLight(night?'#8aa0ff':dusk?'#ffb070':'#fff1d8',night?.7:dusk?2.2:2.6);sun.position.set(8,14,10);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:60});sc.add(sun);sc.add(sun.target);
  sc.add(new THREE.HemisphereLight(night?'#304080':'#cfe6ff',night?'#101018':'#506040',night?.5:1.1));return sun}
function indoor(sc,st,{wall='#d8c8b0',floor='#8a6a4a',night=0,w=8,d=8}={}){sc.background=new THREE.Color('#000');st.env(sc,{sky:'#fff2d8',ground:'#503020',hot:'#fff0d0',hot2:'#9ac8ff',k:night?1:2.2});
  sc.add(bx(w,.2,d,M(floor),0,-.1,0));sc.add(bx(w,4,.2,M(wall),0,2,-d/2));sc.add(bx(.2,4,d,M(wall),-w/2,2,0));sc.add(bx(.2,4,d,M(wall),w/2,2,0));
  const L=new THREE.PointLight(night?'#9ab0ff':'#fff0d8',night?8:22,14,1.6);L.position.set(0,3.5,0);L.castShadow=true;sc.add(L);sc.add(new THREE.HemisphereLight('#fff6e8','#403020',night?.2:.7));return L}
const HERO=()=>Blocky({shirt:'#7a7f8a',pants:'#2f3340',hair:'#2a1c12',pct:0,pcol:'#ff3b3b'});
const MAYOR=()=>Blocky({shirt:'#f2c230',pants:'#f5f5f5',hair:'#e8c06a',pct:98,pcol:'#ffd23a',extra:(f,M,bx)=>{f.P.hip.children[0].add(bx(.2,.5,.02,M('#c01020'),0,.05,.17))}});
const FOLK=(i)=>{const sh=['#d05a5a','#5ab07a','#5a7ad0','#d0a05a','#a05ad0','#5ad0c8'],pc=[72,45,33,88,57,19];return Blocky({shirt:sh[i%6],pants:['#2a2f45','#5a4a3a','#3a3a3a'][i%3],hair:['#2a1c12','#6a4a2a','#111','#c0a060'][i%4],pct:pc[i%6],pcol:'#ffffff'})};
// ---------------- shots ----------------
export const SCENES={};
SCENES.ep=async(x)=>{const{sc,cam,st}=x;st.co.uniforms.ex.value=.82;st.co.uniforms.bm.value=.14;const shot=x.opt.shot;const C=(px,py,pz,lx,ly,lz,fov)=>{cam.position.set(px,py,pz);cam.lookAt(lx,ly,lz);cam.fov=fov||(x.v?52:36);cam.updateProjectionMatrix()};
 if(['wide','close_nums','mayor','baker','hero0','square','stare','drop'].includes(shot)){
  sky(sc,st);town(sc);
  const folks=[0,1,2,3,4,5].map(i=>{const f=FOLK(i);f.root.position.set((i%2?1.4:-1.4)+((i*37)%5-2)*.2,0,-6+i*3.2);f.root.rotation.y=i%2?Math.PI:0;sc.add(f.root);return f});
  const hero=HERO(),mayor=MAYOR(),baker=Blocky({shirt:'#f5f5f5',pants:'#3a3a3a',hair:'#8a5a2a',pct:61,extra:(f,M,bx)=>{f.P.hip.children[0].add(bx(.58,.5,.02,M('#e0e0e0'),0,-.05,.17));f.P.head.add(bx(.44,.3,.44,M('#ffffff'),0,.68,0))}});
  sc.add(hero.root,mayor.root,baker.root);hero.root.visible=mayor.root.visible=baker.root.visible=false;
  if(shot=='baker'){const shop=bx(4,3.5,.3,M('#c98f6a'),0,1.75,-2.2);sc.add(shop);const sign=bx(2.4,.6,.1,M('#f5e2b0',.6,.2),0,3.0,-2.0);sc.add(sign);sc.add(bx(3,.9,.8,M('#8a5a3a'),0,.45,-1.3));for(let i=0;i<5;i++)sc.add(bx(.35,.18,.2,M('#d9a050'),-1+i*.5,.99,-1.3))}
  return t=>{folks.forEach((f,i)=>{f.root.position.z=(-6+i*3.2)+(i%2?-1:1)*t*1.1;walk(f,t+i,1);blink(f,t,i)});
   if(shot=='wide'){C(0,6.5-t*.5,16-t*1.2,0,1.5,-2,x.v?58:38)}
   else if(shot=='close_nums'){C(3.2,2.3,5-t*.3,0,1.9,-1,x.v?50:34)}
   else if(shot=='mayor'){mayor.root.visible=true;mayor.root.position.set(0,0,0);mayor.root.rotation.y=.2;idle(mayor,t);mayor.P.neck.rotation.x=-.12;blink(mayor,t);folks.forEach(f=>f.root.visible=false);C(.8,.9,3.2-t*.25,0,1.6,0,x.v?50:34)}
   else if(shot=='baker'){baker.root.visible=true;baker.root.position.set(0,0,-.5);idle(baker,t);baker.P.ra.rotation.x=-.6-.2*Math.sin(t*3);blink(baker,t,1);folks.forEach(f=>f.root.visible=false);C(-.6,1.6,3.6-t*.2,0,1.5,-.5)}
   else if(shot=='hero0'){hero.root.visible=true;hero.root.position.set(0,0,0);idle(hero,t);hero.P.neck.rotation.x=.18;blink(hero,t,2);C(0,1.75,2.8-t*.35,0,1.7,0,x.v?48:32);folks.forEach((f,i)=>{f.root.position.x=(i%2?2:-2)})}
   else if(shot=='square'){hero.root.visible=true;hero.set(1,'#ffffff');hero.root.position.set(0,0,2);hero.root.rotation.y=Math.PI;walk(hero,t,.8);hero.root.position.z=2-t*.8;C(2.5,2.2,6,0,1.4,0)}
   else if(shot=='stare'){mayor.root.visible=true;hero.root.visible=true;hero.set(1,'#ffffff');mayor.root.position.set(1.2,0,-2.5);hero.root.position.set(-1.2,0,1.5);hero.root.rotation.y=Math.PI*.85;walk(hero,t,.6);
     idle(mayor,t);mayor.root.rotation.y=lerp(0,-.6,ss(.2,1.2,t));mayor.P.neck.rotation.y=lerp(0,-.5,ss(.3,1,t));mayor.P.mouth.scale.x=.6;folks.forEach(f=>f.root.visible=false);C(-2.4,1.9,4.6,.6,1.5,-2.2)}
   else if(shot=='drop'){mayor.root.visible=true;mayor.root.position.set(0,0,0);mayor.root.rotation.y=-.3;idle(mayor,t);mayor.P.neck.rotation.y=-.3;folks.forEach(f=>f.root.visible=false);
     const p=t<1.9?98:97;mayor.set(p,t<1.9?'#ffd23a':'#ff8a3a');mayor.sp.position.x=t>1.8&&t<2.2?(Math.random()-.5)*.08:0;C(.3,1.85,3.3-Math.min(t,2.2)*.35,0,1.75,0,x.v?46:30)}}}
 if(shot=='bench'){indoor(sc,st,{wall:'#c8d8c0',floor:'#9a7a5a',w:10,d:8});sc.add(bx(8,.6,.05,M('#2a4a3a'),0,2.3,-3.88));
  const b1=bx(3.0,.12,.6,M('#8a5a3a'),-1.2,.45,0),b2=bx(1.4,.12,.6,M('#8a5a3a'),1.6,.45,0);sc.add(b1,b2);[-3.4,-2.6,-1.8,-1.0].forEach(()=>0);
  const kids=[0,1,2,3].map(i=>{const f=FOLK(i);f.root.position.set(-2.3+i*.72,0,0);sc.add(f.root);return f});const hero=HERO();hero.root.position.set(1.6,0,0);sc.add(hero.root);
  return t=>{kids.forEach((f,i)=>{sitP(f);f.P.neck.rotation.y=i<2?.5:-.5;blink(f,t,i)});sitP(hero);hero.P.neck.rotation.x=.25;blink(hero,t,3);C(0,1.7,8.2-t*.3,-.2,1.0,0)}}
 if(shot=='teacher'){indoor(sc,st,{wall:'#c8d8c0',floor:'#9a7a5a',w:10,d:8});sc.add(bx(5,1.8,.05,M('#2a4a3a'),0,2.1,-3.88));
  const tch=Blocky({shirt:'#6a4a8a',pants:'#333',hair:'#888',pct:64});tch.root.position.set(-1.2,0,-2.6);sc.add(tch.root);const hero=HERO();hero.root.position.set(1.2,0,.6);hero.root.rotation.y=-.5;sc.add(hero.root);
  const kid=FOLK(2);kid.root.position.set(-.8,0,.6);kid.root.rotation.y=.2;sc.add(kid.root);
  return t=>{idle(tch,t);tch.root.rotation.y=.5;tch.P.la.rotation.x=-1.4;blink(tch,t);sitP(kid);sitP(hero);hero.P.ra.rotation.x=-2.9+.1*Math.sin(t*4);blink(hero,t,2);kid.P.ra.rotation.x=-2.8;C(.6,1.6,5.2-t*.2,-.2,1.2,-1)}}
 if(shot=='mom'){indoor(sc,st,{wall:'#e8d0b0',floor:'#a07a50',night:0});sc.add(bx(2.4,.1,1.2,M('#7a5030'),0,.9,0));sc.add(bx(.1,.9,.1,M('#7a5030'),-1.1,.45,-.5),bx(.1,.9,.1,M('#7a5030'),1.1,.45,.5),bx(.1,.9,.1,M('#7a5030'),1.1,.45,-.5),bx(.1,.9,.1,M('#7a5030'),-1.1,.45,.5));
  const mom=Blocky({shirt:'#c0507a',pants:'#3a3a4a',hair:'#5a3a22',pct:40});mom.root.position.set(-.6,0,-1.1);mom.root.rotation.y=.4;sc.add(mom.root);const hero=HERO();hero.root.position.set(.6,0,1.0);hero.root.rotation.y=Math.PI+.3;sc.add(hero.root);
  return t=>{idle(mom,t);mom.P.neck.rotation.y=.3*Math.sin(t*5)*ss(.2,.6,t);blink(mom,t);sitP(hero);hero.P.neck.rotation.x=.3;C(2.6,2.0,3.4-t*.2,0,1.1,-.2)}}
 if(shot=='window'){const L=indoor(sc,st,{wall:'#3a4060',floor:'#4a3a30',night:1});L.intensity=3;const moon=new THREE.DirectionalLight('#9ab8ff',1.6);moon.position.set(0,4,-6);moon.castShadow=true;sc.add(moon);
  sc.add(bx(1.6,1.4,.05,new THREE.MeshStandardMaterial({color:'#1a2a5a',emissive:'#3a5aa0',emissiveIntensity:1}),0,2.2,-3.88));const hero=HERO();hero.root.position.set(0,0,-2.6);hero.root.rotation.y=Math.PI;sc.add(hero.root);
  return t=>{idle(hero,t);blink(hero,t,1);hero.sp.material.opacity=.7+.3*Math.sin(t*9);C(1.2,1.6,1.8-t*.2,0,1.6,-3)}}
 if(shot=='hill'){sky(sc,st,{dusk:1});const G=new THREE.Group();for(let i=0;i<30;i++)G.add(bx(3,.4,1.2,M('#6a8a4a'),0,i*.22,-i*1.15));G.rotation.x=0;sc.add(G);sc.add(bx(60,.2,60,M('#5a7a3a'),0,-.2,0));
  const old=Blocky({shirt:'#8a7a6a',pants:'#4a4a4a',hair:'#dddddd',pct:12});sc.add(old.root);const hero=HERO();sc.add(hero.root);const bag1=bx(.35,.45,.25,M('#c8a070')),bag2=bx(.35,.45,.25,M('#c8a070'));hero.P.la.add(bag1);hero.P.ra.add(bag2);bag1.position.y=bag2.position.y=-.85;
  const cane=bx(.05,.9,.05,M('#5a3a22'));old.P.ra.add(cane);cane.position.set(0,-.9,.1);
  return t=>{const z=-t*.9;old.root.position.set(-.5,z*.19+.1,z);hero.root.position.set(.6,z*.19+.15,z+.6);old.root.rotation.y=hero.root.rotation.y=Math.PI;walk(old,t*.6,.5);walk(hero,t*.9,.6);old.P.neck.rotation.x=.25;hero.P.la.rotation.x=hero.P.ra.rotation.x=0;blink(hero,t);
   C(2.6,1.9+z*.19,z+3.6,0,1.2+z*.19,z-.5)}}
 if(shot=='wake'||shot=='one'){const L=indoor(sc,st,{wall:'#d8c8e0',floor:'#8a6a4a'});const sunb=new THREE.DirectionalLight('#ffe0a0',2.2);sunb.position.set(4,4,-2);sunb.castShadow=true;sc.add(sunb);
  sc.add(bx(1.2,.5,2.2,M('#e0e0f0'),0,.25,-1.5));sc.add(bx(1.2,.15,.6,M('#ffffff'),0,.56,-2.3));const hero=HERO();sc.add(hero.root);
  const spk=E.sparks({n:160,box:[1.2,.5,.2],at:[0,2.05,-1.5],col:'#fff2a0',size:.03,vel:[0,.4,0],turb:.4,seed:3,op:.9});spk.visible=false;sc.add(spk);
  return t=>{if(shot=='wake'){hero.root.position.set(0,.55,-1.5);hero.root.rotation.set(0,0,0);idle(hero,t);const u=ss(.1,.9,t);hero.root.rotation.x=lerp(-1.45,0,u);hero.root.position.set(0,lerp(.55,.5,u),lerp(-2.0,-1.3,u));hero.P.ll.rotation.x=hero.P.rl.rotation.x=lerp(0,-1.5,u);hero.P.hip.position.y=lerp(.75,.48,u);C(1.6,1.5,1.6,0,.9,-1.5)}
   else{hero.root.position.set(0,.5,-1.3);hero.root.rotation.set(0,0,0);sitP(hero);hero.P.neck.rotation.x=-.35;hero.P.eL.scale.y=hero.P.eR.scale.y=1.6;
    const p=t<.9?0:1;hero.set(p,p?'#ffffff':'#ff3b3b');spk.visible=t>.85&&t<2.2;hero.sp.scale.setScalar(1);hero.sp.scale.set(.95*(1+.25*Math.max(0,1-Math.abs(t-.9)*4)),.37*(1+.25*Math.max(0,1-Math.abs(t-.9)*4)),1);C(.3,1.9,1.5-t*.15,0,1.95,-1.3,x.v?46:30)}}}
 throw new Error('unknown shot '+shot)};
