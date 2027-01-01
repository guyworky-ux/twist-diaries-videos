// LOYAL01 (2027-01-01, VIDEO 1): "He Carried His Friend The Whole Fight" — hex-tile arena floating on a rock pillar over a stormy night sea.
// Money counts cash on an edge tile (tile drops), Talent shows off (a giant wave takes him), Madness beats up LOYALTY (new, violet) who never puts down
// his injured friend HARD WORK. Madness' mega ground-pound shatters the whole floor: everyone falls... HARD WORK wakes up, catches the centre tile (on the pillar)
// with one hand and Loyalty with the other, then pulls him up. Reciprocity twist (technique from the liked "Don't Forget The First Man"; own story).
import * as E from '/engine.js';
import {Stick,SCENES,rest,victory,run} from '/stick.js';
import {pctSprite,burst,flail,box} from '/mid.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
export const B=60/128, END=33.5;
const S3=Math.sqrt(3);
// ---- time warp: freeze 20.0-20.35 before the pound lands
const FZ0=20.0,FZ1=20.35;const tw=t=>t<FZ0?t:t<FZ1?FZ0:t-(FZ1-FZ0);
// ---- key times (warped timeline, see tw)
export const K={M_HIT:.15,M_DROP:3.3,M_OUT:3.6,L_K1:2.8,L_P1:3.75,T_KICK:5.6,D_DODGE:8.0,POUND1:9.9,DROP1:10.5,WAVE0:11.0,T_OUT:12.9,
  L_H:[14.9,15.8,16.7,17.6],JUMP:19.2,SHATTER:20.45,CATCH:20.8,D_OUT:21.85,UP0:22.4,UP1:24.2,PULL1:26.4,WIN:26.6};
// pct raw weights
const KW={M:[[0,30],[.15,20],[3.3,20]],T:[[0,30],[2,34],[5.6,45],[8.2,40],[12.3,42]],D:[[0,30],[.15,38],[3.75,44],[5.6,30],[8.2,25],[9.9,45],[12.6,48],[17.6,62]],
  L:[[0,10],[2.8,7],[3.75,5],[12.5,5],[14.9,4],[15.8,3.2],[16.7,2.6],[17.6,1.9]]};
const kv=(a,t)=>{if(t<=a[0][0])return a[0][1];for(let i=1;i<a.length;i++)if(t<a[i][0]){const[t0,v0]=a[i-1],[t1,v1]=a[i];return v0+(v1-v0)*ss(0,1,(t-t0)/Math.max(.001,Math.min(.25,t1-t0)))}return a[a.length-1][1]};
export const OUTT={M:K.M_OUT,T:K.T_OUT,D:K.D_OUT,L:1e9};
export function pcts(t){const w={};for(const k of'MTDL')w[k]=t<OUTT[k]?kv(KW[k],t):0;if(t>=K.D_OUT)return{M:0,T:0,D:0,L:100};const s=w.M+w.T+w.D+w.L;const o={};for(const k of'MTDL')o[k]=Math.round(w[k]/s*100);return o}
// ---- keyframe path
const path=(a,t)=>{if(t<=a[0][0])return[a[0][1],a[0][2]];for(let i=1;i<a.length;i++)if(t<a[i][0]){const[t0,x0,z0]=a[i-1],[t1,x1,z1]=a[i];const u=ss(0,1,(t-t0)/(t1-t0));return[lerp(x0,x1,u),lerp(z0,z1,u)]}const l=a[a.length-1];return[l[1],l[2]]};
// tiles: flat-top hex, size 1 (centre distance sqrt3)
const TILES=[];for(let q=-2;q<=2;q++)for(let r=-2;r<=2;r++){if(Math.abs(q+r)>2)continue;TILES.push({q,r,x:1.5*q,z:S3*(r+q/2)})}
const near=(x,z)=>TILES.reduce((b,T)=>Math.hypot(T.x-x,T.z-z)<Math.hypot(b.x-x,b.z-z)?T:b);
// ---- paths (x,z) per character
const PM=[[0,-2.5,1.1],[.15,-2.5,1.1],[.6,-2.95,1.4]];
const PT=[[0,2.4,-1.3],[4.6,2.4,-1.3],[5.5,1.15,.55],[6.3,.6,-.2],[7.9,.6,-.2],[8.15,-.2,.2],[9,-.2,.2],[10.5,.4,-.7],[12.2,.4,-.7]];
const PD=[[0,-1.75,.75],[.9,-1.75,.75],[2.5,.55,1.55],[5.6,.55,1.55],[6.2,-.9,.25],[7.5,-.9,.25],[8.15,1.9,-1.35],[8.6,2.25,-1.6],[9.0,2.0,-1.45],[9.4,1.8,-1.25],[9.9,2.1,-1.1],[13.9,2.1,-1.1],[14.6,.55,1.55],[18.2,.55,1.55],[18.8,.2,1.8],[19.2,.2,1.8],[20.45,.55,1.6]];
const PL=[[0,1.35,.75],[2.8,1.35,.75],[3.1,1.6,.9],[3.75,1.6,.9],[4.05,1.8,1.0],[12.4,1.8,1.0],[12.7,1.95,1.05],[14.9,1.95,1.05],[15.1,2.05,1.1],[15.8,1.95,1.0],[16.0,2.05,1.1],[16.7,2.0,1.05],[16.9,2.15,1.15],[17.6,2.1,1.1],[17.8,2.25,1.2]];
const facing=(f,dx,dz)=>{f.root.rotation.y=Math.atan2(-dx,-dz)};
// ---- poses
function punch(f,u){const P=f.P;rest(f);const k=Math.sin(Math.PI*clamp(u/.35));P.ra.up.rotation.x=1.55*k+.3;P.ra.lo.rotation.x=1.6*(1-k);P.la.up.rotation.x=.6;P.la.lo.rotation.x=1.9;P.spine.rotation.x=-.25*k;P.spine.rotation.y=-.35*k;P.rl.up.rotation.x=-.35;P.ll.up.rotation.x=.35}
function kickp(f,u){const P=f.P;rest(f);const k=Math.sin(Math.PI*clamp(u/.4));P.rl.up.rotation.x=1.7*k;P.rl.lo.rotation.x=-.3*(1-k);P.spine.rotation.x=.25*k;P.la.up.rotation.z=.9;P.ra.up.rotation.z=-.9;P.ll.lo.rotation.x=-.25}
function guard(f,t,hit=0){const P=f.P;rest(f);P.hip.position.y=.8;P.spine.rotation.x=-.35+.3*hit;P.la.up.rotation.x=1.9;P.ra.up.rotation.x=1.9;P.la.lo.rotation.x=1.9;P.ra.lo.rotation.x=1.9;P.la.up.rotation.z=-.25;P.ra.up.rotation.z=.25;
  P.ll.up.rotation.x=.55;P.ll.lo.rotation.x=-.8;P.rl.up.rotation.x=-.2;P.rl.lo.rotation.x=-.5}
function carry(f,t,k=1){const P=f.P;rest(f);P.spine.rotation.x=-.32;P.la.up.rotation.x=-.5;P.ra.up.rotation.x=-.5;P.la.lo.rotation.x=1.9;P.ra.lo.rotation.x=1.9;P.la.up.rotation.z=.35;P.ra.up.rotation.z=-.35;P.hip.position.y=.92}
function limp(f,t){const P=f.P;rest(f);P.spine.rotation.x=-.5;P.head.rotation.z=.3;P.la.up.rotation.x=1.2;P.ra.up.rotation.x=1.2;P.la.lo.rotation.x=.5;P.ra.lo.rotation.x=.5;P.la.up.rotation.z=-.25;P.ra.up.rotation.z=.25;
  P.ll.up.rotation.x=1.25;P.rl.up.rotation.x=1.25;P.ll.lo.rotation.x=-1.4+.1*Math.sin(t*2);P.rl.lo.rotation.x=-1.4;P.ll.up.rotation.z=.35;P.rl.up.rotation.z=-.35}
function countc(f,t){const P=f.P;rest(f);const u=.5+.5*Math.sin(t*14);P.la.up.rotation.x=.7;P.la.lo.rotation.x=1.5;P.ra.up.rotation.x=.6+.15*u;P.ra.lo.rotation.x=1.3+.3*u;P.spine.rotation.x=-.15}
function stagger(f,t){const P=f.P;rest(f);P.spine.rotation.x=.35;P.la.up.rotation.x=-.6;P.ra.up.rotation.x=1.2;P.la.up.rotation.z=.8;P.ra.up.rotation.z=-.9;P.ll.up.rotation.x=-.3;P.rl.up.rotation.x=.4}
function crouchJ(f,u){const P=f.P;rest(f);P.hip.position.y=.95-.35*u;P.spine.rotation.x=-.4*u;P.la.up.rotation.x=-.8*u;P.ra.up.rotation.x=-.8*u;P.ll.up.rotation.x=.9*u;P.rl.up.rotation.x=.9*u;P.ll.lo.rotation.x=-1.6*u;P.rl.lo.rotation.x=-1.6*u}
function pound(f){const P=f.P;rest(f);P.la.up.rotation.x=3.0;P.ra.up.rotation.x=3.0;P.la.lo.rotation.x=.4;P.ra.lo.rotation.x=.4;P.ll.up.rotation.x=.8;P.rl.up.rotation.x=.6;P.ll.lo.rotation.x=-1.4;P.rl.lo.rotation.x=-1.2;P.spine.rotation.x=.15}
function hangUp(f,t,swing=0){const P=f.P;rest(f);P.la.up.rotation.x=3.05;P.la.up.rotation.z=-.05;P.ra.up.rotation.x=.15;P.ra.up.rotation.z=-.1;P.ll.up.rotation.x=.25*Math.sin(t*3)*swing;P.rl.up.rotation.x=-.2*Math.sin(t*3)*swing;P.ll.lo.rotation.x=-.3;P.rl.lo.rotation.x=-.4}
function hangBoth(f,t){const P=f.P;rest(f);P.la.up.rotation.x=3.05;P.ra.up.rotation.x=3.05;P.la.up.rotation.z=.12;P.ra.up.rotation.z=-.12;P.ll.up.rotation.x=.3*Math.sin(t*4);P.rl.up.rotation.x=-.3*Math.sin(t*4);P.ll.lo.rotation.x=-.5;P.rl.lo.rotation.x=-.5}
function kneelPull(f,u){const P=f.P;rest(f);P.hip.position.y=.55;P.spine.rotation.x=-1.0+.7*u;P.la.up.rotation.x=1.3+.9*u;P.ra.up.rotation.x=1.3+.9*u;P.la.lo.rotation.x=.2+1.0*u;P.ra.lo.rotation.x=.2+1.0*u;
  P.ll.up.rotation.x=1.55;P.ll.lo.rotation.x=-1.55;P.rl.up.rotation.x=.2;P.rl.lo.rotation.x=-1.5}
function flipP(f,u){const P=f.P;rest(f);P.ll.up.rotation.x=1.6;P.rl.up.rotation.x=1.6;P.ll.lo.rotation.x=-2;P.rl.lo.rotation.x=-2;P.la.up.rotation.x=1.2;P.ra.up.rotation.x=1.2;P.spine.rotation.x=-.4}
// ---- scene
SCENES.loyal=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#05070f');sc.fog=new THREE.Fog('#070b18',18,70);
  st.env(sc,{sky:'#1a2850',ground:'#0a0a0a',hot:'#c8d8ff',hot2:'#5a7dff',k:2.2});
  sc.add(E.skyDome({a:'#02030a',b:'#0e1630',c:'#1c2440',h:'#121a30',star:.15,neb:.3,band:0}));
  // clouds
  const clouds=E.puffs({n:40,box:[120,10,60],at:[0,24,-50],col:'#1a2238',lit:'#5a6a9a',size:26,op:.55,seed:4});sc.add(clouds);
  // sea
  const SEA=-9;const sg=new THREE.PlaneGeometry(220,220,110,110);sg.rotateX(-Math.PI/2);const sp0=sg.attributes.position.array.slice();
  const sea=new THREE.Mesh(sg,new THREE.MeshStandardMaterial({color:'#0a1a2c',roughness:.25,metalness:.35,emissive:'#04101c'}));sea.position.y=SEA;sea.receiveShadow=true;sc.add(sea);
  const seaH=(X,Z,t)=>.55*Math.sin(X*.23+t*1.3)+.4*Math.sin(Z*.31-t*1.7+X*.1)+.2*Math.sin((X+Z)*.7+t*2.6);
  // pillar + tiles
  const rockM=new THREE.MeshStandardMaterial({color:'#262a33',roughness:.95});
  const pil=new THREE.Mesh(new THREE.CylinderGeometry(.75,1.6,12,9,6),rockM);pil.position.y=-6.2;pil.castShadow=pil.receiveShadow=true;sc.add(pil);
  const pg=pil.geometry.attributes.position;const R0=rng(5);for(let i=0;i<pg.count;i++){const k=1+(R0()-.5)*.22;pg.setX(i,pg.getX(i)*k);pg.setZ(i,pg.getZ(i)*k)}pil.geometry.computeVertexNormals();
  const topM=new THREE.MeshStandardMaterial({color:'#3b3f4c',roughness:.7});
  const R=rng(21);
  TILES.forEach((T,i)=>{const g=new THREE.Group();const geo=new THREE.CylinderGeometry(.96,.9,.4,6);geo.rotateY(Math.PI/2);const m=new THREE.Mesh(geo,topM);m.position.y=-.2;m.castShadow=m.receiveShadow=true;g.add(m);
    const em=new THREE.LineBasicMaterial({color:new THREE.Color('#38d8ff').multiplyScalar(2.2)});const e=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.CylinderGeometry(.965,.965,.02,6).rotateY(Math.PI/2)),em);e.position.y=.005;g.add(e);
    g.position.set(T.x,0,T.z);sc.add(g);Object.assign(T,{g,em,drop:1e9,spin:[(R()-.5)*3,(R()-.5)*3],dl:R()*.22})});
  const centre=TILES.find(T=>T.q==0&&T.r==0);
  // drops
  near(-2.5,1.1).drop=K.M_DROP;
  const d1=[[3,-1.73],[3,0],[1.5,-2.6],[0,-3.46]].map(([a,b])=>near(a,b));d1.forEach((T,i)=>T.drop=K.DROP1+i*.12);
  const d2=[[-3,1.73],[-1.5,2.6],[-3,0],[-1.5,-2.6],[0,3.46],[1.5,2.6],[3,1.73]].map(([a,b])=>near(a,b));d2.forEach((T,i)=>{if(T.drop>1e8)T.drop=14.8+i*.55});
  TILES.forEach(T=>{if(T!==centre&&T.drop>1e8)T.drop=K.SHATTER+T.dl});
  // lights
  const key=new THREE.DirectionalLight('#cdd8ff',1.9);key.position.set(5,12,9);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:.5,far:50});sc.add(key);sc.add(key.target);
  sc.add(new THREE.HemisphereLight('#6a7ab0','#101010',.6));const back=new THREE.DirectionalLight('#5a7dff',1.2);back.position.set(-6,5,-8);sc.add(back);
  const flashL=new THREE.DirectionalLight('#e8f0ff',0);flashL.position.set(-10,20,-10);sc.add(flashL);
  const glow=new THREE.PointLight('#38d8ff',3,6,2);glow.position.set(0,.3,0);sc.add(glow);
  const rain=E.sparks({n:1600,box:[24,18,20],at:[0,6,0],col:'#a8c0ff',size:.03,vel:[-2,-14,0],turb:.1,seed:9,op:.55});sc.add(rain);
  const BOLTS=[[-14,30,-30,-10,-5,-34,1.9],[12,30,-28,8,-6,-30,7.3],[-4,32,-40,-6,-6,-42,20.45],[16,30,-36,12,-4,-38,28.9]].map(([a,b,c,d,e,f,t0],i)=>{const o=E.bolt(V3(a,b,c),V3(d,e,f),{r:.18,seed:i+3,branch:4});o.userData.t0=t0;sc.add(o);return o});
  // figures
  const C={M:['MONEY','#38e07a'],T:['TALENT','#ffcc22'],D:['MADNESS','#ff2a3a'],L:['LOYALTY','#9a7bff']};
  const F={};for(const k of'MTDL'){const f=Stick(C[k][0],C[k][1]);sc.add(f.root);const p=pctSprite(C[k][1]);p.scale.set(1.9,.6,1);p.position.y=2.85;f.label.scale.set(1.2,.3,1);f.label.position.y=2.32;f.root.add(p);f.pct=p;F[k]=f}
  const HW=Stick('HARD WORK','#ff7a22');HW.label.scale.set(1.0,.25,1);HW.label.position.y=2.35;sc.add(HW.root);
  // money props: gold cash pile
  const gold=new THREE.MeshStandardMaterial({color:'#e8c050',metalness:.85,roughness:.3});const cashM=new THREE.MeshStandardMaterial({color:'#3fae5a',roughness:.6});
  const pile=new THREE.Group();for(let i=0;i<7;i++){const b=new THREE.Mesh(new THREE.BoxGeometry(.5,.12,.26),i%3?cashM:gold);b.position.set((i%2-.5)*.3,.06+Math.floor(i/2)*.12,(i%3-1)*.05);b.rotation.y=i*.7;b.castShadow=true;pile.add(b)}sc.add(pile);
  const bill=new THREE.Mesh(new THREE.BoxGeometry(.2,.1,.01),cashM);F.M.P.ra.lo.add(bill);bill.position.y=-.34;
  // wave
  const wv=new THREE.Group();const wg=new THREE.CylinderGeometry(1.15,1.15,16,28,1,true,0,Math.PI);const wm=new THREE.MeshStandardMaterial({color:'#2a6a9a',transparent:true,opacity:.78,roughness:.15,metalness:.2,emissive:'#0c2a44',side:2});
  const wmesh=new THREE.Mesh(wg,wm);wmesh.rotation.x=Math.PI/2;wmesh.rotation.y=Math.PI/2;wv.add(wmesh);
  const foam=E.sparks({n:700,box:[1.2,1.2,16],at:[.6,1.6,0],col:'#e8f4ff',size:.09,vel:[5,1,0],turb:.6,seed:12,op:.9});wv.add(foam);sc.add(wv);
  const waveX=t=>-11+(t-K.WAVE0)*8.3;
  // splashes
  const SPL=[[K.M_DROP+1.36,-2.6,1.2],[K.T_OUT+1.1,5.2,-.7],[K.D_OUT+.35,.7,2.1]].map(([t0,a,b],i)=>{const o=burst([a,SEA+.2,b],'#cfe8ff',t0,{n:260,sp:6,seed:30+i,life:1.6});sc.add(o);return o});
  const dust=burst([2.1,.1,-1.1],'#38d8ff',K.POUND1,{n:160,sp:4,seed:41,life:.9});sc.add(dust);
  const dust2=burst([.55,.1,1.6],'#9fdcff',K.SHATTER,{n:140,sp:5,seed:42,life:.9});dust2.visible=false;
  const distant=new THREE.Mesh(new THREE.CylinderGeometry(6,6,90,32,1,true,0,Math.PI),new THREE.MeshStandardMaterial({color:'#0e2236',roughness:.3,side:2,transparent:true,opacity:.9}));distant.rotation.z=Math.PI/2;distant.rotation.y=.15;sc.add(distant);
  const camS={p:V3(0,6,13),l:V3(0,.6,0)};
  return T=>{const t=tw(T);
    // sea + tiles
    const a=sg.attributes.position.array;for(let i=0;i<a.length;i+=3)a[i+1]=sp0[i+1]+seaH(sp0[i],sp0[i+2],T);sg.attributes.position.needsUpdate=true;if(((T*30)|0)%3==0)sg.computeVertexNormals();
    TILES.forEach(Ti=>{const u=t-Ti.drop;const sh=ss(-.7,0,u);Ti.em.color.setRGB(lerp(.22,1,sh)*2.4,lerp(.85,.15,sh)*2.4,lerp(1,.15,sh)*2.4);
      if(u<0){Ti.g.position.set(Ti.x+(sh>0?.03*Math.sin(T*70):0)*sh,0,Ti.z);Ti.g.rotation.set(0,0,0)}else{Ti.g.position.set(Ti.x,-4.9*u*u,Ti.z);Ti.g.rotation.set(Ti.spin[0]*u,0,Ti.spin[1]*u)}Ti.g.visible=u<2.2});
    const tileY=(X,Z)=>{const Ti=near(X,Z);const u=t-Ti.drop;return u>0?-4.9*u*u:0};
    // ---- MONEY
    {const f=F.M,[px,pz]=path(PM,t);let y=0;if(t>=K.M_DROP){const u=t-K.M_DROP;y=-4.9*u*u;flail(f,T);f.root.rotation.x=-u*2}else if(t>K.M_HIT&&t<.75)stagger(f,T);else countc(f,T);
      f.root.position.set(px,y,pz);if(t<K.M_DROP)facing(f,.3,1);pile.position.set(px+.45,y+(t>K.M_DROP?0:0),pz-.15);pile.rotation.z=t>K.M_DROP?(t-K.M_DROP)*3:0;f.root.visible=t<K.M_DROP+1.5;pile.visible=f.root.visible}
    // ---- TALENT
    {const f=F.T;let[px,pz]=path(PT,t);let y=0;f.root.rotation.set(0,0,0);
      const flip=(t0,d=.75)=>{const u=(t-t0)/d;if(u>0&&u<1){flipP(f,u);y=2.4*u*(1-u)*1.6;f.root.rotation.x=-u*Math.PI*2;return true}return false};
      if(t<4.6){facing(f,-.4,1);if(!flip(.55)&&!flip(2.05)&&!flip(3.55)){victory(f,T)}}
      else if(t<5.6){facing(f,-1.25,1.85);const u=(t-5.15)/.45;if(u>0){kickp(f,1-Math.abs(u-.5)*2);y=.8*Math.sin(Math.PI*clamp(u))}else run(f,T*13)}
      else if(t<7.9){facing(f,-1,.2);victory(f,T);f.P.hip.position.y=.95+.12*Math.abs(Math.sin(T*8))}
      else if(t<8.2){facing(f,-1,.2);const P=f.P;rest(f);P.spine.rotation.z=.5;P.la.up.rotation.z=1.2}
      else if(t<K.WAVE0+.9){facing(f,.2,1);victory(f,T)}
      else{const wx=waveX(t);if(wx<px-.3){facing(f,.2,1);victory(f,T);const P=f.P;P.head.rotation.y=-.3}else{flail(f,T);px=Math.max(px,wx-.4);const off=px>3.6?px-3.6:0;const uo=off/8.3;y=.8*Math.min(1,(t-(K.WAVE0+(px+11)/8.3))*3)-4.9*uo*uo*2;f.root.rotation.z=-(px-.4)*1.2}}
      f.root.position.set(px,y,pz);f.root.visible=t<K.T_OUT+1.4}
    // ---- MADNESS
    {const f=F.D;let[px,pz]=path(PD,t);let y=0;f.root.rotation.set(0,0,0);const L=F.L.root.position;
      if(t<.9){facing(f,-1,.5);punch(f,(t+.2)/.6)}
      else if(t<2.5){facing(f,2.3,.8);run(f,T*13)}
      else if(t<5.6){facing(f,1.05,-.65);if(t>2.55&&t<3.2)kickp(f,(t-2.55)/.6);else if(t>3.5&&t<4.1)punch(f,(t-3.5)/.5);else{const P=f.P;rest(f);P.spine.rotation.x=-.2;P.la.up.rotation.x=1.2+.3*Math.sin(T*9);P.ra.up.rotation.x=1.2-.3*Math.sin(T*9);P.la.lo.rotation.x=1.8;P.ra.lo.rotation.x=1.8}}
      else if(t<7.5){if(t<6.2){flail(f,T);f.root.rotation.z=(t-5.6)*4;y=.5*Math.sin(Math.PI*(t-5.6)/.6)}else{facing(f,1.5,-.4);const P=f.P;rest(f);P.spine.rotation.x=-.3+.1*Math.sin(T*10);P.la.up.rotation.x=1.4;P.ra.up.rotation.x=1.4;P.la.lo.rotation.x=1.6;P.ra.lo.rotation.x=1.6}}
      else if(t<8.6){facing(f,2.8,-1.6);run(f,T*15)}
      else if(t<9.4){facing(f,1,-.6);flail(f,T*1.3);f.root.rotation.x=-.35*Math.sin(T*9)}
      else if(t<K.POUND1){const u=(t-9.4)/.5;pound(f);y=1.8*Math.sin(Math.PI*u)}
      else if(t<K.WAVE0){facing(f,-.5,1);crouchJ(f,1-ss(K.POUND1,K.POUND1+.5,t))}
      else if(t<13.9){facing(f,-.5,1);const wx=waveX(t);if(Math.abs(wx-px)<1.2){guard(f,T,.5);px+=.25*ss(-1.2,1.2,wx-px)}else{const P=f.P;rest(f);P.spine.rotation.x=-.3+.1*Math.sin(T*10);P.la.up.rotation.x=1.4;P.ra.up.rotation.x=1.4;P.la.lo.rotation.x=1.6;P.ra.lo.rotation.x=1.6}if(t>12.2){px+=.25}}
      else if(t<14.6){facing(f,-1.5,2.6);run(f,T*14)}
      else if(t<18.2){facing(f,L.x-px,L.z-pz);const h=K.L_H.find(h=>t>h-.3&&t<h+.35);if(h)punch(f,(t-(h-.3))/.55);else{const P=f.P;rest(f);P.spine.rotation.x=-.2;P.la.up.rotation.x=1.3+.3*Math.sin(T*9);P.ra.up.rotation.x=1.3-.3*Math.sin(T*9);P.la.lo.rotation.x=1.8;P.ra.lo.rotation.x=1.8}}
      else if(t<K.JUMP){facing(f,L.x-px,L.z-pz);crouchJ(f,ss(18.2,19.1,t))}
      else if(t<K.SHATTER){facing(f,L.x-px,L.z-pz);pound(f);const u=(t-K.JUMP)/(K.SHATTER-K.JUMP);y=2.4*Math.sin(Math.PI*u)}
      else{const u=t-K.SHATTER;flail(f,T);y=-4.9*u*u;px+=u*1.6;pz+=u*1.2;f.root.rotation.z=u*3;if(u<.15)crouchJ(f,1)}
      if(t<K.SHATTER&&t>=K.POUND1+.6){y+=Math.min(0,tileY(px,pz))}
      f.root.position.set(px,y,pz);f.root.visible=t<K.D_OUT+.6}
    // ---- LOYALTY + HARD WORK
    {const f=F.L,[px0,pz0]=path(PL,t);let px=px0,pz=pz0,y=0;f.root.rotation.set(0,0,0);const D=F.D.root.position;
      const hits=[K.L_K1,K.L_P1,...K.L_H];const hh=hits.find(h=>t>h&&t<h+.5);
      const edge=V3(.75,0,.43);                                  // centre tile edge facing Loyalty's tile
      if(t<K.SHATTER){facing(f,-(D.x-px),-(D.z-pz));   // turns his BACK... no: he faces away to protect the friend? keep the friend away from Madness
        facing(f,(D.x-px),(D.z-pz));
        if(t<2.6){carry(f,T);const P=f.P;P.hip.position.y=.92+.02*Math.sin(T*6)}else guard(f,T,hh!==undefined?Math.exp(-(t-hh)*6):0);
        HW.root.position.set(0,0,0);f.root.add(HW.root);limp(HW,T);HW.root.position.set(0,.42,.3);HW.root.rotation.set(.15,0,0);HW.label.visible=false}
      else{ // falling, then caught by Hard Work
        const u=t-K.SHATTER;sc.add(HW.root);
        const ex=edge.x,ez=edge.z;
        if(t<K.CATCH){ // both fall, still together
          y=-4.9*u*u;px=lerp(px0,ex+.55,ss(0,.35,u));pz=lerp(pz0,ez+.32,ss(0,.35,u));flail(f,T);
          HW.root.position.set(px-.2,y+.9,pz+.25);HW.root.rotation.set(-.3,f.root.rotation.y,.4);flail(HW,T+1)}
        else{ // catch: HW hangs from the centre tile edge by one hand, holds Loyalty with the other
          const c=t-K.CATCH;const bob=.18*Math.exp(-c*3)*Math.sin(c*12);
          let hy=-2.15+bob, lyOff=-1.95;let up=0;
          if(t>K.UP0){up=ss(K.UP0,K.UP1,t)}
          const yaw=Math.atan2(-ex,-ez)+Math.PI;         // HW faces the pillar (toward centre)
          if(up<.01){HW.root.position.set(ex+.12,hy,ez+.07);HW.root.rotation.set(0,yaw,0);hangUp(HW,T,1);HW.P.la.up.rotation.x=3.05;HW.P.ra.up.rotation.x=0.05;
            px=ex+.12;pz=ez+.07;y=hy+lyOff;f.root.rotation.set(0,yaw,0);hangUp(f,T,1.5)}
          else if(t<K.UP1){ // HW climbs onto the tile while Loyalty hangs on his leg? -> Loyalty hangs on the tile edge with one hand meanwhile
            HW.root.position.set(ex+.12-.5*ss(.6,1,up),lerp(hy,0,ss(0,.85,up)),ez+.07-.3*ss(.6,1,up));HW.root.rotation.set(0,yaw,0);hangBoth(HW,T);if(up>.6){kneelPull(HW,0)}
            px=ex+.12;pz=ez+.07;y=-2.15+.0*bob;f.root.rotation.set(0,yaw,0);hangUp(f,T,1.2);f.P.la.up.rotation.x=3.05}
          else if(t<K.PULL1){ // HW kneels at the edge and pulls Loyalty up
            const k=ss(K.UP1,K.PULL1,t);HW.root.position.set(ex-.38,0,ez-.23);HW.root.rotation.set(0,yaw+Math.PI,0);kneelPull(HW,k);
            px=ex+.2;pz=ez+.12;y=lerp(-2.15,-.9,k);f.root.rotation.set(0,yaw,0);hangBoth(f,T);if(k>.85){y=lerp(-.9,0,ss(.85,1,k));px=lerp(ex+.2,ex-.1,ss(.85,1,k));pz=lerp(ez+.12,ez-.06,ss(.85,1,k))}}
          else{ // stand together
            const w=t-K.PULL1;HW.root.position.set(ex-.75,0,ez-.42);HW.root.rotation.set(0,Math.atan2(-1,-.6)*0+.5,0);px=ex-.05;pz=ez+.05;y=0;
            f.root.rotation.set(0,lerp(yaw,-.6,ss(0,.6,w)),0);HW.root.rotation.y=lerp(yaw+Math.PI,.55,ss(0,.6,w));
            if(w<1.4){rest(f);rest(HW);const P=f.P;P.ra.up.rotation.x=1.2;P.ra.up.rotation.z=.5;HW.P.la.up.rotation.x=1.2;HW.P.la.up.rotation.z=-.5}else{victory(f,T);victory(HW,T+.7)}}
        }
        HW.label.visible=true}
      f.root.position.set(px,y,pz)}
    // % sprites
    const pc=pcts(t);for(const k of'MTDL'){const f=F[k];const out=t>=OUTT[k];f.pct.userData.set(out?'OUT':pc[k]+'%');f.pct.visible=f.label.visible=true;if(t>K.SHATTER&&t<K.D_OUT&&k=='L')f.pct.userData.set('?');if(k=='L'&&t>K.WIN)f.pct.visible=false}
    // wave
    {const wx=waveX(t);wv.visible=t>K.WAVE0-.2&&t<K.WAVE0+3.2;wv.position.set(wx,-.75+.7*ss(K.WAVE0,K.WAVE0+.6,t),0);wm.opacity=.8}
    distant.visible=T>30.2;distant.position.set(0,lerp(-14,-3.5,ss(30.2,33.5,T)),-45);
    // lightning
    let fl=0;BOLTS.forEach(o=>{const u=T-o.userData.t0;o.visible=u>0&&u<.22;if(o.visible){o.userData.set(((u*30)|0)%3);fl=Math.max(fl,1-u/.22)}});flashL.intensity=fl*3;
    st.flash=fl*.12+(Math.abs(T-(K.SHATTER+(FZ1-FZ0)))<.06?.5:0)+(Math.abs(t-K.POUND1)<.05?.12:0)+(Math.abs(t-K.CATCH)<.05?.25:0);
    glow.intensity=t<K.SHATTER?8:0;
    // camera (smoothed target)
    const ct=(T)=>{const t=tw(T);
    if(T<2.4)return[-1.6,3.3,6.8,-1.8,1.0,.7];
    if(t<4.9)return[.9,3.2,6.6,.9,1.0,1.0];
    if(t<9.5)return[.5,3.9,8.2,.6,1.0,.1];
    if(t<10.9)return[1.7,3.3,6.9,1.7,.9,-.6];
    if(t<13.6)return[.9,4.3,9.0,1.2,.8,-.2];
    if(t<K.JUMP-.2)return[1.5,2.9,6.4,1.3,1.1,1.1];
    if(t<K.SHATTER+.15)return[1.2,3.9,8.4,1.1,2.1,1.3];
    if(t<K.UP0)return[4.6,-.6,6.2,.6,-1.4,.5];
    if(t<K.PULL1+.6){const u=ss(K.UP0,K.PULL1,t);return[4.6-.4*u,-.6+1.2*u,6.2,.6,-1.4+1.3*u,.5]}
    const w=T-(K.PULL1+.6+(FZ1-FZ0));return[2.6+2*ss(0,6,w),1.8+4*ss(1,6,w),6.5+9*ss(1,6,w),.3,.6-1.5*ss(1,6,w),.2]};
    const fast=(t>K.SHATTER-.1&&t<K.SHATTER+.6);const n=fast?3:9,dt=fast?.04:.07;const acc=[0,0,0,0,0,0];let wsum=0;
    for(let i=-n;i<=n;i++){const v=ct(Math.max(0,T+i*dt));const w=1-Math.abs(i)/(n+1);wsum+=w;for(let j=0;j<6;j++)acc[j]+=v[j]*w}
    camS.p.set(acc[0]/wsum,acc[1]/wsum,acc[2]/wsum);camS.l.set(acc[3]/wsum,acc[4]/wsum,acc[5]/wsum);
    const shk=(Math.abs(t-K.POUND1)<.3?.12:0)+(t>K.SHATTER&&t<K.SHATTER+.5?.18:0)+(K.L_H.some(h=>t>h&&t<h+.12)?.05:0);
    cam.position.copy(camS.p).add(V3(Math.sin(T*61)*shk,Math.sin(T*53)*shk,0));cam.lookAt(camS.l);cam.fov=x.v?52:40;cam.updateProjectionMatrix();
    rain.position.set(camS.l.x,camS.l.y+2,camS.l.z);key.target.position.copy(camS.l);key.position.set(camS.l.x+5,camS.l.y+12,camS.l.z+9)
  }};
