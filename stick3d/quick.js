// ESCAPE07 "Who Escapes The Quicksand?" (2027-01-01, VIDEO 2): 4 sink in one quicksand pit at sunset, all at the SAME TIME.
// Money won't let go of his gold (throws cash to stand on: sinks), Madness thrashes (fastest down), Talent jumps (deeper) then a vine... snaps,
// NEW character KNOWLEDGE (mint, glasses) does the real survival rule: stop moving, lie back, float, move slowly -> rolls out on hard ground.
import * as E from '/engine.js';
import {Stick,SCENES,rest,victory} from '/stick.js';
import {pctSprite,burst,flail,box,climb} from '/mid.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
export const B=60/87, END=33.5;
const LX=[-2.1,-.7,.7,2.1];
const NAMES=[['MONEY','#38e07a'],['MADNESS','#ff2a3a'],['TALENT','#ffcc22'],['KNOWLEDGE','#4fe0b0']];
export const K={CASH:3.5,STEP:4.2,M_OUT:10.3,D_UNDER:8.3,D_UP:9.0,D_OUT:12.2,VINE:14.0,SNAP:16.6,T_OUT:18.2,STILL:6.3,LIE:8.0,PAD0:18.6,EDGE:27.0,STAND:28.4,BUB:31.3};
const PR=4.9; // pit radius
// sink depth (m) of root below the surface
function depth(i,t){
  if(i==0){ if(t<K.STEP)return lerp(.8,1.0,ss(0,K.STEP,t)); if(t<K.M_OUT-1)return lerp(1.0,1.6,ss(K.STEP,K.M_OUT-1,t)); return lerp(1.55,2.9,ss(K.M_OUT-1,K.M_OUT+.8,t))}
  if(i==1){ if(t<K.D_UNDER)return lerp(.85,1.75,ss(0,K.D_UNDER,t))+.05*Math.sin(t*17); if(t<K.D_UP)return lerp(1.75,2.2,ss(K.D_UNDER,K.D_UNDER+.3,t)); if(t<K.D_UP+.5)return lerp(2.2,.9,ss(K.D_UP,K.D_UP+.35,t));
    return lerp(.9,2.9,ss(K.D_UP+.5,K.D_OUT+.6,t))+.06*Math.sin(t*19)}
  if(i==2){ const j=Math.min(9,Math.floor(t/(2*B)));if(t<K.VINE-.5)return .75+j*.085+.05*ss(0,.3,(t/(2*B))%1); if(t<K.SNAP)return lerp(.75+9*.085,-1.6,ss(K.VINE-.5,K.VINE+.4,t))-ss(K.VINE+.4,K.SNAP,t)*1.1;
    const u=t-K.SNAP;return Math.min(2.9,-2.7+4.9*u*u+ (u>.75?(u-.75)*1.2:0))}
  // Knowledge: sinks slowly to knee, stops; lies back and floats
  if(t<K.STILL)return lerp(.7,.95,ss(0,K.STILL,t)); return .95}
const PAD=t=>{if(t<K.PAD0)return 0;const n=Math.min((t-K.PAD0)/B,(K.EDGE-K.PAD0)/B);const k=Math.floor(n),f=n-k;return (k+ss(0,.6,f))/((K.EDGE-K.PAD0)/B)};
export const OUT=[K.M_OUT+.3,K.D_OUT+.2,K.T_OUT,1e9];
export function pct(i,t){
  if(i==0)return t<K.STEP?Math.round(lerp(30,22,ss(K.CASH,K.STEP,t))):Math.round(lerp(22,3,ss(K.STEP,K.M_OUT,t)));
  if(i==1)return t<K.D_UNDER?Math.round(lerp(34,12,ss(0,K.D_UNDER,t))):t<K.D_UP+.4?2:Math.round(lerp(25,1,ss(K.D_UP+.4,K.D_OUT,t)));
  if(i==2)return t<K.VINE?Math.round(lerp(30,14,ss(0,K.VINE-.5,t))):t<K.SNAP?Math.round(lerp(14,95,ss(K.VINE,K.SNAP-.3,t))):3;
  if(t<K.LIE)return Math.round(lerp(6,4,ss(0,K.LIE,t)));if(t<K.PAD0)return Math.round(lerp(4,20,ss(K.LIE,K.PAD0,t)));if(t<K.STAND)return Math.min(99,Math.round(20+79*PAD(t)));return 100}
// poses
function thrash(f,t){flail(f,t*1.3);f.P.head.rotation.y=.5*Math.sin(t*15);f.P.spine.rotation.z=.15*Math.sin(t*11)}
function armsOut(f,t){const P=f.P;rest(f);P.la.up.rotation.z=1.35;P.ra.up.rotation.z=-1.35;P.la.lo.rotation.x=.1;P.ra.lo.rotation.x=.1;P.head.rotation.x=.1*Math.sin(t)}
function holdUp(f,t,k=1){const P=f.P;rest(f);P.ra.up.rotation.x=2.9*k;P.ra.lo.rotation.x=.25;P.la.up.rotation.x=.8+.5*Math.sin(t*12);P.la.up.rotation.z=.6;P.la.lo.rotation.x=.8}
function throwP(f,u){const P=f.P;rest(f);const k=Math.sin(Math.PI*clamp(u));P.la.up.rotation.x=-.6+2.4*clamp(u*1.5);P.la.lo.rotation.x=.4;P.ra.up.rotation.x=2.9;P.ra.lo.rotation.x=.25;P.spine.rotation.x=-.25*k}
function jumpUp(f,u){const P=f.P;rest(f);const k=Math.sin(Math.PI*u);P.la.up.rotation.x=2.9*k;P.ra.up.rotation.x=2.9*k;P.la.up.rotation.z=.3;P.ra.up.rotation.z=-.3;P.spine.rotation.x=-.1*k}
function lieBack(f,t,stroke){const P=f.P;rest(f);const s=Math.sin(stroke*Math.PI*2);P.la.up.rotation.z=1.2+.5*s;P.ra.up.rotation.z=-1.2-.5*s;P.la.up.rotation.x=.2;P.ra.up.rotation.x=.2;P.ll.up.rotation.z=.25;P.rl.up.rotation.z=-.25;P.head.rotation.x=-.2}
SCENES.quick=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#1a1024');sc.fog=new THREE.Fog('#3a2034',22,75);
  st.env(sc,{sky:'#5a3050',ground:'#2a1a10',hot:'#ffb070',hot2:'#7a5aff',k:2.4});
  sc.add(E.skyDome({a:'#120a22',b:'#3a1e4a',c:'#ff7a3a',h:'#ff9a50',star:.25,neb:0,band:0}));
  // ground (dry cracked earth) with the pit cut out visually by the quicksand disc on top
  const gM=new THREE.MeshStandardMaterial({color:'#5a3e28',roughness:.95});const g=new THREE.Mesh(new THREE.RingGeometry(PR-.02,90,96,1),gM);g.rotation.x=-Math.PI/2;g.position.y=.02;g.receiveShadow=true;sc.add(g);
  const Rr=rng(3);for(let i=0;i<60;i++){const a=Rr()*Math.PI*2,r=PR+1+Rr()*22;const s=.3+Rr()*1.4;const rk=E.boulder(s,new THREE.MeshStandardMaterial({color:'#4a3322',roughness:.95}),i+2,2);rk.position.set(Math.cos(a)*r,s*.3,Math.sin(a)*r-2);if(rk.position.z>-1&&Math.abs(rk.position.x)<11)rk.position.z-=14;rk.castShadow=rk.receiveShadow=true;sc.add(rk)}
  // mesas far away
  for(let i=0;i<9;i++){const w=8+Rr()*14,h=6+Rr()*10;const m=box(w,h,6,'#2a1628',{x:-60+i*15+Rr()*6,y:h/2,z:-55-Rr()*15,sh:false});sc.add(m)}
  // quicksand disc (slightly below ground), displaced each frame: swirl + rings around sinkers
  const qg=new THREE.CircleGeometry(PR,120,0,Math.PI*2);qg.rotateX(-Math.PI/2);const q0=qg.attributes.position.array.slice();
  const qs=new THREE.Mesh(qg,new THREE.MeshStandardMaterial({color:'#d6ac72',roughness:.8,emissive:'#2a1a0a'}));qs.position.y=.04;qs.receiveShadow=false;sc.add(qs);
  const rim=new THREE.Mesh(new THREE.TorusGeometry(PR,.12,8,80),new THREE.MeshStandardMaterial({color:'#4a3220',roughness:1}));rim.rotation.x=Math.PI/2;rim.position.y=.05;sc.add(rim);
  // tree + vine over Talent
  const bark=new THREE.MeshStandardMaterial({color:'#2e1e14',roughness:.95});
  const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.22,.38,6.5,8),bark);trunk.position.set(1.2,3.2,-PR-.6);trunk.castShadow=false;sc.add(trunk);
  const branch=new THREE.Mesh(new THREE.CylinderGeometry(.09,.16,5.6,6),bark);branch.position.set(.95,5.2,-2.7);branch.rotation.x=-Math.PI/2+.25;branch.castShadow=false;sc.add(branch);
  for(let i=0;i<6;i++){const l=new THREE.Mesh(new THREE.SphereGeometry(.9+Rr()*.5,8,6),new THREE.MeshStandardMaterial({color:'#2a3a1a',roughness:1}));l.position.set(1.2+(Rr()-.5)*2.6,6.3+Rr()*1,-PR-.4+(Rr()-.5)*2+ (i>3?2.2:0));sc.add(l)}
  const VTOP=V3(.7,4.95,-.15);const vine=new THREE.Mesh(new THREE.CylinderGeometry(.025,.025,1,6),new THREE.MeshStandardMaterial({color:'#3f5a22',roughness:.9}));sc.add(vine);
  const vine2=vine.clone();sc.add(vine2);
  // lights
  const key=new THREE.DirectionalLight('#ffc08a',3.0);key.position.set(-6,9,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.5,far:60});sc.add(key);sc.add(key.target);
  sc.add(new THREE.HemisphereLight('#a080c0','#2a1810',.75));const rimL=new THREE.DirectionalLight('#8a7aff',1.3);rimL.position.set(6,5,-8);sc.add(rimL);
  const dust=E.sparks({n:400,box:[20,6,14],at:[0,2,0],col:'#ffd0a0',size:.03,vel:[.6,.1,0],turb:.3,seed:5,op:.5});sc.add(dust);
  // figures
  const F=NAMES.map(([n,c],i)=>{const f=Stick(n,c);sc.add(f.root);f.label.scale.set(1.25,.31,1);sc.add(f.label);const p=pctSprite(c);p.scale.set(1.8,.56,1);sc.add(p);f.pct=p;return f});
  // Knowledge glasses
  {const gm=new THREE.MeshStandardMaterial({color:'#111',roughness:.3,metalness:.6});for(const s of[-1,1]){const r=new THREE.Mesh(new THREE.TorusGeometry(.055,.012,6,16),gm);r.position.set(s*.065,.02,-.15);F[3].P.head.add(r)}
    const br=new THREE.Mesh(new THREE.BoxGeometry(.05,.012,.012),gm);br.position.set(0,.02,-.155);F[3].P.head.add(br)}
  // Money gold sack + cash bundle
  const gold=new THREE.MeshStandardMaterial({color:'#e8c050',metalness:.8,roughness:.35});
  const sack=new THREE.Mesh(new THREE.SphereGeometry(.2,14,10),gold);sack.scale.set(1,1.15,1);F[0].P.ra.lo.add(sack);sack.position.y=-.45;
  const cash=new THREE.Group();for(let i=0;i<4;i++){const b=new THREE.Mesh(new THREE.BoxGeometry(.5,.08,.26),new THREE.MeshStandardMaterial({color:'#3fae5a',roughness:.6}));b.position.y=i*.08;b.rotation.y=i*.3;cash.add(b)}sc.add(cash);
  // sand plops
  const PL=[[0,LX[1]],[2*B,LX[2]],[4*B,LX[2]],[K.STEP,LX[0]],[K.D_UP,LX[1]],[K.M_OUT,LX[0]],[K.D_OUT,LX[1]],[K.T_OUT-.5,LX[2]],[K.SNAP+.75,LX[2]]].map(([t0,xx],i)=>{const o=burst([xx,.1,0],'#c8985a',t0,{n:110,sp:3.2,seed:60+i,life:1.0});o.material.size=.08;sc.add(o);return o});
  const bub=burst([PR+.9,.1,.0],'#e0b070',K.BUB,{n:90,sp:1.6,seed:91,life:2.2});bub.material.size=.07;sc.add(bub);
  const headW=new THREE.Vector3();
  // camera shots: [px,py,pz, lx,ly,lz]
  const ct=t=>{
    if(t<3.3)return[0,2.4,9.6,0,1.0,0];
    if(t<5.6)return[-1.4,1.9,6.6,-1.4,1.0,0];
    if(t<K.LIE+1.6)return[1.4,1.9,6.6,1.4,.9,0];
    if(t<12.9)return[-1.4,1.9,6.6,-1.4,.9,0];
    if(t<K.T_OUT+.4)return[.8,2.2,8.0,.8,1.9,-.1];
    if(t<K.EDGE+.6){const u=PAD(t);return[2.6+2.5*u,2.2,6.6,2.6+2.5*u,.6,0]}
    const w=t-(K.EDGE+.6);return[5.2-1.6*ss(1.5,5,w),1.9+.8*ss(1.5,5,w),6.6+2.4*ss(1.5,5,w),5.2-1.0*ss(1.5,5,w),1.0,0]};
  return t=>{
    // quicksand surface
    const a=qg.attributes.position.array;const ds=[0,1,2,3].map(i=>depth(i,t));
    for(let i=0;i<a.length;i+=3){const X=q0[i],Z=q0[i+2];const r=Math.hypot(X,Z);let y=.03*Math.sin(r*3-t*.8+Math.atan2(Z,X)*3)*(r/PR);
      for(let k=0;k<4;k++){const kx=k==3?LX[3]+PAD(t)*2.6:LX[k];const d=Math.hypot(X-kx,Z);const act=k==1?1.6:k==2?1:k==0?.6:.15;if(t<OUT[k]+1.2)y+=-.12*Math.exp(-d*d*3)+.035*act*Math.sin(d*9-t*7)*Math.exp(-d*.9)}
      if(r>PR-.25)y*=(PR-r)/.25;a[i+1]=y}
    qg.attributes.position.needsUpdate=true;if(((t*30)|0)%2==0)qg.computeVertexNormals();
    // ---- Money
    {const f=F[0];f.root.position.set(LX[0],-ds[0],0);f.root.rotation.set(0,Math.PI,0);
      if(t>K.CASH-.3&&t<K.CASH+.5)throwP(f,(t-(K.CASH-.3))/.8);else if(t<K.M_OUT-1.2)holdUp(f,t);else{holdUp(f,t,1);f.P.la.up.rotation.x=2.6+.4*Math.sin(t*14)}
      const cu=t-K.CASH;cash.visible=cu>0&&t<K.M_OUT;if(cu>0){const v=clamp(cu/.5);cash.position.set(LX[0]+.15,lerp(1.2,.02,v)+1.2*Math.sin(Math.PI*v)*.6-(t>K.STEP?ss(K.STEP,K.STEP+1.5,t)*.5:0),lerp(0,.75,v));cash.rotation.z=t>K.STEP?.4:0}
      if(t>K.STEP-.2&&t<K.STEP+.6){f.root.position.z=lerp(0,.45,ss(K.STEP-.2,K.STEP+.2,t))}else if(t>=K.STEP+.6)f.root.position.z=.45;
      f.root.visible=t<K.M_OUT+1.2}
    // ---- Madness
    {const f=F[1];f.root.position.set(LX[1],-ds[1],0);f.root.rotation.set(0,Math.PI,0);thrash(f,t);if(t>K.D_UP&&t<K.D_UP+.5){const P=f.P;P.la.up.rotation.x=3;P.ra.up.rotation.x=3}
      f.root.visible=t<K.D_OUT+1.0&&!(t>K.D_UNDER+.35&&t<K.D_UP)}
    // ---- Talent
    {const f=F[2];let y=-ds[2];f.root.position.set(LX[2],y,0);f.root.rotation.set(0,Math.PI,0);
      if(t<K.VINE-.5){const u=(t/(2*B))%1;jumpUp(f,ss(0,.35,u)*(1-ss(.35,.8,u)))}
      else if(t<K.VINE){jumpUp(f,ss(K.VINE-.5,K.VINE-.2,t));f.P.la.up.rotation.x=3;f.P.ra.up.rotation.x=3}
      else if(t<K.SNAP){f.root.rotation.set(0,0,0);climb(f,(t-K.VINE)*7,1.2);f.root.position.z=-.2}
      else{flail(f,t);f.root.rotation.set(0,Math.PI,0);const u=t-K.SNAP;f.root.rotation.x=-clamp(u*2.5,0,1.9);if(u>.75){f.root.rotation.x=-1.9}}
      f.root.visible=t<K.T_OUT+1.0;
      // vine: from branch to hands; snaps
      const hand=V3(LX[2],y+2.05,-.2);if(t<K.VINE){hand.set(LX[2]+.1,1.1,-.15)}
      const top=VTOP.clone();const L1=t<K.SNAP?top.distanceTo(hand):0;
      if(t<K.SNAP){vine.visible=true;vine2.visible=false;vine.position.copy(top).lerp(hand,.5);vine.scale.set(1,L1,1);vine.quaternion.setFromUnitVectors(V3(0,1,0),top.clone().sub(hand).normalize())}
      else{const u=t-K.SNAP;vine.visible=u<1.2;vine2.visible=u<1.2;const mid=top.clone().lerp(V3(LX[2],2.6,-.2),.55);const a1=top,b1=mid.clone().add(V3(.3*u,-1.5*u*u,0));vine.position.copy(a1).lerp(b1,.5);vine.scale.set(1,a1.distanceTo(b1),1);vine.quaternion.setFromUnitVectors(V3(0,1,0),a1.clone().sub(b1).normalize());
        const c2=mid.clone().add(V3(0,-4.9*u*u,0)),d2=c2.clone().add(V3(0,-1.4,0));vine2.position.copy(c2).lerp(d2,.5);vine2.scale.set(1,1.4,1);vine2.quaternion.set(0,0,0,1)}}
    // ---- Knowledge
    {const f=F[3];const px=LX[3]+PAD(t)*2.75;
      if(t<K.STILL){f.root.position.set(px,-ds[3],0);f.root.rotation.set(0,Math.PI,0);const P=f.P;rest(f);P.la.up.rotation.z=.6+.3*Math.sin(t*5);P.ra.up.rotation.z=-.6-.3*Math.sin(t*5);P.head.rotation.y=.6*Math.sin(t*2.2)}
      else if(t<K.LIE){f.root.position.set(px,-ds[3],0);f.root.rotation.set(0,Math.PI,0);armsOut(f,t)}
      else if(t<K.EDGE){const u=ss(K.LIE,K.LIE+1.2,t);const n=t<K.PAD0?0:(t-K.PAD0)/B;lieBack(f,t,n%1);
        f.root.rotation.set(Math.PI/2*u,lerp(Math.PI,0,0)*0+(1-u)*Math.PI,-1.42*u);f.root.position.set(px,lerp(-ds[3],.06,u),0);if(u<1){f.root.rotation.set(Math.PI/2*u,Math.PI*(1-u),-1.42*u)}}
      else if(t<K.STAND){const u=ss(K.EDGE,K.STAND,t);const P=f.P;rest(f);f.root.rotation.set(Math.PI/2*(1-u),Math.PI*u,-1.42*(1-u));f.root.position.set(lerp(LX[3]+2.75,PR+.55,u),lerp(.06,0,u),0);P.ll.up.rotation.x=1.2*(1-u);P.rl.up.rotation.x=1.4*(1-u);P.ll.lo.rotation.x=-1.5*(1-u);P.rl.lo.rotation.x=-1.5*(1-u);P.la.up.rotation.x=-1.0*(1-u)}
      else{f.root.position.set(PR+.55,0,0);f.root.rotation.set(0,Math.PI-.5*ss(K.STAND,K.STAND+.6,t),0);if(t<K.BUB)victory(f,t);else{const P=f.P;rest(f);P.head.rotation.x=.5;P.spine.rotation.x=-.2;P.la.up.rotation.z=.5;P.ra.up.rotation.z=-.5;f.root.position.y=-.35*ss(K.BUB+.6,END,t)}}}
    // labels + % above heads (world space)
    F.forEach((f,i)=>{f.P.head.getWorldPosition(headW);const vis=f.root.visible||t<OUT[i]+1.0;const y0=Math.max(headW.y,.15);
      f.label.position.set(headW.x,y0+.5,headW.z);f.pct.position.set(headW.x,y0+.95,headW.z);const out=t>OUT[i]-.05;f.pct.userData.set(out?'OUT':pct(i,t)+'%');f.label.visible=f.pct.visible=vis&&!(out&&t>OUT[i]+1.2)});
    // camera smoothed
    const n=8,dt=.07;const acc=[0,0,0,0,0,0];let ws=0;for(let i=-n;i<=n;i++){const v=ct(Math.max(0,t+i*dt));const w=1-Math.abs(i)/(n+1);ws+=w;for(let j=0;j<6;j++)acc[j]+=v[j]*w}
    const sh=(Math.abs(t-K.SNAP-.75)<.25?.08:0)+(Math.abs(t-K.D_UP)<.2?.05:0);
    cam.position.set(acc[0]/ws+Math.sin(t*61)*sh,acc[1]/ws+Math.sin(t*47)*sh,acc[2]/ws);cam.lookAt(acc[3]/ws,acc[4]/ws,acc[5]/ws);cam.fov=x.v?52:40;cam.updateProjectionMatrix();
    key.target.position.set(acc[3]/ws,0,0);key.position.set(acc[3]/ws-6,9,8);st.flash=Math.abs(t-K.STAND)<.06?.18:0;
  }};
