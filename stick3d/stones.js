// STONES01 (2027-01-02, VIDEO 1): "WHY IS HE CARRYING STONES?" — new hero-story style (user decision 2027-01-01):
// one hero (orange headband) carries one stone at a time to a river; the crowd laughs and walks over the wooden bridge.
// A year of stones later the storm takes the bridge; his last stone completes a stepping-stone path; he crosses, turns and
// reaches back; the ones who laughed cross on his stones. Cinematic camera = pure function of time (split renders match).
import * as E from '/engine.js';
import {Stick,SCENES,rest,run,walk,laugh,knees,sad} from '/stick.js';
import {flail,burst,box} from '/mid.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
export const END=32;
// freeze 19.55-19.90 real (stone in the air) -> warped time
const FZ0=19.55,FZ1=19.9;const tw=t=>t<FZ0?t:t<FZ1?FZ0:t-(FZ1-FZ0);
const SX=k=>-4.2+k*1.05, STOP=-.02;            // stepping stones along z=0
const STONE_T=[-1,-1,-1,-1,9.0,1e9,1e9,1e9,1e9]; // appear times (warped); 0..3 exist from C2 on, see vis()
const ground=(x,z)=>{const a=Math.abs(x);let y=-2.4*(1-ss(4.7,5.7,a));if(x<-9)y+=.22*(-x-9);y+=.12*E.noise(x*.4,z*.4)*ss(5,7,a);return y};
const path=(a,t)=>{if(t<=a[0][0])return a[0].slice(1);for(let i=1;i<a.length;i++)if(t<a[i][0]){const p=a[i-1],q=a[i];const u=ss(0,1,(t-p[0])/(q[0]-p[0]));return p.slice(1).map((v,k)=>lerp(v,q[k+1],u))}return a[a.length-1].slice(1)};
const lin=(a,b,t0,t1,t)=>lerp(a,b,clamp((t-t0)/(t1-t0)));
const facing=(f,dx,dz)=>{f.root.rotation.y=Math.atan2(-dx,-dz)};
// ---- poses
function hold(f){const P=f.P;P.la.up.rotation.x=.95;P.ra.up.rotation.x=.95;P.la.lo.rotation.x=1.25;P.ra.lo.rotation.x=1.25;P.la.up.rotation.z=-.18;P.ra.up.rotation.z=.18}
function carryWalk(f,ph,k=1){walk(f,ph,.8*k);f.P.spine.rotation.x=-.32;f.P.head.rotation.x=.25;hold(f)}
function crouchPlace(f,u){const P=f.P;rest(f);P.hip.position.y=.95-.38*u;P.spine.rotation.x=-.9*u;P.head.rotation.x=.3;P.la.up.rotation.x=.9+.5*u;P.ra.up.rotation.x=.9+.5*u;P.la.lo.rotation.x=1.2-1.0*u;P.ra.lo.rotation.x=1.2-1.0*u;
  P.ll.up.rotation.x=.9*u;P.rl.up.rotation.x=.9*u;P.ll.lo.rotation.x=-1.5*u;P.rl.lo.rotation.x=-1.5*u}
function throwP(f,u){const P=f.P;rest(f);const a=u<.5?u*2:1,b=u<.5?0:(u-.5)*2;P.spine.rotation.x=.25*a-.6*b;P.la.up.rotation.x=lerp(1,2.9,a)-1.4*b;P.ra.up.rotation.x=lerp(1,2.9,a)-1.4*b;P.la.lo.rotation.x=.3;P.ra.lo.rotation.x=.3;P.rl.up.rotation.x=-.3*b;P.ll.up.rotation.x=.4*b}
function point(f,t,i=0){laugh(f,t,i);const P=f.P;P.spine.rotation.x=.12;P.ra.up.rotation.x=1.6;P.ra.lo.rotation.x=0;P.ra.up.rotation.z=.15}
function beckon(f,t,u){const P=f.P;rest(f);P.ra.up.rotation.x=lerp(0,1.55,u);P.ra.lo.rotation.x=u*(.25+.35*(.5+.5*Math.sin(t*6)));P.head.rotation.x=-.1}
function kneelReach(f,u){const P=f.P;rest(f);P.hip.position.y=.55;P.spine.rotation.x=-.9+.5*u;P.ra.up.rotation.x=1.2+.8*u;P.ra.lo.rotation.x=.2+.9*u;P.la.up.rotation.x=.6;P.la.lo.rotation.x=.9;
  P.ll.up.rotation.x=1.55;P.ll.lo.rotation.x=-1.55;P.rl.up.rotation.x=.2;P.rl.lo.rotation.x=-1.5}
function exhaust(f,t){const P=f.P;rest(f);P.hip.position.y=.5;P.spine.rotation.x=-.55;P.head.rotation.x=.5;P.ll.up.rotation.x=1.5;P.ll.lo.rotation.x=-1.55;P.rl.up.rotation.x=-.1;P.rl.lo.rotation.x=-1.6;P.rl.up.rotation.z=-.1;
  P.la.up.rotation.x=.9;P.la.lo.rotation.x=.4;P.ra.up.rotation.x=.3;P.ra.up.rotation.z=-.35;P.chest.rotation.x=.04*Math.sin(t*5)}
function watch(f,t,i){const P=f.P;rest(f);P.head.rotation.x=-.08;P.spine.rotation.x=.02*Math.sin(t*1.3+i);P.la.up.rotation.x=.15;P.ra.up.rotation.x=.1}
// hop across stones: x(t) linear, y = hop on each stone
const hopY=(x)=>{if(x<-4.7||x>4.7)return ground(x,0);const k=(x+4.2)/1.05;const fr=k-Math.floor(k);return STOP+.28*Math.sin(Math.PI*fr)};
// ---- camera shots: [t0,t1, from(p0), to(p1), look0, look1, fov]
const SHOTS=[
 [0,3.0,null,null,null,null,40],
 [3.0,5.6,[-1.2,1.0,4.4],[-1.7,.95,3.9],[-6.6,1.0,1.4],[-6.4,.95,1.3],44],
 [5.6,7.9,[-11.0,.85,3.0],[-11.1,.8,2.6],[-11.3,.95,0],[-11.3,.95,0],40],
 [7.9,10.2,[-6.6,2.0,1.5],[-6.3,1.8,1.3],[-1.2,-.1,-.4],[-1.0,-.1,-.5],44],
 [10.2,12.6,[6.4,.85,1.7],[6.1,.8,1.4],[SX(6),.6,0],[SX(6),.55,0],40],
 [12.6,15.2,[3.6,2.6,-1.2],[3.0,2.4,-1.8],[-3.6,.5,-7.9],[-3.9,.5,-8.0],48],
 [15.2,17.0,[-3.2,1.25,2.4],[-3.5,1.2,2.0],[-6.3,1.35,-1.5],[-6.4,1.3,-1.6],42],
 [17.0,19.2,[5.4,.35,.9],[5.3,.35,.8],[0,.95,0],[2.6,.85,0],34],
 [19.2,20.3,[4.75,.08,2.2],[4.65,.05,2.0],[3.95,.0,0],[3.95,.0,0],40],
 [20.3,23.5,[9.8,1.9,3.8],[9.5,1.8,3.5],[3.4,.7,0],[4.6,.9,0],44],
 [23.5,27.5,[9.6,2.1,1.5],[9.1,1.9,1.3],[-.5,.4,-.3],[.5,.4,-.3],46],
 [27.5,28.8,[5.2,1.05,3.9],[5.1,1.0,3.6],[5.0,.75,.25],[5.0,.8,.25],42],
 [28.8,32.5,[9.2,1.9,6.2],[15.5,10.5,17.5],[3.0,.6,-.4],[1.0,.0,-1.0],46]];
function camAt(T){if(T<3.0){const hx=lerp(-12.5,-5.75,T/4.55),cx=hx+2.5+.25*T;return{p:[cx,ground(cx,-.9)+.45,-.9],l:[hx,ground(hx,0)+1.35,0],fov:40,i:0}}const s=SHOTS.find(S=>T>=S[0]&&T<S[1])||SHOTS[SHOTS.length-1];const u=ss(0,1,(T-s[0])/(s[1]-s[0]))*.85+.15*((T-s[0])/(s[1]-s[0]));
  const p=s[2].map((v,k)=>lerp(v,s[3][k],u)),l=s[4].map((v,k)=>lerp(v,s[5][k],u));return{p,l,fov:s[6],i:SHOTS.indexOf(s)}}
SCENES.stones=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#070a14');sc.fog=new THREE.Fog('#0a0f1c',14,62);
  st.env(sc,{sky:'#1a2850',ground:'#0a0a0a',hot:'#ffc890',hot2:'#5a7dff',k:2});
  sc.add(E.skyDome({a:'#03040b',b:'#101a36',c:'#1c2442',h:'#1a2238',star:.08,neb:.35,band:0}));
  const clouds=E.puffs({n:36,box:[110,10,60],at:[0,22,-40],col:'#161d30',lit:'#4a5a86',size:24,op:.6,seed:7});sc.add(clouds);
  // terrain + river
  const rockM=new THREE.MeshStandardMaterial({color:'#2c2f38',roughness:.95});
  sc.add(E.terrain({size:120,seg:240,f:ground,m:rockM}));
  const wg=new THREE.PlaneGeometry(11.6,90,60,200);wg.rotateX(-Math.PI/2);const w0=wg.attributes.position.array.slice();
  const water=new THREE.Mesh(wg,new THREE.MeshStandardMaterial({color:'#0a1522',roughness:.5,metalness:.15,emissive:'#02060c',transparent:true,opacity:.93}));sc.add(water);
  const WY=t=>-.62+.3*ss(12.8,16.5,t);
  // stones
  const stM=new THREE.MeshStandardMaterial({color:'#5e5a55',roughness:.85});
  const ST=[...Array(9)].map((_,k)=>{const b=E.boulder(.5,stM,k+3,3);b.scale.set(1,.52,.9);b.position.set(SX(k),-.3,.04*((k*37)%5-2));b.rotation.y=k*1.3;sc.add(b);return b});
  const carried=E.boulder(.3,stM,41,3);carried.scale.set(1,.8,.9);sc.add(carried);
  // bridge upstream (z=-9)
  const wood=new THREE.MeshStandardMaterial({color:'#5a3e26',roughness:.9});const BZ=-9;
  const PL=[...Array(14)].map((_,i)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(.9,.1,1.5),wood);m.castShadow=m.receiveShadow=true;sc.add(m);return{m,x:-6.5+i*1.0,s:[(i*7%5-2)*.5,(i*3%4-1.5)*.6],d:.1*((i*5)%7)}});
  const POSTS=[-5,-2,1,4,6.5].flatMap(px=>[-.8,.8].map(dz=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.08,.1,2.6,8),wood);m.position.set(px,-.6,BZ+dz);m.castShadow=true;sc.add(m);return m}));
  const rails=[-.8,.8].map(dz=>{const m=new THREE.Mesh(new THREE.BoxGeometry(13,.07,.07),wood);m.position.set(0,1.05,BZ+dz);sc.add(m);return m});
  const BRK=14.0;
  // far bank: hut with warm window + lantern (the one warm accent)
  const hut=new THREE.Group();hut.add(box(3.2,2.2,2.6,'#1c1a1a',{y:1.1}));const roof=new THREE.Mesh(new THREE.ConeGeometry(2.5,1.4,4),new THREE.MeshStandardMaterial({color:'#2a1e18',roughness:.9}));roof.position.y=2.9;roof.rotation.y=Math.PI/4;hut.add(roof);
  hut.add(box(.7,.6,.05,'#ffb060',{e:4,x:-.6,y:1.3,z:1.31,sh:false}));hut.add(box(.7,1.3,.05,'#ff9a40',{e:2.5,x:.7,y:.65,z:1.31,sh:false}));hut.position.set(12.5,ground(12.5,-2.5),-2.5);hut.rotation.y=-.5;sc.add(hut);
  const hutL=new THREE.PointLight('#ff9a48',26,16,1.8);hutL.position.set(11.6,1.6,-.9);sc.add(hutL);
  const post=box(.12,2.2,.12,'#333',{x:6.6,y:1.1,z:-1.1});sc.add(post);const lamp=box(.3,.35,.3,'#ffb060',{e:6,x:6.6,y:2.25,z:-1.1,sh:false});sc.add(lamp);
  const lampL=new THREE.PointLight('#ffa050',9,10,1.8);lampL.position.set(6.6,2.2,-1.1);sc.add(lampL);
  // lights
  const key=new THREE.DirectionalLight('#c8d4ff',1.5);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:.5,far:60});sc.add(key);sc.add(key.target);
  sc.add(new THREE.HemisphereLight('#5a6a9a','#0c0c0c',.55));const back=new THREE.DirectionalLight('#5a7dff',1.1);back.position.set(-6,6,-10);sc.add(back);
  const flashL=new THREE.DirectionalLight('#e8f0ff',0);flashL.position.set(-10,20,-14);sc.add(flashL);
  const heroL=new THREE.PointLight('#ff8a40',0,5,2);sc.add(heroL);
  const rain=E.sparks({n:1800,box:[26,18,26],at:[0,7,0],col:'#a8c0ff',size:.03,vel:[-1.5,-15,0],turb:.1,seed:9,op:.55});sc.add(rain);
  const BOLTS=[[-12,32,-34,-9,-3,-36,12.7],[14,30,-30,10,-3,-32,14.0],[-4,32,-38,-5,-3,-40,19.92]].map(([a,b,c,d,e,f,t0],i)=>{const o=E.bolt(V3(a,b,c),V3(d,e,f),{r:.2,seed:i+5,branch:4});o.userData.t0=t0;sc.add(o);return o});
  const SPL=[[5.1,SX(0)],[9.0,SX(3)],[11.2,SX(7)],[20.05,SX(8)]].map(([t0,px],i)=>{const o=burst([px,-.5,0],'#bcd8ff',t0,{n:220,sp:3.2,seed:60+i,life:1.1});sc.add(o);return o});
  // figures: hero + 7 crowd (no labels)
  const H=Stick('','#ff8a2a');H.label.visible=false;H.acc.emissiveIntensity=2.2;sc.add(H.root);
  const CR=[...Array(7)].map((_,i)=>{const f=Stick('','#ffffff');f.label.visible=false;f.acc.color.set('#8a8f99');f.acc.emissive.set('#000');f.acc.emissiveIntensity=0;sc.add(f.root);return f});
  // crowd home spots on bank A
  const HOME=[[-7.4,2.6],[-8.2,3.4],[-6.8,3.9],[-7.9,4.6],[-9.0,2.9],[-6.4,2.5],[-8.8,4.0]];
  const EDGE=[[-6.2,-1.6],[-6.6,-.6],[-6.1,.5],[-6.8,1.3],[-7.3,-1.1],[-7.2,.2],[-5.9,1.8]];
  return T=>{const t=tw(T);const C=camAt(T);
    cam.position.set(...C.p);cam.lookAt(...C.l);cam.fov=x.v?C.fov*1.55:C.fov;cam.updateProjectionMatrix();
    // water
    const wy=WY(t),a=wg.attributes.position.array,rough=1+2.2*ss(12.8,15,t);
    for(let i=0;i<a.length;i+=3){const X=w0[i],Z=w0[i+2];a[i+1]=w0[i+1]+.05*rough*(Math.sin(Z*1.3-t*3.2+X*.7)+.6*Math.sin(Z*.55-t*2.1-X*1.3))}
    wg.attributes.position.needsUpdate=true;if(((T*30)|0)%2==0)wg.computeVertexNormals();water.position.y=wy;
    // stones visible: 0..2 from shot C2 (t>=7.9), 3 at 9.0, 4..6 from C3, 7 at 11.2, 8 at 20.05 (lands)
    ST.forEach((b,k)=>{let v=false;if(k<=2)v=t>=7.9;else if(k==3)v=t>=9.0;else if(k<=6)v=t>=10.2;else if(k==7)v=t>=11.2;else v=t>=20.05-(FZ1-FZ0);b.visible=v});
    if(T<5.6){ST.forEach(b=>b.visible=false)}
    // lightning
    let fl=0;for(const B of BOLTS){const u=T-B.userData.t0;B.visible=u>0&&u<.22&&((u*40|0)%3!=1);if(u>0&&u<.5)fl=Math.max(fl,(1-u/.5)**2);B.userData.set(u>0?1:0)}
    flashL.intensity=fl*6;st.flash=fl*.35;
    rain.material.uniforms.op.value=T<5.6?.18:T<12.6?.5:.75;
    // bridge
    PL.forEach((p,i)=>{const u=t-BRK-p.d;if(u<0){p.m.position.set(p.x,.42,BZ);p.m.rotation.set(0,0,0)}else{p.m.position.set(p.x+u*.3,.42-2.6*u*u+(u>.45?2.6*u*u-2.6*.2+.0:0),BZ+u*3.2);if(u>.45)p.m.position.y=wy+.02+.05*Math.sin(u*5+i);p.m.rotation.set(p.s[0]*u,i*.3*Math.min(u,1),p.s[1]*u)}p.m.visible=u<1.8});
    POSTS.forEach((m,i)=>{const u=t-BRK-.05*i;m.rotation.z=u>0?Math.min(1.2,u*1.5)*(i%2?1:-1):0});rails.forEach((m,i)=>{const u=t-BRK;m.position.set(u>0?u*.5:0,u>0?1.05-3*u*u:1.05,BZ+(i?.8:-.8)+(u>0?u*2.5:0));m.rotation.z=u>0?u*.6:0;m.visible=u<1.5});
    // ---------------- hero ----------------
    const f=H;rest(f);f.root.rotation.set(0,0,0);let hx=0,hz=0,hy=0;carried.visible=false;let hasStone=false;
    if(t<5.6){const xx=lin(-12.5,-5.75,0,4.55,t);hx=xx;hy=ground(xx,0);facing(f,1,0);
      if(t<4.55){carryWalk(f,t*5.2);hasStone=true}
      else{const u=clamp((t-4.55)/.5);throwP(f,u);if(u<.55)hasStone=true;else{carried.visible=t<5.1;const v=clamp((t-4.82)/.28);carried.position.set(lerp(-5.2,SX(0),v),lerp(1.5,-.5,v)+1.0*Math.sin(Math.PI*v),0)}}}
    else if(t<7.9){hx=-11.4;hz=0;hy=ground(hx,0);facing(f,1,.15);
      if(t<6.2){carryWalk(f,t*4.2,.8);hasStone=true;hx=lin(-12.0,-11.4,5.6,6.2,t)}
      else if(t<7.05){exhaust(f,T);carried.visible=true;carried.position.set(hx+.5,hy+.22,0.05)}
      else{const u=clamp((t-7.05)/.6);crouchPlace(f,1-u);if(u>.35)hasStone=true;else{carried.visible=true;carried.position.set(hx+.5,hy+.22,.05)}}}
    else if(t<10.2){hx=SX(2);hy=STOP;facing(f,1,0);const u=ss(8.1,8.85,t)*(1-ss(9.4,10.0,t));crouchPlace(f,u);
      if(t<9.0){carried.visible=true;const v=ss(8.1,9.0,t);carried.position.set(lerp(SX(2)+.35,SX(3),v),lerp(1.25,-.2,v),0)}}
    else if(t<12.6){hx=SX(6);hy=STOP;facing(f,1,0);const u=ss(10.4,11.05,t)*(1-ss(11.6,12.2,t));crouchPlace(f,u);
      if(t<11.2){carried.visible=true;const v=ss(10.4,11.2,t);carried.position.set(lerp(SX(6)+.35,SX(7),v),lerp(1.25,-.2,v),0)}}
    else if(t<17.0){f.root.visible=false}
    else if(t<19.0){hx=lin(SX(3),SX(7),17.0,19.0,t);hy=hopY(hx);facing(f,1,0);carryWalk(f,t*6.5);hasStone=true}
    else if(t<19.55){hx=SX(7);hy=STOP;facing(f,1,0);crouchPlace(f,ss(19.0,19.5,t));carried.visible=true;carried.position.set(SX(7)+.45,lerp(1.2,.6,ss(19.0,19.5,t)),0)}
    else if(t<20.0){hx=SX(7);hy=STOP;facing(f,1,0);crouchPlace(f,1-ss(19.7,20.0,t));const v=clamp((t-19.55)/.15);carried.visible=t<19.7;carried.position.set(lerp(SX(7)+.45,SX(8),v),lerp(.6,-.2,v),0)}
    else if(t<21.5){hx=lin(SX(7),6.3,20.15,21.45,t);hy=hopY(hx);facing(f,1,0);if(t<20.15)rest(f);else walk(f,t*7)}
    else{hx=6.3;hy=ground(6.3,0);f.root.rotation.y=lerp(-Math.PI/2,Math.PI/2,ss(21.5,22.1,t));
      if(T<26.0)beckon(f,T,ss(22.2,22.7,t));else{hx=lin(6.3,5.75,26.0,26.5,T);hy=ground(hx,0);kneelReach(f,ss(27.75,28.5,T))}}
    f.root.position.set(hx,hy,hz);f.root.visible=!(T>=12.6&&T<17.0);
    if(hasStone){carried.visible=true;const p=V3(0,1.02,-.42);f.root.updateMatrixWorld(true);p.applyMatrix4(f.root.matrixWorld);carried.position.copy(p)}
    heroL.position.set(hx+.4,hy+1.8,1.2);heroL.intensity=T>=12.6&&T<17?0:2.2;
    // ---------------- crowd ----------------
    CR.forEach((c,i)=>{rest(c);c.root.rotation.set(0,0,0);c.root.visible=true;let cx,cz,cy;
      if(T<7.9){[cx,cz]=HOME[i];cy=ground(cx,cz);facing(c,-5.5-cx+.5,-cz);if(i%3==0)point(c,T,i);else laugh(c,T,i*.7)}
      else if(T<12.6){// crossing the bridge / laughing on bank A
        if(i<4){const xx=lin(-7.5-i*1.3,7.5-i*1.3,7.9+i*.2,12.6+i*.2,T);cx=xx;cz=BZ+(i%2?.35:-.35);cy=Math.abs(xx)<6.5?.47:ground(xx,cz);facing(c,1,0);walk(c,T*6+i);if(i==1&&T>8.6){point(c,T,i);facing(c,.3,1)}}
        else{[cx,cz]=HOME[i];cy=ground(cx,cz);facing(c,1,-.3);laugh(c,T,i)}}
      else if(T<17.0){// storm: crowd at bank A near the bridge; bridge breaks, they back off and panic
        const sx=-5.7-(i%3)*.75,sz=-8.2+(i/3|0)*1.0+(i%2)*.3;cx=sx-(T>BRK?ss(BRK,BRK+.8,T)*.9:0);cz=sz;cy=ground(cx,cz);facing(c,1,-.4);if(T>BRK+.05)flail(c,T+i);else watch(c,T,i);
        if(T>=15.2){[cx,cz]=EDGE[i];cy=ground(cx,cz);facing(c,1,0);flail(c,T*.8+i);if(i%2)sad(c,1)}}
      else if(T<23.6+i*.75){[cx,cz]=EDGE[i];cy=ground(cx,cz);facing(c,1,-cz*.2);watch(c,T,i);if(T>20.1&&T<21.4)c.P.head.rotation.x=-.2}
      else{// cross one by one
        const t0=23.6+i*.75,k=T-t0;const sx=EDGE[i][0];const zz=lerp(EDGE[i][1],0,ss(0,.6,k));
        if(i==6){// the one who pointed first: last to cross, pulled up by the hero
          cx=lin(-5.8,SX(8),t0+.5,27.7,T);if(T<t0+.5)cx=lin(sx,-5.8,t0,t0+.5,T);cz=zz;cy=hopY(cx);facing(c,1,0);walk(c,T*6);
          if(T>=27.7){const u=ss(27.9,28.6,T);cx=lerp(SX(8),5.3,u);cz=lerp(0,.5,ss(27.7,27.95,T));cy=lerp(STOP,ground(5.3,0),u)+.25*Math.sin(Math.PI*u);facing(c,1,-.2);c.P.ra.up.rotation.x=2.2-1.2*u;c.P.ra.lo.rotation.x=.3;if(T>28.6){cx=lin(5.3,7.2,28.6,29.6,T);cy=ground(cx,0);walk(c,T*6)}}}
        else{cx=lin(sx,8.2+(i%3)*.8,t0,t0+4.2,T);cz=lerp(zz,-.7-(i%3)*.7,ss(3.2,4.2,k));cy=hopY(cx);if(cx>4.7)cy=ground(cx,cz);facing(c,1,0);if(k<4.2)walk(c,T*6+i);else{watch(c,T,i);facing(c,-1,-cz*.3)}}}
      c.root.position.set(cx,cy,cz)});
    key.position.set(C.l[0]+5,12,C.l[2]+9);key.target.position.set(C.l[0],0,C.l[2]);
    hutL.intensity=lerp(20,34,ss(28.8,31,T));}};
