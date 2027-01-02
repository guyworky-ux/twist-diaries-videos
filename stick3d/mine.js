// ESCAPE08 (2027-01-02, VIDEO 2): "WHY IS HE GOING DEEPER?" — new hero-story style (one hero, one caption, no %/labels).
// A mine tunnel collapses at the entrance; the crowd digs at the rocks; the hero watches his lantern flame lean INTO the mountain
// (air flows toward another opening), walks into the dark alone, crawls, loses his light, finds a crack of light and comes out on a
// cliff at sunrise. He calls back into the hole; inside, one digger stops and turns toward the dark. Cliffhanger: will they follow?
import * as E from '/engine.js';
import {Stick,SCENES,rest,walk,sad,victory} from '/stick.js';
import {flail,burst,box} from '/mid.js';
const {THREE,V3,clamp,lerp,ss,rng}=E;
export const END=32;
const FZ0=17.0,FZ1=17.35;const tw=t=>t<FZ0?t:t<FZ1?FZ0:t-(FZ1-FZ0);
const lin=(a,b,t0,t1,t)=>lerp(a,b,clamp((t-t0)/(t1-t0)));
const facing=(f,dx,dz)=>{f.root.rotation.y=Math.atan2(-dx,-dz)};
const EX=300;   // exterior cliff at x=EX
const CEIL=z=>(z<-12.5&&z>-18.5)?1.45:2.8;
// ---- poses
function dig(f,t,i){const P=f.P;rest(f);const a=Math.sin(t*9+i*1.7),b=Math.sin(t*9+i*1.7+Math.PI);P.spine.rotation.x=-.35;P.head.rotation.x=.1;
  P.la.up.rotation.x=1.5+.9*Math.max(0,a);P.ra.up.rotation.x=1.5+.9*Math.max(0,b);P.la.lo.rotation.x=.6;P.ra.lo.rotation.x=.6;P.ll.up.rotation.x=.35;P.rl.up.rotation.x=-.2;P.hip.position.y=.9}
function holdLamp(f){const P=f.P;P.ra.up.rotation.x=.75;P.ra.lo.rotation.x=.55;P.ra.up.rotation.z=.1}
function crouchWalk(f,ph){const P=f.P;walk(f,ph,1);P.hip.position.y=.62+.03*Math.abs(Math.cos(ph));P.spine.rotation.x=-1.0;P.head.rotation.x=-.75;P.ll.up.rotation.x+=.9;P.rl.up.rotation.x+=.9;P.ll.lo.rotation.x-=1.0;P.rl.lo.rotation.x-=1.0;P.la.up.rotation.x=.9;P.la.lo.rotation.x=.3}
function push(f,t){const P=f.P;rest(f);P.spine.rotation.x=-.45;P.la.up.rotation.x=1.55;P.ra.up.rotation.x=1.55;P.la.lo.rotation.x=.25+.2*Math.sin(t*14);P.ra.lo.rotation.x=.25+.2*Math.sin(t*14+1);P.ll.up.rotation.x=-.5;P.rl.up.rotation.x=.55;P.rl.lo.rotation.x=-.4}
function call(f,t){const P=f.P;rest(f);P.spine.rotation.x=.08;P.head.rotation.x=-.15;P.la.up.rotation.x=1.9;P.ra.up.rotation.x=1.9;P.la.lo.rotation.x=2.25;P.ra.lo.rotation.x=2.25;P.la.up.rotation.z=-.45;P.ra.up.rotation.z=.45;P.hip.position.y=.95+.02*Math.sin(t*8)}
function breathe(f,t,u){const P=f.P;rest(f);P.la.up.rotation.z=1.2*u;P.ra.up.rotation.z=-1.2*u;P.la.up.rotation.x=.2*u;P.ra.up.rotation.x=.2*u;P.head.rotation.x=-.35*u;P.spine.rotation.x=-.08*u+.02*Math.sin(t*2)}
function grab(f,u){const P=f.P;rest(f);P.spine.rotation.x=-.3;P.ra.up.rotation.x=1.5*u;P.ra.lo.rotation.x=.2;P.la.up.rotation.x=1.2*u;P.la.lo.rotation.x=.4}
function turnLook(f,t,u){const P=f.P;rest(f);P.head.rotation.y=2.2*u*0;P.spine.rotation.x=-.2*(1-u)}
const path=(a,t)=>{if(t<=a[0][0])return a[0].slice(1);for(let i=1;i<a.length;i++)if(t<a[i][0]){const p=a[i-1],q=a[i];const u=ss(0,1,(t-p[0])/(q[0]-p[0]));return p.slice(1).map((v,k)=>lerp(v,q[k+1],u))}return a[a.length-1].slice(1)};
// ---- shots (real time): [t0,t1,p0,p1,l0,l1,fov]
const SHOTS=[
 [0,2.6,[.6,1.75,-2.6],[.5,1.7,-2.2],[0,1.0,4.3],[0,1.0,4.3],46],
 [2.6,6.6,[-.95,1.55,-2.5],[-.85,1.5,-2.2],[.25,1.0,3.0],[.2,1.0,3.0],46],
 [6.6,9.0,[.75,1.25,-.45],[.65,1.2,-.6],[.15,.95,-1.35],[.1,.95,-1.5],34],
 [9.0,11.6,[.3,1.1,-7.5],[.3,1.05,-7.0],[0,1.2,-1.0],[0,1.15,-2.0],42],
 [11.6,14.2,null,null,null,null,44],
 [14.2,17.0,[.25,.6,-21.6],[.25,.6,-21.4],[0,.7,-14],[0,.7,-16],44],
 [17.0,20.55,[.9,1.2,-17.0],[.6,1.15,-20.5],[0,1.0,-26],[0,1.0,-26],46],
 [20.55,24.5,[EX+4.2,.9,9.6],[EX+3.4,1.0,8.4],[EX,2.4,0],[EX,2.3,.3],42],
 [24.5,27.0,[EX+1.9,1.2,4.6],[EX+1.7,1.2,4.2],[EX,1.5,.4],[EX,1.5,.4],40],
 [27.0,29.0,[-.2,1.45,-.9],[-.2,1.4,-.5],[0,1.25,3.0],[0,1.25,3.0],46],
 [29.0,32.5,[EX+1.5,2.2,8.5],[EX+4,9,26],[EX,1.9,0],[EX,3,0],44]];
function camAt(T){const s=SHOTS.find(S=>T>=S[0]&&T<S[1])||SHOTS[SHOTS.length-1];const i=SHOTS.indexOf(s);
  if(i==6){const tt=tw(T);const hz=lin(-17.6,-25.0,17.5,19.6,tt);return{p:[.55,1.0,hz+2.1],l:[0,1.15,-26],fov:46,i}}
  if(i==4){const hz=lin(-6.2,-11.2,11.6,14.2,T);return{p:[.75,1.35,hz+2.3],l:[0,1.1,hz-2.5],fov:44,i}}
  const u=ss(0,1,(T-s[0])/(s[1]-s[0]))*.8+.2*((T-s[0])/(s[1]-s[0]));return{p:s[2].map((v,k)=>lerp(v,s[3][k],u)),l:s[4].map((v,k)=>lerp(v,s[5][k],u)),fov:s[6],i}}
SCENES.mine=async(x)=>{const{sc,cam,st}=x;sc.background=new THREE.Color('#020203');sc.fog=new THREE.Fog('#020203',6,26);
  st.env(sc,{sky:'#1a1408',ground:'#080604',hot:'#ffb070',hot2:'#404a70',k:1.2});
  const rockM=new THREE.MeshStandardMaterial({color:'#3a3430',roughness:.95});const rockD=new THREE.MeshStandardMaterial({color:'#2a2522',roughness:.95});
  const wood=new THREE.MeshStandardMaterial({color:'#5a3e26',roughness:.9});
  const T0=new THREE.Group();sc.add(T0);
  // tunnel z from +7 to -26
  T0.add(box(3.4,.3,34,'#2c2824',{y:-.15,z:-9.5}));
  const R=rng(11);
  for(let z=6.5;z>-26;z-=1.0){const c=CEIL(z);for(const s of[-1,1]){const b=E.boulder(.75+R()*.35,R()<.5?rockM:rockD,(z*7|0)+s*3,2);b.scale.set(.7,c*.62,.9);b.position.set(s*(1.85+R()*.15),c*.5,z);T0.add(b)}
    const top=E.boulder(1.0,rockD,(z*13|0)+5,2);top.scale.set(1.9,.45,.8);top.position.set(0,c+.32,z);T0.add(top)}
  // supports
  for(let z=5;z>-12;z-=3){const p1=new THREE.Mesh(new THREE.BoxGeometry(.16,2.6,.16),wood);p1.position.set(-1.45,1.3,z);const p2=p1.clone();p2.position.x=1.45;const bm=new THREE.Mesh(new THREE.BoxGeometry(3.1,.18,.2),wood);bm.position.set(0,2.62,z);[p1,p2,bm].forEach(m=>{m.castShadow=m.receiveShadow=true;T0.add(m)})}
  // rails
  for(const s of[-.45,.45]){const r=new THREE.Mesh(new THREE.BoxGeometry(.06,.06,30),new THREE.MeshStandardMaterial({color:'#555',metalness:.7,roughness:.4}));r.position.set(s,.03,-8);T0.add(r)}
  // entrance light + lamps
  const door=box(3.2,2.8,.1,'#cfe0ff',{e:2.6,y:1.4,z:6.6,sh:false});T0.add(door);
  const LAMPZ=[2.5,-3.5];const lamps=LAMPZ.map(z=>{const b=box(.18,.24,.18,'#ffb060',{e:5,x:1.2,y:2.2,z,sh:false});T0.add(b);const l=new THREE.PointLight('#ff9a48',7,9,1.8);l.position.set(1.0,2.0,z);T0.add(l);return{b,l}});
  const doorL=new THREE.PointLight('#bcd4ff',10,12,1.6);doorL.position.set(0,1.8,5.6);T0.add(doorL);
  // collapse: boulders from the ceiling to a pile at z 3.6..5.4
  const FALL=[...Array(16)].map((_,i)=>{const r=.45+R()*.45;const b=E.boulder(r,i%2?rockM:rockD,70+i,2);const tx=(R()-.5)*2.6,tz=3.6+R()*1.8,ty=r*.7+(i>7?.6+R()*.9:0);b.position.set(tx,3,tz);T0.add(b);return{b,tx,ty,tz,t0:.25+i*.11+R()*.1}});
  const dust=E.puffs({n:14,box:[3,2,2.5],at:[0,1.2,3.8],col:'#5a4a3a',lit:'#b09070',size:2.4,op:.55,seed:3});T0.add(dust);
  // dead end + crack
  const endW=E.boulder(2.2,rockD,99,3);endW.scale.set(1.2,1,.5);endW.position.set(0,1.2,-26.6);T0.add(endW);
  const crack=box(.07,1.5,.05,'#ffe0b0',{e:7,x:.25,y:1.15,z:-25.55,sh:false});T0.add(crack);
  const plug=[...Array(5)].map((_,i)=>{const b=E.boulder(.32,rockM,120+i,2);b.position.set(.1+(i%2-.5)*.4,.55+i*.28,-25.6);T0.add(b);return b});
  const hole=box(1.1,1.7,.05,'#ffe6c0',{e:6,x:.2,y:1.2,z:-25.6,sh:false});T0.add(hole);const crackL=new THREE.PointLight('#ffd8a0',0,14,1.5);crackL.position.set(.2,1.2,-24.8);T0.add(crackL);
  // drifting dust (the clue): moves toward -z
  const motes=E.sparks({n:900,box:[3,2.6,34],at:[0,1.3,-9.5],col:'#ffd8a0',size:.018,vel:[0,.05,-1.4],turb:.15,seed:21,op:.9});T0.add(motes);
  // lantern
  const lant=new THREE.Group();const lb=new THREE.Mesh(new THREE.CylinderGeometry(.07,.08,.16,8),new THREE.MeshStandardMaterial({color:'#2a2a2a',metalness:.6,roughness:.4}));lant.add(lb);
  const glass=new THREE.Mesh(new THREE.CylinderGeometry(.075,.075,.14,10,1,true),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffb060').multiplyScalar(1.6),transparent:true,opacity:.35}));glass.position.y=-.12;lant.add(glass);
  const flame=new THREE.Mesh(new THREE.ConeGeometry(.028,.11,10),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffb040').multiplyScalar(6)}));flame.position.y=-.13;lant.add(flame);
  const lampL=new THREE.PointLight('#ff9a40',5,9,1.6);sc.add(lampL);sc.add(lant);
  // exterior: cliff at sunrise
  const at=(m,x,y,z)=>{m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;return m};const X0=new THREE.Group();sc.add(X0);const cliffM=new THREE.MeshStandardMaterial({color:'#6a5446',roughness:.95});
  X0.add(at(new THREE.Mesh(new THREE.BoxGeometry(30,30,6),cliffM),EX-15.6,-8,-3.05));X0.add(at(new THREE.Mesh(new THREE.BoxGeometry(30,30,6),cliffM),EX+15.6,-8,-3.05));
  X0.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.2,5.1,6),cliffM),EX,4.45,-3.05));X0.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.4,23,6),cliffM),EX,-11.5,-3.05));
  X0.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.4,2.4,1),new THREE.MeshBasicMaterial({color:'#050403'})),EX,1.1,-.6));
  for(let i=0;i<40;i++){const b=E.boulder(1.2+R()*2,cliffM,200+i,2);b.position.set(EX+(R()-.5)*28,R()*6.5-(i<8?2:0),-1.6-R()*.6);if(Math.abs(b.position.x-EX)<3.6&&b.position.y<5.5)b.position.x+=Math.sign(b.position.x-EX+.01)*4;X0.add(b)}
  const ledge=box(8,1,3.2,'#5a463a',{x:EX+.5,y:-.5,z:1.5});X0.add(ledge);
  for(let i=0;i<6;i++){const b=E.boulder(.5+R()*.5,cliffM,300+i,2);b.position.set(EX+(R()-.5)*7,-.1,1+R()*2.2);if(Math.abs(b.position.x-EX)<1.6)b.position.x+=2.5;X0.add(b)}
  const sky=E.skyDome({a:'#1a2a50',b:'#ff9a60',c:'#ffcf80',h:'#ffb070',star:0,neb:.5,band:0});sky.position.x=EX;sc.add(sky);
  const sunS=new THREE.Mesh(new THREE.SphereGeometry(6,24,16),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffd9a0').multiplyScalar(4),fog:false}));sunS.position.set(EX+60,14,160);sc.add(sunS);
  const valley=E.puffs({n:30,box:[120,6,80],at:[EX,-14,50],col:'#c89a80',lit:'#ffe0c0',size:22,op:.6,seed:8});sc.add(valley);
  const sunL=new THREE.DirectionalLight('#ffc890',0);sunL.position.set(EX+20,14,40);sunL.target.position.set(EX,1,0);sunL.castShadow=true;sunL.shadow.mapSize.set(2048,2048);Object.assign(sunL.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:1,far:90});sc.add(sunL);sc.add(sunL.target);
  const hemi=new THREE.HemisphereLight('#6a6a80','#1a1410',.12);sc.add(hemi);
  // figures
  const H=Stick('','#ff8a2a');H.label.visible=false;H.acc.emissiveIntensity=2.2;sc.add(H.root);
  const CR=[...Array(6)].map((_,i)=>{const f=Stick('','#ffffff');f.label.visible=false;f.acc.color.set('#8a8f99');f.acc.emissive.set('#000');f.acc.emissiveIntensity=0;sc.add(f.root);return f});
  const DIG=[[-1.0,2.9],[-.35,3.1],[.35,3.0],[1.0,2.85],[-.7,2.3],[.65,2.25]];
  const burstE=burst([.2,1.2,-25.4],'#ffe0b0',20.3,{n:200,sp:4,seed:5,life:1.2});sc.add(burstE);
  return T=>{const t=tw(T);const C=camAt(T);
    const ext=C.i==7||C.i==8||C.i==10;T0.visible=!ext;X0.visible=ext;sky.visible=ext;sunS.visible=ext;valley.visible=ext;
    if(ext){sc.background.set('#ffb070');sc.fog.color.set('#e8a27a');sc.fog.near=30;sc.fog.far=180;sunL.intensity=2.6;hemi.intensity=.9;hemi.color.set('#ffd0b0')}
    else{sc.background.set('#020203');sc.fog.color.set('#020203');sc.fog.near=5;sc.fog.far=C.i>=4&&C.i<=6?14:24;sunL.intensity=0;hemi.intensity=C.i>=4&&C.i<=6?.02:.12;hemi.color.set('#6a6a80')}
    // collapse
    FALL.forEach(F=>{const u=t-F.t0;if(u<0)F.b.position.set(F.tx,3.2,F.tz);else{const y=3.2-4.9*u*u;F.b.position.set(F.tx,Math.max(F.ty,y),F.tz);F.b.rotation.x=Math.min(u,.5)*4}F.b.visible=true});
    door.visible=t<1.9;doorL.intensity=lerp(10,0,ss(1.2,1.9,t));dust.visible=t>.5&&t<9;
    lamps.forEach((L,i)=>{const fl=(i==0&&t<1.6)?1:(.75+.25*Math.sin(t*37+i*5)*Math.sin(t*11+i));const on=i==0?(t<1.6?1:0):1;L.l.intensity=7*fl*on*(T>=27?.7:1);L.b.visible=on>0});
    // ---------------- hero ----------------
    const f=H;rest(f);f.root.rotation.set(0,0,0);let hx=0,hz=0,hy=0,lampK=1;f.root.visible=true;
    if(t<2.6){hx=-.2;hz=lin(.2,1.3,0,1.2,t);facing(f,0,1);if(t<1.2)walk(f,t*7);else{rest(f);f.P.spine.rotation.x=.25*ss(1.2,1.6,t);f.P.la.up.rotation.x=1.2*ss(1.2,1.5,t)}}
    else if(t<9.0){hx=-.2;hz=-.6;facing(f,0,lin(1,-1,7.0,8.4,t)>0?1:-1);f.root.rotation.y=lerp(Math.PI,Math.PI*1.82,ss(6.9,8.3,t));rest(f);f.P.head.rotation.x=t>6.6?.35:0}
    else if(t<11.6){hz=lin(-.6,-6.2,9.3,11.6,t);hx=-.2+.1*Math.sin(t);facing(f,0,-1);walk(f,t*6.5);if(t>10.15&&t<10.8){f.P.la.up.rotation.x=.9;f.P.la.up.rotation.z=.5}}
    else if(t<14.2){hz=lin(-6.2,-11.2,11.6,14.2,t);facing(f,0,-1);walk(f,t*6.5)}
    else if(t<FZ0){hz=lin(-12.2,-17.6,14.2,16.9,t);facing(f,0,-1);crouchWalk(f,t*7);lampK=t<15.8?1:t<16.9?(.5+.5*Math.sin(t*61)*Math.sin(t*23))*(1-ss(16.5,16.9,t)):0}
    else if(T<20.55){const tt=t;lampK=0;hz=lin(-17.6,-25.0,17.5,19.6,tt);facing(f,0,-1);if(tt<17.5)crouchWalk(f,0);else if(tt<19.6)walk(f,tt*6);else push(f,tt)}
    else if(T<24.5){hx=EX;facing(f,0,1);lampK=0;const k=T-20.55;if(k<1.2){hz=lerp(-.9,.6,ss(0,1.2,k));crouchWalk(f,T*7);f.P.hip.position.y=lerp(.62,.95,ss(.6,1.2,k));f.P.spine.rotation.x=lerp(-1.0,0,ss(.6,1.2,k))}else{hz=lerp(.6,1.2,ss(1.2,1.9,k));if(k<1.9)walk(f,T*6);else breathe(f,T,ss(2.0,2.6,k))}}
    else if(T<27.0){hx=EX+.1;hz=1.2;lampK=0;f.root.rotation.y=lerp(Math.PI,0,ss(24.5,25.1,T))+Math.PI;call(f,T);if(T<25.0){rest(f)}}
    else if(T<29.0){f.root.visible=false;lampK=0}
    else{hx=EX+.1;hz=1.2;lampK=0;facing(f,0,1);breathe(f,T,1);f.P.head.rotation.x=-.1}
    f.root.position.set(hx,hy,hz);
    if(!(t>=FZ0&&T<20.55)&&T<20.55)holdLamp(f);
    // lantern in right hand
    const showL=T<20.55;lant.visible=showL;if(showL){f.root.updateMatrixWorld(true);const p=V3(0,-.36,0);f.P.ra.lo.localToWorld(p);lant.position.copy(p);lant.rotation.set(0,0,0);
      const lean=ss(6.4,7.4,t)*(T<20.55?1:0)*.55+(t<6.4?.12:0);flame.rotation.set(-lean,0,0);flame.position.z=-lean*.05;flame.scale.setScalar(.6+.4*lampK+.08*Math.sin(T*40));flame.visible=lampK>.02;
      lampL.position.copy(p);lampL.position.y+=.12;lampL.intensity=4.5*lampK}else lampL.intensity=0;
    glass.material.opacity=.35*lampK;
    // crack light in the dark
    const cr=ss(17.6,18.4,t);crack.visible=T>=17.35&&T<20.55&&t<20.3;crack.material.color.setRGB(cr*7,cr*5.6,cr*3.6);crackL.intensity=cr*3+ss(19.7,20.3,t)*30;
    hole.visible=t>=20.3;plug.forEach((b,i)=>{const u=t-19.75-i*.08;b.position.y=.55+i*.28;b.position.z=u>0?-25.6-u*1.6:-25.6;b.visible=u<1.2&&!ext});
    motes.material.uniforms.op.value=C.i>=6?.35+cr*.9:.9;
    if(T>=20.3&&T<20.55)st.flash=ss(20.3,20.5,T)*.8;
    // ---------------- crowd ----------------
    CR.forEach((c,i)=>{rest(c);c.root.rotation.set(0,0,0);c.root.visible=!ext;let cx,cz,cy=0;
      if(t<2.6){cx=-1.0+i*.42;cz=lin(.8+(i%2)*.5,1.9+(i%2)*.4,0,1.2,t);facing(c,0,1);if(t<1.2)walk(c,t*7+i);else{flail(c,t+i);cz-=ss(1.3,2.0,t)*.6}}
      else if(T<27){[cx,cz]=DIG[i];facing(c,0,1);dig(c,T,i);
        if(i==0&&t>=9.3&&t<11.6){const u=t;cz=lin(2.9,-2.1,9.3,10.15,u);cx=lin(-1.0,-.3,9.3,10.15,u);facing(c,0,-1);if(u<10.15)walk(c,u*8);else{grab(c,1);cz=-2.1;if(u>10.8){cz=lin(-2.1,-1.6,10.8,11.2,u);c.P.ra.up.rotation.x=lerp(1.5,2.6,ss(10.8,11.1,u));c.P.spine.rotation.x=-.1;facing(c,0,1)}}}
        if(i==0&&t>=11.6){cx=-.3;cz=-1.6;facing(c,.2,1);sad(c,.8)}}
      else{[cx,cz]=DIG[i];const stop=i==2?28.0:i==4?28.45:99;if(T<stop)dig(c,T,i);else{rest(c);c.P.head.rotation.x=-.05}c.root.rotation.y=lerp(Math.PI,0,ss(stop,stop+.5,T))+Math.PI;}
      c.root.position.set(cx,cy,cz)});
    if(C.i==2){const L=lant.position;const k=(T-6.6)/2.4;cam.position.set(L.x+.35+.1*k,L.y+.3,L.z-1.05+.1*k);cam.lookAt(L.x,L.y+.15,L.z+.3)}else{cam.position.set(...C.p);cam.lookAt(...C.l)}
    cam.fov=x.v?C.fov*1.55:C.fov;cam.updateProjectionMatrix();
  }};
