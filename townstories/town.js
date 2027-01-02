// TOWN STORIES engine: original blocky-3D characters with expressive drawn faces, living "shadow" characters, sets and shots.
// Used by the "In this town..." narrated series (Who Gets 100%?). three.js + engine.js post. Shots: SCENES.town with opt {shot, cam}.
import * as E from '/engine.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
const M=(c,r=.8,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,...o});
function bx(w,h,d,m,x=0,y=0,z=0){const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o}
// ---------- faces (drawn, expressive) ----------
const FC={};
function face(ex,{shadow=false,blink=false}={}){const key=ex+shadow+blink;if(FC[key])return FC[key];const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');
  const ink=shadow?'#ffffff':'#1a1410';g.lineCap='round';g.lineJoin='round';
  const eye=(x,y,rx,ry,pup=true)=>{if(blink){g.strokeStyle=ink;g.lineWidth=9;g.beginPath();g.moveTo(x-rx,y);g.quadraticCurveTo(x,y+ry*.5,x+rx,y);g.stroke();return}
    if(shadow){g.fillStyle='#ffffff';g.shadowColor='#bfe0ff';g.shadowBlur=18;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.shadowBlur=0;return}
    g.fillStyle='#fff';g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.strokeStyle=ink;g.lineWidth=6;g.stroke();
    if(pup){g.fillStyle=ink;g.beginPath();g.ellipse(x+2,y+3,rx*.52,ry*.58,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x-rx*.18+2,y-ry*.22,rx*.18,0,7);g.fill()}};
  const brow=(x,y,a,len=34)=>{g.strokeStyle=ink;g.lineWidth=10;g.beginPath();g.moveTo(x-len/2*Math.cos(a),y-len/2*Math.sin(a));g.lineTo(x+len/2*Math.cos(a),y+len/2*Math.sin(a));g.stroke()};
  const L=84,R=172,Y=112;
  if(ex=='happy'){eye(L,Y,22,26);eye(R,Y,22,26);brow(L,72,-.15);brow(R,72,.15);g.lineWidth=9;g.strokeStyle=ink;g.fillStyle='#5a1a1a';g.beginPath();g.moveTo(88,172);g.quadraticCurveTo(128,222,168,172);g.closePath();if(!shadow)g.fill();g.stroke()}
  else if(ex=='shock'){eye(L,Y,26,32);eye(R,Y,26,32);brow(L,62,-.35);brow(R,62,.35);g.fillStyle=shadow?'#fff':'#3a0a0a';g.beginPath();g.ellipse(128,190,18,24,0,0,7);g.fill();if(!shadow){g.lineWidth=6;g.strokeStyle=ink;g.stroke()}}
  else if(ex=='sad'){eye(L,Y+6,20,22);eye(R,Y+6,20,22);brow(L,78,.4);brow(R,78,-.4);g.lineWidth=9;g.strokeStyle=ink;g.beginPath();g.moveTo(96,196);g.quadraticCurveTo(128,170,160,196);g.stroke()}
  else if(ex=='smug'){eye(L,Y+4,20,16);eye(R,Y,22,24);brow(L,88,.05);brow(R,66,.35);g.lineWidth=9;g.strokeStyle=ink;g.beginPath();g.moveTo(98,180);g.quadraticCurveTo(140,196,166,170);g.stroke()}
  else if(ex=='worried'){eye(L,Y,22,26);eye(R,Y,22,26);brow(L,70,.35);brow(R,70,-.35);g.lineWidth=8;g.strokeStyle=ink;g.beginPath();g.moveTo(96,186);for(let i=1;i<=6;i++)g.lineTo(96+i*11,186+(i%2?-8:6));g.stroke()}
  else if(ex=='sleep'){g.strokeStyle=ink;g.lineWidth=9;[L,R].forEach(x=>{g.beginPath();g.moveTo(x-20,Y+4);g.quadraticCurveTo(x,Y+18,x+20,Y+4);g.stroke()});g.beginPath();g.arc(128,186,10,0,7);g.stroke();g.fillStyle=ink;g.font='bold 40px Arial';g.fillText('z',196,70);g.font='bold 28px Arial';g.fillText('z',222,44)}
  else if(ex=='speak'){eye(L,Y,22,26);eye(R,Y,22,26);g.fillStyle=shadow?'#fff':'#3a0a0a';g.beginPath();g.ellipse(128,186,22,12,0,0,7);g.fill()}
  else if(ex=='angry'){eye(L,Y+4,22,22);eye(R,Y+4,22,22);brow(L,74,.45);brow(R,74,-.45);g.lineWidth=9;g.strokeStyle=ink;g.beginPath();g.moveTo(100,192);g.lineTo(156,192);g.stroke()}
  else{eye(L,Y,21,24);eye(R,Y,21,24);if(!shadow){brow(L,74,0);brow(R,74,0);g.lineWidth=8;g.strokeStyle=ink;g.beginPath();g.moveTo(104,184);g.quadraticCurveTo(128,194,152,184);g.stroke()}}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;FC[key]=t;return t}
// ---------- characters ----------
export function Blocky({shirt='#4a7bd0',pants='#2a2f45',skin='#f2c9a0',hair='#3a2a1a',hat=null,shadow=false,s=1,ex='neutral',apron=false,tie=null,girl=false}={}){
  const R=new THREE.Group();const mats=[];const mm=(c,r)=>{const m=shadow?new THREE.MeshStandardMaterial({color:'#06060b',roughness:1}):M(c,r);mats.push(m);return m};
  const sk=mm(skin,.7),sh=mm(shirt),pa=mm(pants),hm=mm(hair,.9),shoe=mm('#262222');
  const hip=new THREE.Group();hip.position.y=.78;R.add(hip);
  const torso=bx(.62,.74,.34,sh,0,.37,0);hip.add(torso);if(apron&&!shadow)torso.add(bx(.5,.62,.02,mm('#f2f2f2'),0,-.04,.18));if(tie&&!shadow)torso.add(bx(.12,.48,.02,mm(tie),0,.02,.18));
  const neck=new THREE.Group();neck.position.y=.76;hip.add(neck);const head=new THREE.Group();head.position.y=.02;neck.add(head);
  const hb=bx(.56,.56,.56,sk,0,.3,0);head.add(hb);
  if(!shadow){head.add(bx(.6,.16,.6,hm,0,.6,-.01));head.add(bx(.6,.34,.12,hm,0,.44,-.25));if(girl){head.add(bx(.14,.5,.5,hm,-.33,.3,-.05),bx(.14,.5,.5,hm,.33,.3,-.05))}}
  if(hat&&!shadow)hat(head,mm);
  const fm=new THREE.MeshBasicMaterial({map:face(ex,{shadow}),transparent:true,depthWrite:false});mats.push(fm);const fp=new THREE.Mesh(new THREE.PlaneGeometry(.52,.52),fm);fp.position.set(0,.3,.283);head.add(fp);
  const arm=(sd)=>{const g=new THREE.Group();g.position.set(sd*.41,.7,0);hip.add(g);g.add(bx(.19,.62,.2,sh,0,-.27,0));g.add(bx(.18,.15,.19,sk,0,-.63,0));return g};
  const leg=(sd)=>{const g=new THREE.Group();g.position.set(sd*.155,0,0);hip.add(g);g.add(bx(.25,.7,.27,pa,0,-.35,0));g.add(bx(.26,.1,.36,shoe,0,-.73,.04));return g};
  const P={hip,neck,head,la:arm(1),ra:arm(-1),ll:leg(1),rl:leg(-1)};
  const f={root:R,P,mats,ex,shadow,fm,
    face(e,blink=false){fm.map=face(e,{shadow,blink});},
    fade(a){mats.forEach(m=>{if(m===fm){m.opacity=a;return}m.transparent=a<.999;m.opacity=a;m.depthWrite=a>.6});R.traverse(o=>{if(o.isMesh)o.castShadow=a>.6})},
    noShadow(){R.traverse(o=>{if(o.isMesh)o.castShadow=false})}};
  R.scale.setScalar(s);if(shadow)R.traverse(o=>{if(o.isMesh)o.castShadow=false});return f}
// poses
export function idle(f,t,ph=0){const P=f.P;P.hip.position.y=.78+.01*Math.sin(t*2.2+ph);P.hip.rotation.set(0,0,0);P.neck.rotation.set(.03*Math.sin(t*1.3+ph),0,0);for(const k of['la','ra','ll','rl'])P[k].rotation.set(0,0,0);P.la.rotation.z=.07;P.ra.rotation.z=-.07;f.root.rotation.x=0;f.root.rotation.z=0}
export function walk(f,t,k=1,sp=7){idle(f,t);const P=f.P,s=Math.sin(t*sp);P.ll.rotation.x=.6*s*k;P.rl.rotation.x=-.6*s*k;P.la.rotation.x=-.55*s*k;P.ra.rotation.x=.55*s*k;P.hip.position.y=.78+.035*Math.abs(Math.cos(t*sp))*k;P.hip.rotation.y=.06*s*k}
export function runP(f,t,k=1){walk(f,t,1.5*k,11);f.P.hip.rotation.x=.12;f.P.la.rotation.x*=1.2;f.P.ra.rotation.x*=1.2}
export function sitP(f,t=0){idle(f,t);const P=f.P;P.hip.position.y=.5;P.ll.rotation.x=-1.5;P.rl.rotation.x=-1.5;P.la.rotation.x=-.45;P.ra.rotation.x=-.45}
export function wave(f,t,side='ra'){f.P[side].rotation.z=side=='ra'?-2.6:2.6;f.P[side].rotation.x=.2*Math.sin(t*10)}
export function scrub(f,t){f.P.la.rotation.x=-1.2+.25*Math.sin(t*12);f.P.ra.rotation.x=-1.2-.25*Math.sin(t*12);f.P.la.rotation.z=-.3;f.P.ra.rotation.z=.3}
export function talk(f,t){f.P.la.rotation.x=-.9-.35*Math.sin(t*4);f.P.la.rotation.z=.5+.2*Math.sin(t*3);f.P.ra.rotation.x=-.7-.3*Math.sin(t*5+1);f.P.ra.rotation.z=-.4;f.P.neck.rotation.y=.2*Math.sin(t*1.5)}
export function lift(f,t){f.P.la.rotation.x=-2.9;f.P.ra.rotation.x=-2.9;f.P.la.rotation.z=-.15;f.P.ra.rotation.z=.15}
function blinker(f,t,e,seed=0){f.face(e,((t+seed*1.37)%3.3)<.11&&e!='sleep')}
// ---------- world ----------
function sky(sc,st,{dusk=0,night=0}={}){const bgc=night?'#0a1230':dusk?'#f29a6a':'#8ec9ff';sc.background=new THREE.Color(bgc);sc.fog=new THREE.Fog(night?'#0a1230':dusk?'#f4b088':'#d4ecff',22,85);
  st.env(sc,{sky:night?'#1a2a5a':dusk?'#f0a070':'#a8d4ff',ground:'#405030',hot:dusk?'#ffb070':'#fff2d8',hot2:'#9ac8ff',k:night?1:2.6});
  const sun=new THREE.DirectionalLight(night?'#8aa0ff':dusk?'#ffae70':'#fff3dc',night?.6:dusk?2.3:2.5);sun.position.set(9,15,11);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0004;Object.assign(sun.shadow.camera,{left:-16,right:16,top:16,bottom:-16,near:1,far:70});sc.add(sun);sc.add(sun.target);
  sc.add(new THREE.HemisphereLight(night?'#304080':'#d8ecff',night?'#101018':'#5a6a40',night?.45:1.05));return sun}
function town(sc,{night=0,seed=11}={}){const G=new THREE.Group();const R=rng(seed);
  G.add(bx(90,.2,90,M('#7fb05a'),0,-.1,0));G.add(bx(6,.02,90,M('#a2a2a6',.9),0,.005,0));G.add(bx(1.2,.12,90,M('#d8d4c8'),-3.6,.06,0));G.add(bx(1.2,.12,90,M('#d8d4c8'),3.6,.06,0));
  for(let z=-44;z<44;z+=3)G.add(bx(.18,.01,1.4,M('#f4f0e0',.6),0,.015,z));
  const wall=['#f0dcb4','#d9906a','#b9cde0','#eab8a2','#e2dac8','#c8e0b8'],roof=['#b24a3a','#6a4a9a','#3a6aa8','#8a5a2a','#2a7a6a'];
  for(const s of[-1,1])for(let z=-40;z<40;z+=8){const w=5.2+R()*1.6,h=3.6+R()*3.2;const hs=new THREE.Group();hs.position.set(s*(7.6+R()*.8),0,z);
    hs.add(bx(w,h,6.4,M(wall[R()*6|0]),0,h/2,0));const rc=roof[R()*5|0];hs.add(bx(w+.7,.45,7,M(rc),0,h+.22,0));hs.add(bx(w*.72,.45,6,M(rc),0,h+.66,0));hs.add(bx(w*.4,.4,5,M(rc),0,h+1.05,0));
    const glass=new THREE.MeshStandardMaterial({color:night?'#ffd27a':'#a8d8ff',emissive:night?'#ffb040':'#203848',emissiveIntensity:night?2.2:.35,roughness:.2});
    for(const dz of[-1.9,1.9])for(const y of[h*.35,h*.72])if(y<h-.6){hs.add(bx(.08,.95,1.0,glass,-s*w/2,y,dz));hs.add(bx(.1,.12,1.2,M('#ffffff'),-s*w/2,y-.52,dz))}
    hs.add(bx(.08,1.7,1.1,M('#6a4228'),-s*w/2,.85,0));hs.add(bx(.5,.12,1.6,M('#9a9a9a'),-s*(w/2+.25),.06,0));
    if(R()<.6)for(let k=0;k<4;k++)hs.add(bx(.35,.35,.35,M(['#e04a6a','#f0c030','#8a5ae0'][k%3]),-s*(w/2+.5),.2,-2.6+k*.35));
    G.add(hs)}
  for(let i=0;i<16;i++){const x=(i%2?1:-1)*(4.6+R()*.4),z=-42+i*5.3+R();const tr=new THREE.Group();tr.position.set(x,0,z);tr.add(bx(.28,1.3,.28,M('#7a5030'),0,.65,0));tr.add(bx(1.3,1.1,1.3,M('#4a9a3a'),0,1.75,0));tr.add(bx(.85,.6,.85,M('#5aaa44'),0,2.55,0));G.add(tr)}
  for(let i=0;i<8;i++){const l=new THREE.Group();l.position.set(i%2?3.9:-3.9,0,-38+i*10);l.add(bx(.12,3.2,.12,M('#444',.5),0,1.6,0));l.add(bx(.5,.18,.3,new THREE.MeshStandardMaterial({color:'#fff2c0',emissive:'#ffd890',emissiveIntensity:night?4:.2}),0,3.2,0));G.add(l);
    if(night){const pl=new THREE.PointLight('#ffd9a0',9,10,2);pl.position.set(i%2?3.6:-3.6,3,-38+i*10);G.add(pl)}}
  // clock tower on the hill at the end of the street
  const tw=new THREE.Group();tw.position.set(0,0,-62);tw.add(bx(4,14,4,M('#8a8070')));tw.children[0].position.y=7;tw.add(bx(4.6,1.6,4.6,M('#5a4a3a'),0,14.8,0));const cf=bx(2.2,2.2,.1,new THREE.MeshStandardMaterial({color:'#f4ecd0',emissive:'#ffe8a0',emissiveIntensity:night?1.5:.2}),0,11,2.05);tw.add(cf);G.add(tw);
  sc.add(G);return G}
function room(sc,st,{wall='#e6d4b8',floor='#9a7a54',night=0,w=9,d=8,lamp=1}={}){sc.background=new THREE.Color('#1a1410');st.env(sc,{sky:'#fff2d8',ground:'#503020',hot:'#fff0d0',hot2:'#9ac8ff',k:night?.8:2.2});
  const G=new THREE.Group();G.add(bx(w,.2,d,M(floor),0,-.1,0));for(let i=0;i<w/0.6;i++)G.add(bx(.02,.01,d,M('#7a5a3a'),-w/2+i*.6,.002,0));
  G.add(bx(w,4,.2,M(wall),0,2,-d/2));G.add(bx(.2,4,d,M(wall),-w/2,2,0));G.add(bx(.2,4,d,M(wall),w/2,2,0));G.add(bx(w,.25,.22,M('#ffffff'),0,.12,-d/2+.12));sc.add(G);
  const L=new THREE.PointLight(night?'#8aa0ff':'#fff0d8',night?5:26,16,1.5);L.position.set(0,3.6,0);L.castShadow=true;L.shadow.mapSize.set(1024,1024);sc.add(L);sc.add(new THREE.HemisphereLight('#fff6e8','#403020',night?.15:.65));return G}
function dog(){const G=new THREE.Group();const m=M('#c8904a'),d=M('#6a4a2a');G.add(bx(.7,.35,.3,m,0,.45,0));G.add(bx(.32,.32,.32,m,.45,.65,0));G.add(bx(.1,.15,.32,d,.45,.86,0));G.add(bx(.12,.08,.12,M('#111'),.64,.62,0));
  const legs=[];for(const[x,z]of[[-.25,-.1],[-.25,.1],[.25,-.1],[.25,.1]]){const l=bx(.1,.3,.1,m,x,.15,z);legs.push(l);G.add(l)}const tail=bx(.25,.07,.07,m,-.45,.6,0);G.add(tail);G.userData={legs,tail};return G}
function plates(n,m){const G=new THREE.Group();for(let i=0;i<n;i++){const p=new THREE.Mesh(new THREE.CylinderGeometry(.16,.13,.03,18),m||M('#f4f4f4',.3));p.position.y=i*.04;p.rotation.z=(i%3-1)*.05;p.castShadow=true;G.add(p)}return G}
function bread(){const G=new THREE.Group();const m=M('#d69a4a',.7);const b=new THREE.Mesh(new THREE.CapsuleGeometry(.09,.2,6,10),m);b.rotation.z=Math.PI/2;b.castShadow=true;G.add(b);return G}
function textPlane(txt,w,h,{bg='#f4ecd0',fg='#2a1a0a',font=90}={}){const c=document.createElement('canvas');c.width=512;c.height=Math.round(512*h/w);const g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,c.width,c.height);g.fillStyle=fg;g.font=`bold ${font}px Anton, Impact, Arial Black`;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,c.width/2,c.height/2);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:t,roughness:.8}))}
// cast
const HERO=(o={})=>Blocky({shirt:'#e85a3a',pants:'#2f3a5a',hair:'#3a2414',ex:'neutral',...o,hat:(h,mm)=>{h.add(bx(.62,.14,.62,mm('#2a6ad0'),0,.66,0));h.add(bx(.62,.06,.32,mm('#2a6ad0'),0,.6,.4))}});
const BAKER=(o={})=>Blocky({shirt:'#f4f4f4',pants:'#4a4a4a',hair:'#8a5a2a',apron:true,skin:'#e8b890',...o,hat:(h,mm)=>{h.add(bx(.5,.36,.5,mm('#ffffff'),0,.78,0));h.add(bx(.6,.18,.6,mm('#ffffff'),0,.98,0))}});
const MAYOR=(o={})=>Blocky({shirt:'#2a2a3a',pants:'#2a2a3a',hair:'#cfcfcf',tie:'#c01830',skin:'#f0c090',...o,hat:(h,mm)=>{h.add(bx(.44,.5,.44,mm('#1a1a22'),0,.86,0));h.add(bx(.7,.05,.7,mm('#1a1a22'),0,.62,0))}});
const KID=(i,o={})=>Blocky({shirt:['#3ac07a','#f0b030','#8a5ae0','#30a8e0'][i%4],pants:['#2a2f45','#5a4a3a'][i%2],hair:['#2a1c12','#d8a040','#111','#8a4a2a'][i%4],girl:i%2==1,s:.78,...o});
const FOLK=(i,o={})=>Blocky({shirt:['#d05a5a','#5ab07a','#5a7ad0','#d0a05a','#a05ad0','#5ad0c8'][i%6],pants:['#2a2f45','#5a4a3a','#3a3a3a'][i%3],hair:['#2a1c12','#6a4a2a','#111','#c0a060','#aaaaaa'][i%5],girl:i%3==0,...o});
const SHADOW=(o={})=>Blocky({shadow:true,...o});
function C(cam,x,px,py,pz,lx,ly,lz,fov){cam.position.set(px,py,pz);cam.lookAt(lx,ly,lz);cam.fov=fov||(x.v?54:38);cam.updateProjectionMatrix()}
export const SCENES={};
SCENES.town=async(x)=>{const{sc,cam,st}=x;const S=x.opt.shot,K=x.opt.cam||0,D=x.opt.dur||4;st.co.uniforms.ex.value=.86;st.co.uniforms.bm.value=.16;st.co.uniforms.vg.value=.55;
 const c=(...a)=>C(cam,x,...a);
 // ===== DAY TOWN SHOTS =====
 if(['t_morning','t_race','t_mayor','t_frozen','t_leave','t_fade','t_mayorfade'].includes(S)){
  const sun=sky(sc,st);town(sc);
  const people=[],shadows=[];const add=(f)=>{sc.add(f.root);return f};
  if(S=='t_morning'){
   const pairs=[[-1.6,2],[1.5,-1],[-1.2,-5],[1.8,-8],[-1.5,-12]];
   pairs.forEach(([px,pz],i)=>{const p=add(FOLK(i,{ex:i%2?'happy':'smug'}));p.root.position.set(px,0,pz);p.root.rotation.y=px<0?.7:-.7;const s=add(SHADOW());s.root.position.set(px+(px<0?.9:-.9),0,pz+.4);people.push(p);shadows.push(s)});
   const broom=new THREE.Group();broom.add(bx(.06,1.3,.06,M('#8a5a30'),0,.0,0));broom.add(bx(.4,.25,.1,M('#d8b040'),0,-.7,0));shadows[0].P.ra.add(broom);broom.position.set(0,-.6,.15);broom.rotation.x=.6;
   const cup=bx(.13,.16,.13,M('#ffffff',.4));people[0].P.ra.add(cup);cup.position.set(0,-.7,.1);
   return t=>{people.forEach((p,i)=>{idle(p,t,i);blinker(p,t,p.ex=='happy'?'happy':'smug',i);if(i==0){p.P.ra.rotation.x=-1.3-.2*Math.max(0,Math.sin(t*1.5));}});
    shadows.forEach((s,i)=>{if(i==0){idle(s,t);s.P.ra.rotation.x=-.6+.5*Math.sin(t*6);s.P.la.rotation.x=-.5+.5*Math.sin(t*6);s.root.rotation.y=.5*Math.sin(t*3)}else if(i==1){walk(s,t,1);s.root.rotation.y=Math.PI*.5;s.root.position.x=-.4+Math.sin(t*.8)*.8;lift(s,t)}else{scrub(s,t);idle(s,t,i);s.P.la.rotation.x=-1.1+.4*Math.sin(t*9+i);s.P.ra.rotation.x=-1.1-.4*Math.sin(t*9+i)}});
    if(K==0)c(0,4.2-t*.35,12-t*1.3,0,1.2,-2);else c(-5.2,1.7,6.2-t*.3,-1.2,1.2,0,x.v?50:34)}}
  if(S=='t_race'){const kids=[0,1,2].map(i=>add(KID(i,{ex:'happy'}))),sh=[0,1,2].map(()=>add(SHADOW({s:.78})));
   return t=>{kids.forEach((k,i)=>{k.root.position.set(-1.8+i*1.2,0,6-t*4.2);k.root.rotation.y=Math.PI;runP(k,t+i);blinker(k,t,'happy',i)});
    sh.forEach((s,i)=>{s.root.position.set(-1.3+i*1.2,0,6-t*4.2+.6+.25*Math.sin(t*2+i));s.root.rotation.y=Math.PI;runP(s,t+i+.4,.9)});
    const z=6-t*4.2;if(K==0)c(3.5,1.2,z-5.5,-.5,1.0,z+.5);else c(-.2,.9,z-3.2,.2,1.0,z+1.5,x.v?60:42)}}
  if(S=='t_mayor'||S=='t_mayorfade'){const pod=new THREE.Group();pod.add(bx(1,1.1,.6,M('#7a4a2a'),0,.55,0));pod.add(bx(1.2,.1,.75,M('#5a3420'),0,1.15,0));const mic=bx(.05,.4,.05,M('#222'),0,1.35,.2);pod.add(mic);pod.position.set(0,0,-2);sc.add(pod);
   const stage=bx(5,.3,3,M('#a06a40'),0,.15,-2.6);sc.add(stage);const banner=textPlane('TOWN HALL',3.6,.9,{bg:'#c01830',fg:'#fff'});banner.position.set(0,3.6,-4.1);sc.add(banner);
   const mayor=add(MAYOR({ex:S=='t_mayor'?'happy':'speak'}));const msh=add(SHADOW());const crowd=[0,1,2,3,4,5].map(i=>{const f=add(FOLK(i,{ex:S=='t_mayor'?'happy':'worried'}));f.root.position.set(-2.4+(i%3)*2.4+(i>2?1.2:0),0,1.6+(i>2?1.6:0));f.root.rotation.y=Math.PI;return f});
   const ice=new THREE.Group();ice.add(new THREE.Mesh(new THREE.ConeGeometry(.08,.22,10),M('#d8a050')));ice.children[0].rotation.x=Math.PI;const sc1=new THREE.Mesh(new THREE.SphereGeometry(.1,12,10),M('#f4a0c0',.4));sc1.position.y=.13;ice.add(sc1);mayor.P.ra.add(ice);ice.position.set(0,-.75,.08);
   return t=>{crowd.forEach((f,i)=>{idle(f,t,i);blinker(f,t,f.ex=='happy'?'happy':(t%2<1?'worried':'shock'),i)});
    if(S=='t_mayor'){msh.root.position.set(0,.3,-1.55);msh.root.rotation.y=0;idle(msh,t);talk(msh,t);msh.P.hip.position.y+=0;mayor.root.position.set(1.5,.3,-2.6);mayor.root.rotation.y=-.4;idle(mayor,t);mayor.P.ra.rotation.x=-1.5-.25*Math.max(0,Math.sin(t*2));blinker(mayor,t,'happy');
     if(K==0)c(0,3.0,7.2-t*.35,0,1.9,-2);else c(3.6,2.3,2.2,.2,1.9,-2,x.v?50:36)}
    else{msh.root.visible=false;ice.visible=false;mayor.root.position.set(0,.3,-1.55);mayor.root.rotation.y=0;idle(mayor,t);talk(mayor,t);mayor.fade(.22+.05*Math.sin(t*5));mayor.face(Math.sin(t*9)>0?'speak':'happy');
     if(K==0)c(0,3.0,7.2-t*.3,0,1.9,-2);else c(-2.0,2.2,1.4,0,1.9,-1.6,x.v?50:36)}}}
  if(S=='t_frozen'){const ps=[[-1.2,0],[1.4,-2.5],[-1.6,-5.5]].map(([px,pz],i)=>{const p=add(FOLK(i+1,{ex:'worried'}));p.root.position.set(px,0,pz);p.root.rotation.y=px<0?1.2:-1.2;const s=add(SHADOW());s.root.position.set(px+(px<0?1.1:-1.1),0,pz);s.root.rotation.y=px<0?-1.2:1.2;people.push(p);shadows.push(s);return p});
   const hero=add(HERO({ex:'shock'}));hero.root.position.set(.4,0,2.4);hero.root.rotation.y=Math.PI*.9;
   return t=>{people.forEach((p,i)=>{idle(p,t,i);wave(p,t+i,i%2?'la':'ra');p.P.neck.rotation.y=.3*Math.sin(t*2);blinker(p,t,'worried',i)});shadows.forEach((s,i)=>{idle(s,0);s.P.ra.rotation.x=-.8;s.P.la.rotation.x=.3});
    idle(hero,t);blinker(hero,t,'shock',2);if(K==0)c(3.2,1.6,5.5-t*.3,-.4,1.3,-1.5);else c(-3.2,1.7,-.2,1.2,1.4,-2.8,x.v?50:34)}}
  if(S=='t_leave'){const sh=[...Array(16)].map((_,i)=>{const s=add(SHADOW());s.root.position.set(-2.2+(i%4)*1.4+((i*7)%3-1)*.2,0,-4-Math.floor(i/4)*1.8);s.root.rotation.y=Math.PI;return s});
   const ppl=[0,1,2,3].map(i=>{const p=add(FOLK(i,{ex:i%2?'shock':'sad'}));p.root.position.set(-2.4+i*1.6,0,2.5);p.root.rotation.y=Math.PI;return p});
   return t=>{const turn=ss(0,.6,t);sh.forEach((s,i)=>{s.root.rotation.y=lerp(0,Math.PI,turn);walk(s,t+i*.3,.9);s.root.position.z=-4-Math.floor(i/4)*1.8-Math.max(0,t-.5)*1.3});
    ppl.forEach((p,i)=>{idle(p,t,i);p.P.ra.rotation.x=-1.5;p.P.la.rotation.x=-.2;blinker(p,t,i%2?'shock':'sad',i)});
    if(K==0)c(0,2.4,7.5,0,1.2,-6);else c(-4.5,6-t*.3,-14-t*.6,0,1,-4,x.v?58:40)}}
  if(S=='t_fade'){const baker=add(BAKER({ex:'shock'}));baker.root.position.set(0,0,0);const girl=add(FOLK(3,{ex:'sad'}));girl.root.position.set(1.6,0,-2);girl.root.rotation.y=-.5;
   return t=>{idle(baker,t);baker.P.la.rotation.x=-1.6;baker.P.ra.rotation.x=-1.6;baker.P.la.rotation.z=-.4;baker.P.ra.rotation.z=.4;baker.P.neck.rotation.x=.35;baker.fade(lerp(1,.25,ss(.3,D-.5,t)));blinker(baker,t,'shock');
    idle(girl,t);girl.fade(lerp(.8,.15,ss(0,D,t)));blinker(girl,t,'sad',2);
    if(K==0)c(.4,1.5,2.4-t*.15,0,1.2,0,x.v?50:34);else c(2.6,1.6,1.8,1,1.4,-1.2)}}
 }
 // ===== KITCHEN =====
 if(S=='t_kitchen'||S=='t_dirty'){room(sc,st,{});const ctr=new THREE.Group();ctr.add(bx(3.2,.95,.7,M('#f4f4f4',.5),0,.47,-3.55));ctr.add(bx(3.2,.08,.78,M('#4a4a52',.3),0,.98,-3.55));ctr.add(bx(.9,.05,.5,M('#8a9aa8',.2),.5,1.0,-3.5));sc.add(ctr);
  const win=bx(1.6,1.1,.05,new THREE.MeshStandardMaterial({color:'#bfe6ff',emissive:'#8ac8ff',emissiveIntensity:.8}),0,2.1,-3.88);sc.add(win);
  const hero=HERO({ex:S=='t_kitchen'?'happy':'shock'});sc.add(hero.root);const chair=bx(.6,.5,.6,M('#8a5a30'),-1.6,.25,-.2);sc.add(chair);
  const sh=SHADOW();sc.add(sh.root);const st1=plates(6);st1.position.set(.5,1.0,-3.45);sc.add(st1);const phone=bx(.12,.2,.03,M('#111',.3));hero.P.ra.add(phone);phone.position.set(0,-.72,.12);
  const pile=new THREE.Group();for(let i=0;i<5;i++){const p=plates(4+i%3,M('#e8e0c8',.6));p.position.set(-1+i*.45,1.0,-3.5+(i%2)*.1);p.rotation.z=(i-2)*.08;pile.add(p)}sc.add(pile);pile.visible=S=='t_dirty';
  if(S=='t_kitchen'&&K==1){sc.clear();sky(sc,st);town(sc);const s2=SHADOW();sc.add(s2.root);const dg=dog();sc.add(dg);const leash=new THREE.Mesh(new THREE.CylinderGeometry(.012,.012,1,6),M('#c02020'));sc.add(leash);
   return t=>{const z=2-t*1.6;s2.root.position.set(1.2,0,z);s2.root.rotation.y=Math.PI;walk(s2,t);s2.P.ra.rotation.x=-.5;dg.position.set(1.0,0,z-1.2);dg.rotation.y=Math.PI/2;dg.userData.legs.forEach((l,i)=>l.rotation.z=.5*Math.sin(t*12+i*1.6));dg.userData.tail.rotation.y=.6*Math.sin(t*15);
    const a=V3(1.0+.0,.8,z-.6),b=V3(1.0,.62,z-1.0);leash.position.copy(a).lerp(b,.5);leash.scale.y=a.distanceTo(b);leash.lookAt(b);leash.rotateX(Math.PI/2);c(-1.4,1.3,z-3.4,1,1,z-.2)}}
  return t=>{if(S=='t_kitchen'){sitP(hero,t);hero.root.position.set(-1.6,0,-.2);hero.root.rotation.y=.5;hero.P.ra.rotation.x=-1.2;hero.P.neck.rotation.x=.2;blinker(hero,t,'happy');sh.root.position.set(.5,0,-2.85);sh.root.rotation.y=Math.PI;idle(sh,t);scrub(sh,t);
    st1.children.forEach((p,i)=>p.position.y=i*.04+(i==5?.06*Math.abs(Math.sin(t*4)):0));c(2.6,1.9,3.4-t*.2,-.6,1.0,-1.3,x.v?62:42)}
   else{idle(hero,t);hero.root.position.set(0,0,-1.6);hero.root.rotation.y=Math.PI;if(K==1)hero.root.rotation.y=.2;hero.P.la.rotation.x=-1.6;hero.P.la.rotation.z=.6;hero.P.ra.rotation.x=-1.6;hero.P.ra.rotation.z=-.6;blinker(hero,t,'shock');sh.root.visible=false;st1.visible=false;
    if(K==0)c(1.6,1.9,1.4-t*.15,-.2,1.2,-3.3);else c(.3,1.55,1.2-t*.1,0,1.55,-1.6,x.v?44:30)}}}
 // ===== BAKERY =====
 if(S=='t_bakery'){room(sc,st,{wall:'#f0d8b0',floor:'#8a6040'});const oven=new THREE.Group();oven.add(bx(1.6,1.6,1,M('#8a4a3a')));oven.children[0].position.y=.8;oven.add(bx(.9,.5,.05,new THREE.MeshStandardMaterial({color:'#ff9a40',emissive:'#ff7a20',emissiveIntensity:2.5}),0,.8,.52));oven.position.set(2.6,0,-3.3);sc.add(oven);
  const tbl=new THREE.Group();tbl.add(bx(2.4,.1,1,M('#c09060'),0,.95,0));[[-1.1,-.4],[1.1,-.4],[-1.1,.4],[1.1,.4]].forEach(([a,b])=>tbl.add(bx(.1,.9,.1,M('#8a6040'),a,.45,b)));tbl.position.set(.2,0,-1.8);sc.add(tbl);
  const dough=new THREE.Mesh(new THREE.SphereGeometry(.25,18,14),M('#f4e4c4',.6));dough.scale.y=.55;dough.position.set(.2,1.08,-1.8);dough.castShadow=true;sc.add(dough);
  for(let i=0;i<8;i++){const b=bread();b.position.set(-.8+i*.25,1.05,-1.55+(i%2)*.1);sc.add(b)}
  const shelf=bx(3,.1,.5,M('#8a6040'),-1.2,2.0,-3.7);sc.add(shelf);for(let i=0;i<6;i++){const b=bread();b.position.set(-2.4+i*.45,2.12,-3.7);sc.add(b)}
  const baker=BAKER({ex:'sleep'});sc.add(baker.root);const chair=bx(.6,.5,.6,M('#6a4228'),-2.0,.25,.4);sc.add(chair);const sh=SHADOW();sc.add(sh.root);
  return t=>{sitP(baker,t);baker.root.position.set(-2.0,0,.4);baker.root.rotation.y=.7;baker.P.neck.rotation.x=.45+.05*Math.sin(t*1.5);baker.P.neck.rotation.z=.2;baker.face('sleep');
   sh.root.position.set(.2,0,-1.2);sh.root.rotation.y=Math.PI;idle(sh,t);sh.P.la.rotation.x=-1.0+.4*Math.abs(Math.sin(t*4));sh.P.ra.rotation.x=-1.0+.4*Math.abs(Math.sin(t*4+1.5));dough.scale.set(1+.1*Math.sin(t*8),.55-.08*Math.sin(t*8),1);
   if(K==0)c(2.2,2.0,3.6-t*.2,-.8,1.0,-.6,x.v?64:44);else c(-.3,1.5,2.9,-1.9,.9,.3,x.v?48:34)}}
 // ===== NIGHT =====
 if(S=='t_night'){sky(sc,st,{night:1});town(sc,{night:1});const sh=[...Array(7)].map((_,i)=>{const s=SHADOW();sc.add(s.root);return s});
  return t=>{sh.forEach((s,i)=>{s.root.position.set(-1.8+(i%3)*1.7,0,1-i*1.6-t*1.2);s.root.rotation.y=Math.PI+.2*Math.sin(i);walk(s,t+i*.5,.8)});
   if(K==0)c(2.6,1.3,5-t*.4,0,1.2,-4);else c(-3.5,4.5,-2-t*.6,0,1,-6,x.v?56:40)}}
 // ===== TUESDAY =====
 if(S=='t_tuesday'){room(sc,st,{wall:'#d8d0c0'});const cal=textPlane('TUESDAY',1.6,1.1,{bg:'#f4f0e4',fg:'#c01830',font:110});cal.position.set(0,2.0,-3.88);sc.add(cal);const top=bx(1.6,.25,.04,M('#c01830'),0,2.66,-3.87);sc.add(top);
  const clk=new THREE.Group();clk.add(new THREE.Mesh(new THREE.CylinderGeometry(.35,.35,.05,32),M('#ffffff',.4)));clk.children[0].rotation.x=Math.PI/2;const hand=bx(.03,.28,.02,M('#111'),0,.12,.04);clk.add(hand);clk.position.set(1.6,2.3,-3.85);sc.add(clk);
  return t=>{hand.rotation.z=-t*6;c(.2+.1*t,2.0,1.4-t*.25,0,2.0,-3.9,x.v?46:32)}}
 // ===== HILL =====
 if(S=='t_hill'){sky(sc,st,{dusk:1});town(sc);const G=new THREE.Group();for(let i=0;i<40;i++)G.add(bx(3.2,.5,1.4,M('#6a9a4a'),0,-.25+i*.18,-46-i*1.3));sc.add(G);
  const hero=HERO({ex:'worried'});sc.add(hero.root);const sh=SHADOW();sc.add(sh.root);
  return t=>{const z=-44-t*1.5,y=Math.max(0,(-46-z)/1.3*.18+.0);const zs=z-3.2,ys=Math.max(0,(-46-zs)/1.3*.18);
   hero.root.position.set(-.5,y,z);hero.root.rotation.y=Math.PI;walk(hero,t,.55,5);hero.P.hip.rotation.x=.15;blinker(hero,t,'worried');sh.root.position.set(.4,ys,zs);sh.root.rotation.y=Math.PI;walk(sh,t+.6,.8);
   if(K==0)c(2.8,y+1.6,z+4.5,0,y+1.6,z-4);else c(-2.5,y+.9,z-6,0,y+1.6,z)}}
 // ===== TOWER INTERIOR / DOOR / BELOW / FEET / END =====
 if(['t_tower','t_speak','t_door','t_below','t_feet','t_noshadow','t_otherside','t_end'].includes(S)){
  sc.background=new THREE.Color('#05060a');sc.fog=new THREE.Fog('#05060a',10,40);st.env(sc,{sky:'#101830',ground:'#080808',hot:'#ffe0b0',hot2:'#4a6aff',k:1.2});
  const stone=M('#4a4640',.95);sc.add(bx(24,.2,24,stone,0,-.1,0));for(const[px,pz,w,d]of[[0,-9,24,.4],[-9,0,.4,24],[9,0,.4,24]])sc.add(bx(w,14,d,stone,px,7,pz));
  for(let i=0;i<6;i++){const col=bx(.9,12,.9,M('#5a5448'),(i%2?6:-6),6,-6+Math.floor(i/2)*5);sc.add(col)}
  const open=S=='t_door'?0:S=='t_tower'||S=='t_speak'?-1:1;   // door glow state
  const door=new THREE.Group();door.position.set(0,0,-7.5);sc.add(door);const brick=new THREE.MeshStandardMaterial({color:'#0a0a10',roughness:1});
  const built=S=='t_tower'?null:1;const BR=[];for(let y=0;y<9;y++)for(const sx of[-1,1])for(let k=0;k<2;k++){const b=bx(.7,.5,.6,brick,sx*(1.6+k*.7),.25+y*.5,0);door.add(b);BR.push(b)}
  for(let k=-3;k<=3;k++){const b=bx(.7,.5,.6,brick,k*.7,4.75,0);door.add(b);BR.push(b)}
  const glow=new THREE.Mesh(new THREE.PlaneGeometry(2.6,4.4),new THREE.MeshBasicMaterial({color:new THREE.Color('#fff0c0'),transparent:true,opacity:0}));glow.position.set(0,2.3,0);door.add(glow);
  const dl=new THREE.PointLight('#ffe8b8',0,30,1.4);dl.position.set(0,2.3,1.2);dl.castShadow=true;dl.shadow.mapSize.set(1024,1024);door.add(dl);
  const amb=new THREE.PointLight('#6a7aff',22,30,1.4);amb.position.set(0,8,3);sc.add(amb);for(const tx of[-6,6]){const tl=new THREE.PointLight('#ff9a40',10,12,1.6);tl.position.set(tx*.85,3,-4);sc.add(tl);sc.add(bx(.2,.5,.2,new THREE.MeshBasicMaterial({color:new THREE.Color('#ffb060').multiplyScalar(4)}),tx*.9,3,-4))}sc.add(new THREE.HemisphereLight('#5a6aa0','#1a1410',.5));const moon=new THREE.DirectionalLight('#8aa0ff',.6);moon.position.set(-5,10,6);sc.add(moon);
  const crowd=[...Array(S=='t_tower'?26:14)].map((_,i)=>{const s=SHADOW();sc.add(s.root);s.root.position.set(-5+(i%7)*1.6+((i*13)%5-2)*.15,0,-5.6+Math.floor(i/7)*1.25);return s});
  const hero=HERO({ex:'worried'});sc.add(hero.root);const my=SHADOW();sc.add(my.root);
  const carried=bx(.7,.5,.6,brick,0,0,0);sc.add(carried);
  if(S=='t_below'||S=='t_otherside'||S=='t_end'){const lower=new THREE.Group();const g2=new THREE.Group();lower.add(g2);sc.add(lower);}
  let under=null;if(S=='t_below'){sc.children.filter(o=>o.isMesh&&o.geometry.parameters&&o.geometry.parameters.width==24&&o.position.y<0).forEach(o=>{o.material=new THREE.MeshStandardMaterial({color:'#8aa0c0',roughness:.1,transparent:true,opacity:.25})});
   under=new THREE.Group();const tmp=new THREE.Scene();town(tmp,{seed:5});tmp.children.slice().forEach(o=>under.add(o));under.position.set(0,-9,0);under.scale.setScalar(.32);sc.add(under);
   const ul=new THREE.HemisphereLight('#ffe8c0','#6080a0',1.2);sc.add(ul);under.traverse(o=>{if(o.isMesh)o.material=o.material.clone()})}
  let other=null;if(S=='t_otherside'||S=='t_end'){other=HERO({ex:'happy'});other.root.position.set(0,0,-7.0);other.root.rotation.y=0;sc.add(other.root)}
  return t=>{const T=t;
   crowd.forEach((s,i)=>{idle(s,T,i);if(S=='t_tower'){const ph=(T*.6+i*.37)%1;s.P.la.rotation.x=s.P.ra.rotation.x=-1.0-.8*Math.sin(Math.PI*ph);s.root.rotation.y=Math.PI*.05*Math.sin(i)}else{s.root.rotation.y=Math.PI}});
   if(S=='t_tower'){BR.forEach((b,i)=>{const k=i/BR.length;b.visible=k<lerp(.55,.95,T/D)});dl.intensity=3+2*Math.sin(T*3);glow.material.opacity=.06;
    carried.position.set(-1.2+T*.4,1.4,-5);hero.root.position.set(0,0,5);hero.root.rotation.y=Math.PI;idle(hero,T);hero.face('shock');my.root.visible=false;
    if(K==0)c(0,1.6,4.2-T*.3,0,2.2,-6,x.v?60:42);else c(4,3.4,1.5,0,1.8,-6,x.v?58:40)}
   else if(S=='t_speak'){hero.root.position.set(0,0,1.8);hero.root.rotation.y=Math.PI;idle(hero,T);blinker(hero,T,'worried');my.root.position.set(0,0,-.2);idle(my,T);my.root.rotation.y=lerp(Math.PI,0,ss(.3,1.4,T));my.face(T>1.6&&Math.sin(T*14)>0?'speak':'neutral');
    dl.intensity=4;glow.material.opacity=.08;carried.visible=false;if(K==0)c(1.8,1.8,3.6,0,1.6,-.2);else c(.15,1.55,1.05,0,1.6,-.2,x.v?42:30)}
   else if(S=='t_door'){carried.visible=false;const g=ss(.2,D*.8,T);glow.material.opacity=g;glow.material.color.setScalar(1+4*g);dl.intensity=30*g;amb.intensity=10*(1-g*.6);
    hero.root.position.set(0,0,2.2);hero.root.rotation.y=Math.PI;idle(hero,T);hero.face('shock');my.root.position.set(0,0,0);idle(my,T);my.face(Math.sin(T*14)>0?'speak':'neutral');my.root.rotation.y=0;
    if(K==0)c(-1.6,1.9,5.6-T*.4,0,2.2,-6);else c(1.6,1.6,5.0,0,2.0,-7.5,x.v?50:36)}
   else if(S=='t_below'){carried.visible=false;glow.material.opacity=.9;glow.material.color.setScalar(4);dl.intensity=26;hero.root.position.set(1.6,0,2);idle(hero,T);hero.root.rotation.y=Math.PI;hero.face('shock');my.root.visible=false;
    const a=ss(0,D*.7,T);c(0,lerp(2.2,5.5,a),lerp(5,1.2,a),0,lerp(1.8,-3,a),lerp(-2,0,a),x.v?58:40)}
   else if(S=='t_feet'){carried.visible=false;glow.material.opacity=1;glow.material.color.setScalar(5);dl.intensity=70;dl.position.set(0,2.3,5);hero.noShadow();hero.root.position.set(0,0,1.5);hero.root.rotation.y=Math.PI;idle(hero,T);hero.P.neck.rotation.x=.5;hero.face('worried');my.root.visible=false;
    crowd.forEach((s,i)=>s.root.visible=false);carried.visible=true;carried.position.set(1.1,.25,1.6);carried.material=M('#8a8070');if(K==0)c(2.6,1.2,4.6,.3,.3,2.4,x.v?56:40);else c(-1.8,.8,3.6,.4,.2,2.2,x.v?50:36)}
   else if(S=='t_noshadow'){carried.visible=false;glow.material.opacity=1;glow.material.color.setScalar(5);dl.intensity=40;dl.position.set(0,2.3,4);hero.noShadow();hero.root.position.set(0,0,1.5);hero.root.rotation.y=0;idle(hero,T);hero.face(T<.6?'worried':'shock');my.root.visible=false;crowd.forEach(s=>s.root.visible=false);
    c(.1,1.6,4.4-T*.25,0,1.5,1.5,x.v?46:32)}
   else if(S=='t_otherside'||S=='t_end'){carried.visible=false;glow.material.opacity=.35;glow.material.color.setScalar(3);dl.intensity=14;BR.forEach(b=>b.visible=true);const fl=sc.userData.fl||(sc.userData.fl=(()=>{const l=new THREE.PointLight('#ffe8c0',8,6,1.5);l.position.set(0,2,-5.6);sc.add(l);return l})());hero.noShadow();my.root.visible=false;crowd.forEach(s=>s.root.visible=false);
    idle(other,T);wave(other,T);blinker(other,T,'happy');
    if(S=='t_otherside'){hero.root.position.set(0,0,-4.2);hero.root.rotation.y=Math.PI;idle(hero,T);hero.face('shock');if(K==0)c(1.4,1.7,-1.6,0,1.3,-7,x.v?48:34);else c(.3,1.55,-5.0,0,1.5,-7,x.v?40:28)}
    else{const k=ss(.8,D*.55,T);hero.root.position.set(0,0,-4.6);hero.root.rotation.y=0;idle(hero,T);hero.fade(1);hero.mats.forEach((m,i)=>{if(m!==hero.fm&&m.color){if(!m.userData.c0)m.userData.c0=m.color.clone();m.color.copy(m.userData.c0).lerp(new THREE.Color('#06060b'),k)}});
     if(k>.6&&!hero.dark){hero.dark=1;hero.fm.map=face('neutral',{shadow:true})}
     c(.2,1.65,-1.6+T*.25,0,1.6,-4.6,x.v?46:32)}}}}
 throw new Error('unknown shot '+S)};
