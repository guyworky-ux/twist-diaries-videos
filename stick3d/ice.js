// ESCAPE06 "Who Escapes The Ice?" (2026-12-31): 4 frozen in ice blocks that slide toward the edge of a glacier, all at the SAME TIME.
// Money melts his block with burning cash (water makes it slide off first), Talent kicks out and backflips onto a crevasse,
// Madness headbutts out with the ice still on his head and runs off the edge, Hard Work taps ONE spot every beat: the block splits there, the front half falls, he steps out.
import * as E from '/engine.js';
import {Stick,SCENES,rest,victory} from '/stick.js';
import {pctSprite,burst,flail,box} from '/mid.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
const B=60/128, END=33.5;
const LX=[-2.2,-.73,.73,2.2];
const NAMES=[['MONEY','#38e07a'],['TALENT','#ffcc22'],['MADNESS','#ff2a3a'],['HARD WORK','#ff7a22']];
const V=.2, Z0=-6.2;                         // block front z(t)=Z0+V*t ; glacier edge at z=0
const H_SPLIT0=28.6;const zf=(t)=>Z0+V*Math.min(t,H_SPLIT0+.2);
// key times
const M_FIRE=1.0, M_SLIDE=8.6;
const M_OUT=(()=>{for(let t=M_SLIDE;t<30;t+=.01){const u=t-M_SLIDE;if(zf(t)+.6*u*u+.2*u-.65*0.5>0)return t}})();   // Money
const T_FREE=14.0, T_FLIP=15.6, T_OUT=16.6;  // Talent
const D_FREE=20.6;
const D_OUT=(()=>{for(let t=D_FREE;t<30;t+=.01){if(zf(t)-.65+(t-D_FREE)*2.0>0)return t}})();               // Madness
const H_SPLIT=28.6;                          // Hard Work
const OUT=[M_OUT,T_OUT,D_OUT,1e9];
function pct(i,t){
  if(i==0)return t<M_SLIDE?Math.round(70*ss(M_FIRE,M_SLIDE,t)):70;
  if(i==1)return t<T_FREE?Math.round(85*ss(0,T_FREE,t)):95;
  if(i==2)return t<D_FREE?Math.round(90*ss(1,D_FREE,t)):98;
  const k=Math.floor(t/B);return t>=H_SPLIT+.4?100:Math.min(99,Math.round(k*.75))}
// ice material
const ICE=()=>new THREE.MeshStandardMaterial({color:'#bfe8ff',transparent:true,opacity:.42,roughness:.08,metalness:.1,depthWrite:false,emissive:'#1a5a90',emissiveIntensity:.25,envMapIntensity:1.4});
function iceBox(w,h,d){const g=new THREE.Group();const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),ICE());m.renderOrder=5;g.add(m);
  const e=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(w,h,d)),new THREE.LineBasicMaterial({color:'#eaffff',transparent:true,opacity:.9}));g.add(e);g.userData.m=m;return g}
// crack polylines on a face: returns group of thin glowing boxes, revealed by .set(u)
function cracks(seed,{w=1.3,h=2.2,n=6,z=.71,cx=0,cy=1.1}={}){const R=rng(seed),G=new THREE.Group(),segs=[];const mat=new THREE.MeshBasicMaterial({color:new THREE.Color('#ffffff').multiplyScalar(2.2),transparent:true,opacity:.95});
  for(let k=0;k<n;k++){let x=cx+(R()-.5)*.2,y=cy+(R()-.5)*.3,a=R()*Math.PI*2;for(let s=0;s<6;s++){const L=.12+R()*.16;a+=(R()-.5)*1.2;const nx=clamp(x+Math.cos(a)*L,-w/2,w/2),ny=clamp(y+Math.sin(a)*L,.02,h-.02);
    const len=Math.hypot(nx-x,ny-y);const b=new THREE.Mesh(new THREE.BoxGeometry(len,.018,.01),mat);b.position.set((x+nx)/2,(y+ny)/2,z);b.rotation.z=Math.atan2(ny-y,nx-x);b.visible=false;G.add(b);segs.push([k/n+s/(6*n),b]);x=nx;y=ny}}
  G.userData.set=u=>segs.forEach(([o,b])=>b.visible=o<u);return G}
function shards(seed,col='#cdeeff',n=26){const R=rng(seed),G=new THREE.Group(),S=[];const m=new THREE.MeshStandardMaterial({color:col,transparent:true,opacity:.7,roughness:.1,emissive:'#1a4a78',emissiveIntensity:.2});
  for(let i=0;i<n;i++){const s=.08+R()*.22;const b=new THREE.Mesh(new THREE.TetrahedronGeometry(s),m);G.add(b);S.push({b,p:[(R()-.5)*1.3,.2+R()*2,(R()-.5)*1.3],v:[(R()-.5)*5,1+R()*4,1+R()*4],r:[R()*9,R()*9]})}
  G.userData.set=u=>{G.visible=u>0&&u<2.2;if(!G.visible)return;S.forEach(({b,p,v,r})=>{b.position.set(p[0]+v[0]*u,Math.max(.05,p[1]+v[1]*u-4.9*u*u),p[2]+v[2]*u);b.rotation.set(r[0]*u,r[1]*u,0)})};return G}
function poke(f,t){const P=f.P;rest(f);const u=(t/B)%1,k=Math.exp(-u*7);P.ra.up.rotation.x=1.45;P.ra.lo.rotation.x=.25+.4*(1-k);P.la.up.rotation.x=.3;P.la.lo.rotation.x=1.2;P.spine.rotation.x=.08+.05*k;P.head.rotation.x=.15}
function struggle(f,t,a=1){const P=f.P;rest(f);P.spine.rotation.z=.06*Math.sin(t*23)*a;P.la.up.rotation.z=.4+.15*Math.sin(t*19)*a;P.ra.up.rotation.z=-.4-.15*Math.sin(t*21)*a;P.head.rotation.y=.2*Math.sin(t*17)*a}
function kick(f,t){const P=f.P;rest(f);const u=(t/(2*B))%1,k=Math.sin(Math.PI*ss(0,.35,u))*(u<.5?1:0);P.rl.up.rotation.x=1.6*k;P.rl.lo.rotation.x=-.2*(1-k);P.spine.rotation.x=-.25*k;P.la.up.rotation.z=.8;P.ra.up.rotation.z=-.8;P.ll.lo.rotation.x=-.2}
function headbutt(f,t){const P=f.P;rest(f);const u=(t/B*1.0)%1,k=Math.exp(-u*6);P.spine.rotation.x=.55*k;P.head.rotation.x=.3*k;P.la.up.rotation.x=-.4;P.ra.up.rotation.x=-.4}
function torch(f,t){const P=f.P;rest(f);P.ra.up.rotation.x=1.9+.15*Math.sin(t*6);P.ra.lo.rotation.x=.6;P.la.up.rotation.x=1.2;P.la.lo.rotation.x=1.0;P.head.rotation.x=-.2}
function runP(f,ph){const P=f.P;rest(f);const s=Math.sin(ph),c=Math.cos(ph);P.hip.position.y=.95+.05*Math.abs(c);P.spine.rotation.x=-.2;P.ll.up.rotation.x=.9*s;P.ll.lo.rotation.x=-(.3+.8*Math.max(0,-c));P.rl.up.rotation.x=-.9*s;P.rl.lo.rotation.x=-(.3+.8*Math.max(0,c));P.la.up.rotation.x=2.6+.4*s;P.ra.up.rotation.x=2.6-.4*s}
SCENES.ice=async(x)=>{const{sc,cam,st}=x;const SKY='#14223f';sc.background=new THREE.Color(SKY);sc.fog=new THREE.Fog('#1c2c4c',16,70);
  st.env(sc,{sky:'#2a4070',ground:'#3a4a60',hot:'#ffb080',hot2:'#5a8aff',k:2.2});
  sc.add(E.skyDome({a:'#0a1430',b:'#1d3a6a',c:'#ff7a50',h:'#ff8a5a',star:.6,neb:.5,band:.5}));
  // glacier shelf + cliff + ocean
  const snowM=new THREE.MeshStandardMaterial({color:'#7d93b4',roughness:.7});const cliffM=new THREE.MeshStandardMaterial({color:'#3a78a8',roughness:.25,emissive:'#0a2a4a',emissiveIntensity:.3});
  const shelf=new THREE.Mesh(new THREE.BoxGeometry(40,14,60),cliffM);shelf.position.set(0,-7.02,-30);shelf.receiveShadow=true;sc.add(shelf);
  const top=E.terrain({size:60,seg:120,f:(a,b)=>b>-1?-.02:.04*E.fbm(a*.4,b*.4),m:snowM});top.position.set(0,0.001,-30);top.scale.set(.667,1,1);
  const topM=new THREE.Mesh(new THREE.PlaneGeometry(40,60),snowM);topM.rotation.x=-Math.PI/2;topM.position.set(0,0,-30);topM.receiveShadow=true;sc.add(topM);
  const R=rng(5);for(let i=0;i<40;i++){const s=.3+R()*1.4;const r=new THREE.Mesh(new THREE.IcosahedronGeometry(s,0),snowM);r.position.set((R()<.5?-1:1)*(4.5+R()*12),s*.3,-2-R()*40);r.castShadow=r.receiveShadow=true;sc.add(r)}
  for(let i=0;i<10;i++){const h=6+R()*12;const m=new THREE.Mesh(new THREE.ConeGeometry(4+R()*5,h,5),snowM);m.position.set((R()-.5)*90,h/2-1,-55-R()*30);sc.add(m)}
  const sea=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.MeshStandardMaterial({color:'#123a5e',roughness:.15,metalness:.3}));sea.rotation.x=-Math.PI/2;sea.position.y=-14;sc.add(sea);
  for(let i=0;i<25;i++){const s=.6+R()*2;const b=new THREE.Mesh(new THREE.BoxGeometry(s*2,s*.5,s*1.5),cliffM);b.position.set((R()-.5)*50,-13.8,4+R()*40);b.rotation.y=R()*3;sc.add(b)}
  // edge lip
  sc.add(box(40,.12,.3,'#a8c0dc',{y:-.05,z:-.1}));
  // lights
  const key=new THREE.DirectionalLight('#ffb48a',2.6);key.position.set(-6,12,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:1,far:50});sc.add(key);sc.add(key.target);key.target.position.set(0,0,-3);
  sc.add(new THREE.HemisphereLight('#6a8ac8','#2a3550',.7));
  const snow=E.sparks({n:700,box:[16,10,16],at:[0,4,-3],col:'#ffffff',size:.03,vel:[1.2,-1.2,0],turb:.3,seed:2,op:.8});sc.add(snow);
  // blocks + figures
  const BW=1.2,BH=2.3,BD=1.3;
  const F=[],BK=[],CR=[],SH=[];
  NAMES.forEach(([n,c],i)=>{const f=Stick(n,c);f.label.scale.set(1.5,.375,1);f.label.position.y=2.75;f.root.rotation.y=Math.PI;const p=pctSprite(c);p.position.y=3.12;f.root.add(p);f.pct=p;sc.add(f.root);F.push(f);
    const g=new THREE.Group();sc.add(g);let blk;
    if(i==3){blk=new THREE.Group();const back=iceBox(BW,BH,BD-.32);back.position.set(0,BH/2,-.16);const front=iceBox(BW,BH,.3);front.position.set(0,BH/2,BD/2-.15);blk.add(back);blk.add(front);blk.userData.front=front;blk.userData.back=back}
    else{blk=iceBox(BW,BH,BD);blk.position.y=BH/2}
    g.add(blk);g.userData.blk=blk;BK.push(g);
    const cr=cracks(10+i*7,{w:BW,h:BH,n:i==3?1:7,z:BD/2+.01,cx:0,cy:i==3?1.25:1.4});if(i==3)cr.position.z=-.02;g.add(cr);CR.push(cr);
    const sh=shards(30+i,'#cdeeff');sc.add(sh);SH.push(sh)});
  // Hard Work: glowing tap spot + seam
  const spot=new THREE.Mesh(new THREE.CircleGeometry(.05,16),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffb060').multiplyScalar(3),transparent:true,opacity:.9}));spot.position.set(0,1.25,BD/2-.29);BK[3].add(spot);
  const seam=box(BW+.02,BH+.02,.012,'#ffffff',{e:2.5,sh:false});seam.position.set(0,BH/2,BD/2-.3);seam.visible=false;BK[3].add(seam);
  // Money: fire + puddle + cash
  const fire=E.sparks({n:160,box:[.35,.7,.35],at:[0,0,0],col:'#ff9a30',size:.06,vel:[0,1.6,0],turb:.05,seed:4});sc.add(fire);const fl=new THREE.PointLight('#ff8a30',0,6,2);sc.add(fl);
  const puddle=new THREE.Mesh(new THREE.CircleGeometry(1,32),new THREE.MeshStandardMaterial({color:'#6ab0e8',roughness:.02,metalness:.4,transparent:true,opacity:.7}));puddle.rotation.x=-Math.PI/2;puddle.position.y=.012;sc.add(puddle);
  const cash=box(.18,.08,.01,'#38e07a',{e:1.5,sh:false});F[0].P.ra.lo.add(cash);cash.position.set(0,-.33,-.05);
  // Talent: crevasse
  const crev=box(.25,6,1.6,'#0a2a4a',{sh:false});crev.material=new THREE.MeshBasicMaterial({color:'#06233d'});sc.add(crev);
  const crevLine=box(.04,.01,1.6,'#ffffff',{e:1.2,sh:false});sc.add(crevLine);
  // Madness: ice helmet
  const helm=iceBox(.55,.5,.55);F[2].P.head.add(helm);helm.position.y=.05;helm.visible=false;
  // stars / impact bursts
  const hitFx=[burst([LX[1],1.3,0],'#ffffff',T_FREE,{n:120,sp:4,seed:3,life:.6}),burst([LX[2],1.6,0],'#ffffff',D_FREE,{n:120,sp:4,seed:4,life:.6}),burst([LX[3],1.2,0],'#ffd090',H_SPLIT,{n:160,sp:4,seed:5,life:.8})];hitFx.forEach(o=>{o.material.size=.045;sc.add(o)});
  const camFocus=[[M_SLIDE+.2,M_OUT+.6,0],[T_FREE-.3,T_OUT+.6,1],[D_FREE-.3,D_OUT+.7,2],[H_SPLIT-1.0,END,3]];
  return t=>{const z=zf(t);
    // ---- camera: wide on the four, punch in on the lane where the event is
    let fx=0,zoom=0;camFocus.forEach(([a,b,i])=>{const u=ss(a,a+.5,t)*(1-ss(b-.4,b,t));if(u>0){fx=lerp(fx,LX[i],u);zoom=Math.max(zoom,u)}});
    if(t>H_SPLIT+1.4){const u=ss(H_SPLIT+1.4,END,t);zoom*=1-u*.6}
    const dist=lerp(10.6,6.0,zoom),fov=52;cam.fov=fov;
    cam.position.set(fx*.8+.3*Math.sin(t*.3),lerp(2.7,2.2,zoom),z+dist-1.5);cam.lookAt(fx,lerp(1.55,1.3,zoom),z-1.3);cam.updateProjectionMatrix();
    snow.position.set(0,0,z);key.position.set(-6,12,z+8);key.target.position.set(0,0,z-2);
    st.flash=(t>H_SPLIT&&t<H_SPLIT+.08?.25:0)+(t>T_FREE&&t<T_FREE+.06?.15:0)+(t>D_FREE&&t<D_FREE+.06?.15:0);
    // ---- per lane base positions
    BK.forEach((g,i)=>{g.position.set(LX[i],0,z-BD/2);g.rotation.set(0,0,0)});
    F.forEach((f,i)=>{f.root.position.set(LX[i],0,z-BD/2);f.root.rotation.set(0,Math.PI,0)});
    // ---- Money: torch melts the block, the water makes it slide off first
    {const g=BK[0],f=F[0],blk=g.userData.blk;let mz=z;const melt=ss(M_FIRE,M_SLIDE,t)*.55;
      if(t>M_SLIDE){const u=t-M_SLIDE;mz=z+.6*u*u+.2*u}
      g.position.z=mz-BD/2;f.root.position.z=mz-BD/2;
      blk.scale.y=1-melt;blk.position.y=BH*(1-melt)/2;blk.scale.x=blk.scale.z=1-melt*.15;
      let fy=0;const tOver=t-M_OUT;if(tOver>0){fy=-4.9*tOver*tOver-1*tOver;g.rotation.x=tOver*1.6;f.root.rotation.x=tOver*1.6}
      g.position.y=fy;f.root.position.y=fy;
      if(t<M_SLIDE)torch(f,t);else{flail(f,t)}
      cash.visible=t<M_SLIDE;fire.visible=t>M_FIRE&&t<M_SLIDE+.3;fire.position.set(LX[0]+.25,1.35+fy,mz-BD/2-.05);fl.position.copy(fire.position);fl.intensity=fire.visible?6+3*Math.sin(t*31):0;
      puddle.position.set(LX[0],.012,mz-BD/2);puddle.scale.setScalar(t<M_SLIDE?.6+melt*1.4:Math.max(.01,1.4-(t-M_SLIDE)));puddle.visible=t<M_OUT+.2}
    // ---- Talent: kicks, breaks out, backflip, lands on a crevasse
    {const g=BK[1],f=F[1];CR[1].userData.set(ss(.5,T_FREE,t));g.visible=t<T_FREE;SH[1].position.set(LX[1],0,z-BD/2);SH[1].userData.set(t-T_FREE);
      const cz=z-BD/2-1.6;crev.position.set(LX[1]+.0,-3+ss(T_FLIP+.5,T_OUT,t)*.0,cz);crev.scale.x=.01+ss(T_FLIP+.6,T_OUT-.1,t)*3;crev.visible=t>T_FLIP+.5;crevLine.position.set(LX[1],.01,cz);crevLine.visible=t>T_FREE+.6&&t<T_FLIP+.7;
      if(t<T_FREE)kick(f,t);
      else if(t<T_FLIP){victory(f,t);f.root.position.z=z-BD/2-ss(T_FREE,T_FREE+.6,t)*1.0;f.root.rotation.y=Math.PI}
      else if(t<T_OUT){const u=(t-T_FLIP)/(T_OUT-T_FLIP);f.root.position.z=lerp(z-BD/2-1.0,cz,u);f.root.position.y=2.2*Math.sin(Math.PI*Math.min(1,u*1.05));f.root.rotation.x=-u*Math.PI*2;rest(f);f.P.ll.up.rotation.x=1.2;f.P.rl.up.rotation.x=1.2;f.P.ll.lo.rotation.x=-1.6;f.P.rl.lo.rotation.x=-1.6}
      else{const u=t-T_OUT;flail(f,t);f.root.position.set(LX[1],-4.9*u*u*1.2,cz);f.root.rotation.set(0,Math.PI,0)}}
    // ---- Madness: headbutts out, ice stays on his head, runs the wrong way, off the edge
    {const g=BK[2],f=F[2];CR[2].userData.set(ss(1,D_FREE,t));g.visible=t<D_FREE;SH[2].position.set(LX[2],0,z-BD/2);SH[2].userData.set(t-D_FREE);helm.visible=t>=D_FREE;
      if(t<D_FREE){headbutt(f,t);g.position.x=LX[2]+.03*Math.sin(t*40)*Math.exp(-((t/B)%1)*6)}
      else if(t<D_OUT){const u=t-D_FREE;runP(f,t*13);const ex=z-BD/2+u*2.0;f.root.position.set(LX[2]+.25*Math.sin(u*5),0,ex);f.root.rotation.y=Math.PI+.3*Math.sin(u*5)}
      else{const u=t-D_OUT;flail(f,t);f.root.position.set(LX[2]+.25*Math.sin((D_OUT-D_FREE)*5),-4.9*u*u-0,zf(D_OUT)-BD/2+(D_OUT-D_FREE)*2+u*2);f.root.rotation.x=u*2}}
    // ---- Hard Work: taps one spot every beat; the block splits there
    {const g=BK[3],f=F[3],blk=g.userData.blk;const kb=Math.floor(t/B);spot.scale.setScalar(1+Math.min(kb,60)*.06);spot.material.opacity=.5+.4*Math.exp(-((t/B)%1)*6);
      CR[3].userData.set(ss(14,H_SPLIT,t));seam.visible=t>H_SPLIT-.6&&t<H_SPLIT+.15;
      // the block's front reaches the edge; front slab tips over
      const fr=blk.userData.front;const u=t-H_SPLIT;
      if(u>0){fr.position.set(0,BH/2-4.9*Math.max(0,u-.45)**2,BD/2-.15+u*1.3);fr.rotation.x=Math.min(1.6,Math.max(0,u-.3)*2.4);spot.visible=false}
      else{fr.position.set(0,BH/2,BD/2-.15);fr.rotation.x=0}
      if(t<H_SPLIT)poke(f,t);else{const v=ss(H_SPLIT+.3,H_SPLIT+1.2,t);f.root.position.z=z-BD/2+1.0*v;victory(f,t)}}
    // ---- labels
    F.forEach((f,i)=>{const out=t>OUT[i]-.05;f.pct.userData.set(out?'OUT':pct(i,t)+'%');f.label.visible=f.pct.visible=!(out&&t>OUT[i]+1.0)&&!(i==3&&t>H_SPLIT+.7)});
  }};
