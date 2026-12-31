// MIDNIGHT01 "Who Reaches Midnight?" (2026-12-31): 4 climb a clock tower at the SAME TIME, countdown to 2027.
// Money (elevator, umbrella, rocket snaps the cable), Talent (leaps, shows off, wind takes him), Madness (icicle, kicks a stone, grabs the bell, bell flings him),
// NEW character Consistency (cyan): one hold per beat, never faster, never stops -> on top exactly at 00:00.
import * as E from '/engine.js';
import {Stick,SCENES,run,rest,victory,fall} from '/stick.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
const B=60/128, MID=30, HC=30;            // beat, midnight time, climb height (m) for 100%
export const LX=[-1.65,-.55,.55,1.65];
const NAMES=[['MONEY','#38e07a'],['TALENT','#ffcc22'],['MADNESS','#ff2a3a'],['CONSISTENCY','#29e0ff']];
const T_ICE=4.0, T_ROCK=7.6, T_KICK=12.2, T_WIND=17.4, T_BELL=MID;
// ---------- progress (0..1 of HC) per character; exported logic mirrored in mid_ov.py via mid_data.json ----------
// Consistency: one hold per beat, pause 2 beats when the stone hits (hangs by one hand)
const CS=(()=>{const a=[];let k=0;for(let b=0;b*B<MID+.001;b++){const t=b*B;const paused=t>=T_KICK+.3&&t<T_KICK+1.3;a.push([t,k]);if(!paused)k++}return a})();
const CN=CS[CS.length-1][1];
function pCons(t){if(t>=MID)return 1;const b=Math.floor(t/B),f=t/B-b;const k0=CS[Math.min(b,CS.length-1)][1],k1=CS[Math.min(b+1,CS.length-1)][1];return (k0+(k1-k0)*ss(0,.55,f))/CN}
function pMoney(t){return t<T_ROCK+.25?.44*ss(0,T_ROCK+.25,t):.44}
function pTalent(t){ // leaps every ~0.94 s
  if(t>14)return .8; const n=t/(2*B), k=Math.floor(n), f=n-k; return Math.min(.8,(k+ss(.15,.6,f))*(.8/(14/(2*B))))}
function pMad(t){
  if(t<T_ICE)return Math.max(0,.21*ss(0,T_ICE,t)+.02*Math.sin(t*9));
  if(t<T_ICE+.6)return lerp(.21,.08,ss(T_ICE,T_ICE+.6,t));
  if(t<16)return lerp(.08,.58,ss(T_ICE+.8,16,t))+.015*Math.sin(t*7);
  if(t<T_WIND+1.6)return .58;
  if(t<27.5)return lerp(.58,.95,ss(T_WIND+1.6,27.5,t))+.01*Math.sin(t*8);
  return .95}
export function P(t){return [pMoney(t),pTalent(t),pMad(t),pCons(t)]}
// alive / out times
const OUT=[T_ROCK+.35,T_WIND+.35,MID+.25,1e9];
// ---------- helpers ----------
export function box(w,h,d,c,{e=0,x=0,y=0,z=0,sh=true,r=.85}={}){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),e?new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(e)}):new THREE.MeshStandardMaterial({color:c,roughness:r}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=sh;return m}
export function climb(f,ph,k=1){const P=f.P;rest(f);const s=Math.sin(ph),c=Math.cos(ph);
  P.spine.rotation.x=.12;P.head.rotation.x=-.35;P.hip.position.y=.95+.05*c;
  P.la.up.rotation.x=2.55+.35*s*k;P.la.lo.rotation.x=.35+.25*Math.max(0,-s)*k;P.ra.up.rotation.x=2.55-.35*s*k;P.ra.lo.rotation.x=.35+.25*Math.max(0,s)*k;
  P.la.up.rotation.z=.25;P.ra.up.rotation.z=-.25;
  P.ll.up.rotation.x=.75+.45*s*k;P.ll.lo.rotation.x=-1.3;P.rl.up.rotation.x=.75-.45*s*k;P.rl.lo.rotation.x=-1.3;P.ll.up.rotation.z=.1;P.rl.up.rotation.z=-.1}
function hang1(f,t){const P=f.P;rest(f);P.la.up.rotation.x=3.0;P.la.up.rotation.z=.1;P.ra.up.rotation.x=.4+.3*Math.sin(t*9);P.ra.up.rotation.z=-.5;
  P.ll.up.rotation.x=.2+.25*Math.sin(t*8);P.rl.up.rotation.x=-.1-.25*Math.sin(t*8);P.ll.lo.rotation.x=-.3;P.rl.lo.rotation.x=-.4;P.spine.rotation.z=.12*Math.sin(t*6)}
function hug(f){const P=f.P;rest(f);P.spine.rotation.x=.2;P.head.rotation.x=.3;P.la.up.rotation.x=2.4;P.ra.up.rotation.x=2.4;P.la.up.rotation.z=.6;P.ra.up.rotation.z=-.6;P.la.lo.rotation.x=.9;P.ra.lo.rotation.x=.9;
  P.ll.up.rotation.x=.6;P.ll.lo.rotation.x=-1.1;P.rl.up.rotation.x=.9;P.rl.lo.rotation.x=-1.4}
function count(f,t){const P=f.P;rest(f);const u=.5+.5*Math.sin(t*14);P.la.up.rotation.x=.7;P.la.lo.rotation.x=1.5;P.ra.up.rotation.x=.6+.15*u;P.ra.lo.rotation.x=1.3+.3*u;P.head.rotation.x=.45}
export function flail(f,t){const P=f.P;rest(f);P.la.up.rotation.x=2.6+.8*Math.sin(t*19);P.ra.up.rotation.x=2.6+.8*Math.sin(t*19+2);P.la.up.rotation.z=.7;P.ra.up.rotation.z=-.7;
  P.ll.up.rotation.x=.7*Math.sin(t*17);P.rl.up.rotation.x=-.7*Math.sin(t*17);P.ll.lo.rotation.x=-.8;P.rl.lo.rotation.x=-.8}
export function pctSprite(col){const cv=document.createElement('canvas');cv.width=512;cv.height=160;const x=cv.getContext('2d');const tx=new THREE.CanvasTexture(cv);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tx,depthTest:false,fog:false}));sp.scale.set(1.5,.47,1);sp.renderOrder=11;let last='';
  sp.userData.set=(s,num)=>{if(s===last)return;last=s;x.clearRect(0,0,512,160);x.font='bold 112px Anton, Impact, sans-serif';x.textAlign='center';x.textBaseline='middle';
    x.lineWidth=16;x.strokeStyle='rgba(0,0,0,.9)';x.strokeText(s,256,84);x.fillStyle=col;x.fillText(s,256,84);tx.needsUpdate=true};return sp}
function clockFace(){const cv=document.createElement('canvas');cv.width=cv.height=1024;const x=cv.getContext('2d');const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;let last=-1;
  const draw=(sec)=>{const s=Math.round(sec*10)/10;if(s===last)return;last=s;x.fillStyle='#f3ead2';x.beginPath();x.arc(512,512,500,0,7);x.fill();x.lineWidth=40;x.strokeStyle='#2a2018';x.stroke();
    x.fillStyle='#2a2018';x.font='bold 120px Anton, serif';x.textAlign='center';x.textBaseline='middle';
    ['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI'].forEach((r,i)=>{const a=i/12*Math.PI*2;x.save();x.translate(512+Math.sin(a)*385,512-Math.cos(a)*385);x.font='bold 92px serif';x.fillText(r,0,0);x.restore()});
    for(let i=0;i<60;i++){const a=i/60*Math.PI*2;x.lineWidth=i%5?6:14;x.beginPath();x.moveTo(512+Math.sin(a)*455,512-Math.cos(a)*455);x.lineTo(512+Math.sin(a)*(i%5?430:410),512-Math.cos(a)*(i%5?430:410));x.stroke()}
    const left=Math.max(0,MID-sec);const secA=-(left)/60*Math.PI*2, minA=-(left/60)/60*Math.PI*2, hrA=-(left/3600)/12*Math.PI*2;
    const hand=(a,l,w,c)=>{x.save();x.translate(512,512);x.rotate(a);x.fillStyle=c;x.beginPath();x.moveTo(-w/2,40);x.lineTo(-w/4,-l);x.lineTo(w/4,-l);x.lineTo(w/2,40);x.fill();x.restore()};
    hand(hrA,250,44,'#1a1410');hand(minA,370,30,'#1a1410');hand(secA,420,10,'#c81e1e');x.fillStyle='#c81e1e';x.beginPath();x.arc(512,512,26,0,7);x.fill();tx.needsUpdate=true};
  draw(0);const m=new THREE.Mesh(new THREE.CircleGeometry(2.3,64),new THREE.MeshStandardMaterial({map:tx,emissiveMap:tx,emissive:'#fff4d8',emissiveIntensity:.3,roughness:.6}));m.userData.draw=draw;return m}
// fireworks burst
export function burst(at,col,t0,{n=260,sp=7,seed=1,life=2.2}={}){const R=rng(seed);const p=new Float32Array(n*3),v=[];for(let i=0;i<n;i++){const u=R()*2-1,a=R()*Math.PI*2,r=Math.sqrt(1-u*u),s=sp*(.75+.3*R());v.push([r*Math.cos(a)*s,u*s,r*Math.sin(a)*s*.4])}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));const m=new THREE.PointsMaterial({color:new THREE.Color(col).multiplyScalar(5),size:.14,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false});
  const o=new THREE.Points(g,m);o.frustumCulled=false;o.userData.tick=t=>{const u=t-t0;o.visible=u>0&&u<life;if(!o.visible)return;const d=(1-Math.exp(-u*2.2))/2.2;for(let i=0;i<n;i++){p[i*3]=at[0]+v[i][0]*d;p[i*3+1]=at[1]+v[i][1]*d-1.6*u*u;p[i*3+2]=at[2]+v[i][2]*d}g.attributes.position.needsUpdate=true;m.opacity=Math.max(0,1-u/life)*(.7+.3*Math.sin(u*40+seed))};return o}
// ---------- the scene ----------
SCENES.midnight=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#040611');sc.fog=new THREE.Fog('#060a1c',22,90);
  st.env(sc,{sky:'#101a40',ground:'#0a0a0a',hot:'#ffd0a0',hot2:'#5a7dff',k:2.4});
  const sky=E.skyDome({a:'#02030c',b:'#14204e',c:'#3a1a6e',h:'#1a1830',star:1,neb:.7,band:.4});sc.add(sky);
  // tower wall (front face at z=0)
  const stone=new THREE.MeshStandardMaterial({color:'#3a3d48',roughness:.9}),stone2=new THREE.MeshStandardMaterial({color:'#2c2f39',roughness:.9});
  const G=new THREE.Group();sc.add(G);G.add(box(6.2,HC+8,2,'#343743',{y:(HC+8)/2-1.5,z:-1}));
  const R=rng(11);
  for(let y=-1;y<HC+7;y+=.55){const off=(Math.round(y/.55)%2)*.35;for(let xx=-3.1+off;xx<3.1;xx+=.7){if(R()<.45){const b=new THREE.Mesh(new THREE.BoxGeometry(.66,.5,.06),R()<.5?stone:stone2);b.position.set(xx+.35,y+.27,.03);b.receiveShadow=true;G.add(b)}}}
  for(let y=3;y<HC;y+=6)G.add(box(6.6,.25,.5,'#4a4d58',{y,z:.2}));                       // ledges
  G.add(box(6.8,.4,1.4,'#4a4d58',{y:HC+.0,z:.3}));                                          // top ledge (finish)
  for(const s of[-1,1])G.add(box(.5,HC+9,.7,'#2a2c35',{x:s*3.35,y:(HC+9)/2-1.5,z:.1}));      // pillars
  // handholds per lane
  NAMES.forEach(([n,c],i)=>{for(let y=.9;y<HC;y+=.9){const h=box(.16,.08,.14,c,{e:.0,x:LX[i]+(((y/.6)|0)%2?.13:-.13),y,z:.07,sh:false});h.material=new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.12,roughness:.6});G.add(h)}});
  // windows (warm lights) on the side pillars + lamps
  for(let y=2;y<HC+5;y+=4.5)for(const s of[-1,1]){G.add(box(.35,.7,.05,'#ffcf7a',{e:2.4,x:s*3.35,y,z:.47,sh:false}))}
  // clock + bell on top
  const clock=clockFace();clock.position.set(0,HC+4.2,.3);sc.add(clock);const rim=new THREE.Mesh(new THREE.TorusGeometry(2.35,.14,12,64),new THREE.MeshStandardMaterial({color:'#b08a3a',metalness:.8,roughness:.35}));rim.position.copy(clock.position);sc.add(rim);
  const bellPiv=new THREE.Group();bellPiv.position.set(1.35,HC+2.1,.75);sc.add(bellPiv);
  const bg=new THREE.LatheGeometry([[.05,0],[.25,-.05],[.33,-.35],[.42,-.7],[.58,-.92],[.6,-1.0]].map(([a,b])=>new THREE.Vector2(a,b)),32);
  const bell=new THREE.Mesh(bg,new THREE.MeshStandardMaterial({color:'#d8a838',metalness:.9,roughness:.3,side:2}));bell.castShadow=true;bellPiv.add(bell);
  G.add(box(2.2,.18,.18,'#2a2018',{x:1.35,y:HC+2.15,z:.75}));for(const s of[-1,1])G.add(box(.16,2.1,.16,'#2a2018',{x:1.35+s*1.05,y:HC+1.1,z:.75}));
  const rope=box(.03,1.6,.03,'#c8b080',{y:-1.8});bellPiv.add(rope);
  // city below
  const city=new THREE.Group();sc.add(city);city.add(box(200,.2,200,'#0a0c12',{y:-1.6,z:-40,sh:false}));
  for(let i=0;i<160;i++){const w=2+R()*4,h=3+R()*18,xx=(R()-.5)*120,zz=-12-R()*80;if(Math.abs(xx)<5&&zz>-20)continue;const b=box(w,h,w,'#0e1018',{x:xx,y:h/2-1.5,z:zz,sh:false});city.add(b);
    for(let k=0;k<4;k++)if(R()<.6)city.add(box(.5,.5,.05,R()<.7?'#ffc070':'#9ec7ff',{e:1.5+R()*2,x:xx+(R()-.5)*w*.8,y:R()*h,z:zz+w/2+.03,sh:false}))}
  // lights
  const key=new THREE.DirectionalLight('#cfdcff',1.6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-8,right:8,top:10,bottom:-10,near:.5,far:60});sc.add(key);sc.add(key.target);
  sc.add(new THREE.HemisphereLight('#7a8ac0','#151515',.55));const warm=new THREE.PointLight('#ffb060',30,14,2);sc.add(warm);const fwL=new THREE.PointLight('#ffffff',0,60,1.5);fwL.position.set(0,HC+8,8);sc.add(fwL);
  // snow
  const snow=E.sparks({n:900,box:[16,16,10],at:[0,10,3],col:'#dfe8ff',size:.035,vel:[0,-1.6,0],turb:.25,seed:3,op:.7});sc.add(snow);
  const gust=E.sparks({n:700,box:[24,14,6],at:[0,20,3],col:'#e8f0ff',size:.05,vel:[-26,-1,0],turb:.1,seed:8,op:0});sc.add(gust);
  // figures
  const F=NAMES.map(([n,c],i)=>{const f=Stick(n,c);f.label.scale.set(1.5,.375,1);f.label.position.y=2.3;sc.add(f.root);const p=pctSprite(c);p.position.y=2.75;f.root.add(p);f.pct=p;return f});
  // Money: elevator platform + cable + umbrella + cash
  const plat=new THREE.Group();sc.add(plat);plat.add(box(1.1,.12,.9,'#d8b040',{y:-.06}));const gm=new THREE.MeshStandardMaterial({color:'#e8c050',metalness:.9,roughness:.3});
  for(const s of[-1,1])plat.add(Object.assign(box(.05,1.6,.05,'#d8b040',{x:s*.52,y:.8}),{material:gm}));plat.add(Object.assign(box(1.1,.05,.05,'#d8b040',{y:1.6}),{material:gm}));
  const sign=box(.5,.22,.02,'#38e07a',{e:2.5,y:1.45,z:.47,sh:false});plat.add(sign);
  const cable=box(.03,40,.03,'#aaa',{y:21.6,sh:false});plat.add(cable);
  const umb=new THREE.Group();const cone=new THREE.Mesh(new THREE.ConeGeometry(.6,.35,16,1,true),new THREE.MeshStandardMaterial({color:'#38e07a',side:2,roughness:.5}));cone.position.y=.75;umb.add(cone);umb.add(box(.02,.8,.02,'#333',{y:.35}));F[0].P.ra.lo.add(umb);umb.position.y=-.3;umb.rotation.x=Math.PI;umb.visible=false;
  // rocket (from the street up Money's lane)
  const rocket=new THREE.Group();rocket.add(box(.08,.4,.08,'#ff4040'));const flame=box(.06,.25,.06,'#ffb040',{e:6,y:-.3,sh:false});rocket.add(flame);sc.add(rocket);
  const rtrail=E.sparks({n:200,box:[.3,2.2,.3],at:[0,0,0],col:'#ffa040',size:.06,vel:[0,-4,0],turb:.05,seed:5});sc.add(rtrail);
  // icicles: one per lane falling from the top ledge
  const ic=LX.map((lx,i)=>{const m=new THREE.Mesh(new THREE.ConeGeometry(.12,.7,8),new THREE.MeshStandardMaterial({color:'#bfe6ff',roughness:.1,metalness:.1,emissive:'#4a8aff',emissiveIntensity:.4}));m.rotation.x=Math.PI;sc.add(m);return m});
  const stoneK=box(.38,.3,.3,'#5a5650',{});sc.add(stoneK);
  const bursts=[[-2.6,HC+8.5,1.5,'#ff4a4a'],[2.8,HC+9.5,1,'#ffd040'],[0,HC+10.5,0,'#29e0ff'],[-3.5,HC+6,2,'#c060ff'],[3.6,HC+6.5,2,'#40ff90'],[-1.2,HC+9,2.5,'#ffffff'],[1.6,HC+7.5,3,'#ff70c0'],[-2.2,HC+10,1,'#ffd040']]
    .map(([a,b,c,col],i)=>{const o=burst([a,b,c],col,MID+.05+i*.42,{seed:i+1,sp:5+i%3});sc.add(o);return o});
  const sparksHit=burst([LX[0],0,0.4],'#ffb040',T_ROCK,{n:160,sp:5,seed:9,life:1});sc.add(sparksHit);
  const yOf=(i,t)=>P(t)[i]*HC;
  const H=t=>{ // world height of each figure root (feet), with falls
    const p=P(t);return p.map((v,i)=>{let y=v*HC;if(t>OUT[i]){const u=t-OUT[i];y=yOf(i,OUT[i])-4.9*u*u-1.5*u}return y})};
  const camAt=t=>{const ys=H(t);let lo=1e9,hi=-1e9;ys.forEach((y,i)=>{if(t<OUT[i]+.25){lo=Math.min(lo,y);hi=Math.max(hi,y)}});return [lo,hi]};
  return t=>{
    const ys=H(t),p=P(t);
    // camera: frame all climbers still in the race, smoothed
    let lo=0,hi=0,nn=0;for(let k=-6;k<=6;k++){const [a,b]=camAt(Math.max(0,t+k*.09));lo+=a;hi+=b;nn++}lo/=nn;hi/=nn;
    let span=Math.min(12,Math.max(8.3,hi-lo+4.2)), cy=(lo+hi)/2+1.5;
    if(t>MID-1.5){const u=ss(MID-1.5,MID+1.2,t);cy=lerp(cy,HC+4.6,u);span=lerp(span,12.5,u)}
    const fov=50;cam.fov=fov;const dist=span/(2*Math.tan(fov*Math.PI/360));
    cam.position.set(.1+.2*Math.sin(t*.5),cy-1.8,dist);cam.lookAt(0,cy+.6,0);cam.updateProjectionMatrix();
    key.position.set(5,cy+8,10);key.target.position.set(0,cy,0);warm.position.set(-2,cy+1,3);
    snow.position.set(0,cy-10,0);gust.position.set(0,cy-20,0);
    gust.material.uniforms.op.value=ss(T_WIND-.3,T_WIND,t)*(1-ss(T_WIND+1.3,T_WIND+1.9,t));
    // clock
    clock.userData.draw(Math.min(t,MID));
    // ---- Money
    {const f=F[0];const y=ys[0];plat.position.set(LX[0],y,.6);f.root.position.set(LX[0],y,.6);f.root.rotation.set(0,Math.PI,0);
      if(t<T_ROCK+.35){count(f,t);if(t>T_ICE-.5&&t<T_ICE+1.3){umb.visible=true;f.P.ra.up.rotation.x=2.7;f.P.ra.lo.rotation.x=.2}else umb.visible=false}
      else{umb.visible=false;flail(f,t);f.root.rotation.z=(t-T_ROCK)*2;plat.rotation.z=(t-T_ROCK)*1.2}
      cable.visible=t<T_ROCK+.05;
      const ru=(t-(T_ROCK-1.1))/1.1;rocket.visible=ru>0&&ru<1;rtrail.visible=rocket.visible;if(rocket.visible){const ry=lerp(cy-9,yOf(0,T_ROCK)+1.6,ru);rocket.position.set(LX[0]-.3,ry,.9);rtrail.position.set(LX[0]-.3,ry-1.2,.9)}
      sparksHit.userData.tick=sparksHit.userData.tick;sparksHit.position.set(0,yOf(0,T_ROCK)+1.6,0)}
    // ---- Talent
    {const f=F[1];const y=ys[1];f.root.position.set(LX[1],y,.42);f.root.rotation.set(0,0,0);
      if(t<14){const n=t/(2*B),fr=n-Math.floor(n);climb(f,fr*Math.PI*2,1.4);f.root.position.z=.42+.25*Math.sin(Math.PI*ss(.15,.6,fr))}
      else if(t<T_WIND){f.root.position.set(LX[1],HC*.8+.0,.62);f.root.rotation.y=Math.PI;const u=t-14;if(u<1.6){victory(f,t)}else{victory(f,t);f.P.hip.position.y=.95+.25*Math.abs(Math.sin(u*7))}
        if(t>T_WIND-.55){f.root.rotation.x=-(t-(T_WIND-.55))*9;f.root.position.y=HC*.8+.9*Math.sin(Math.PI*clamp((t-(T_WIND-.55))/.9))}}
      else{const u=t-T_WIND;flail(f,t);f.root.position.set(LX[1]-u*7,HC*.8+.6+1.5*u-4.9*u*u,.62+u*2);f.root.rotation.z=u*6;f.root.rotation.x=-u*4}}
    // ---- Madness
    {const f=F[2];const y=ys[2];f.root.position.set(LX[2],y,.42);f.root.rotation.set(0,0,0);
      if(t>T_ICE&&t<T_ICE+.7){hang1(f,t);f.root.rotation.z=.3*Math.sin(t*20)}
      else if(t>T_WIND-.1&&t<T_WIND+1.6){hug(f);f.root.position.x=LX[2]+.06*Math.sin(t*40)}
      else if(t>=27.5&&t<MID){ // leap for the bell rope at 28.6
        if(t<28.6)climb(f,t*12,1.5);else{flail(f,t);const u=ss(28.6,29.1,t);f.root.position.set(lerp(LX[2],1.1,u),lerp(.95*HC,HC+.15,u),lerp(.42,.75,u));f.P.la.up.rotation.x=3;f.P.ra.up.rotation.x=3}}
      else if(t>=MID){const u=t-MID;flail(f,t);f.root.position.set(1.1-u*5,HC+.15+2.5*u-4.9*u*u,.75+u*3);f.root.rotation.z=u*7}
      else climb(f,t*12,1.5)}
    bellPiv.rotation.z=t<MID?(t>28.9?.12*Math.sin((t-28.9)*6):0):Math.sin((t-MID)*5)*Math.exp(-(t-MID)*.6)*1.1;
    // ---- Consistency
    {const f=F[3];const y=ys[3];f.root.position.set(LX[3],y,.42);f.root.rotation.set(0,0,0);
      if(t>=T_KICK+.3&&t<T_KICK+1.3)hang1(f,t);
      else if(t<MID){const b=t/B;climb(f,(Math.floor(b)+ss(0,.55,b-Math.floor(b)))*Math.PI,1)}
      else{f.root.position.set(2.4,HC+.2,.6);f.root.rotation.y=Math.PI*ss(MID+.2,MID+.8,t);victory(f,t)}}
    // icicles (all lanes, same moment)
    ic.forEach((m,i)=>{const u=t-(T_ICE-.9);m.visible=u>0&&u<1.4;const top=ys[i]+6;const tgt=[ys[0]+1.9,ys[1]+1.9,ys[2]+1.9,ys[3]-1.5][i];m.position.set(LX[i]+(i==3?.35:0),lerp(top,tgt,clamp(u/.9)**2)-(u>.9?(u-.9)*12:0),i==3?.9:.5);m.scale.setScalar(u>.9&&i!=3&&i!=0?.001:1);if(i==1&&u>.75)m.position.x=LX[1]+.0})
    if(t>T_ICE-.9&&t<T_ICE+.8){const u=ss(T_ICE-.35,T_ICE,t)-ss(T_ICE+.3,T_ICE+.7,t);F[1].root.position.z+=.7*u;F[1].root.rotation.x=.5*u}
    // Madness kicks a stone onto Consistency
    {const u=t-T_KICK;stoneK.visible=u>0&&u<1.2;if(stoneK.visible){stoneK.position.set(lerp(LX[2]+.2,LX[3]-.1,ss(0,.5,u)),yOf(2,T_KICK)-4.9*u*u*1.1,.55);stoneK.rotation.set(u*9,u*6,0)}
      if(u>0&&u<.4){F[2].P.rl.up.rotation.x=-.9;F[2].P.rl.lo.rotation.x=-.1}}
    // % labels
    F.forEach((f,i)=>{const out=t>OUT[i]-.05;const v=Math.round(p[i]*100);f.pct.userData.set(out?'OUT':v+'%');f.label.visible=f.pct.visible=!(out&&t>OUT[i]+1.0)});
    if(t>=MID)F[3].pct.userData.set('100%');
    // fireworks light + bloom flash
    let fl=0;bursts.forEach((o,i)=>{const u=t-(MID+.05+i*.42);if(u>0&&u<.5)fl=Math.max(fl,1-u/.5)});fwL.intensity=fl*35;st.flash=(t>MID&&t<MID+.12?.6:0)+(t>T_ROCK&&t<T_ROCK+.1?.35:0);
  }};
