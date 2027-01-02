// node render.mjs still <scene> <t,t,..> <W> <H> <outprefix> | node render.mjs clip <jobs.json>   jobs:[{scene,t0,dur,W,H,out,opt}]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const ROOT=path.dirname(new URL(import.meta.url).pathname);const MT={'.js':'text/javascript','.html':'text/html','.json':'application/json'};
const srv=http.createServer((q,s)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);s.end();return}s.writeHead(200,{'Content-Type':MT[path.extname(f)]||'application/octet-stream'});s.end(d)})});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));const base=`http://127.0.0.1:${srv.address().port}`;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const open=async(sc,W,H,opt)=>{const p=await b.newPage({viewport:{width:200,height:200}});p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)&&(m.type()=='error'||/ERR|WARN|log:/i.test(t)))console.log('[page]',t.slice(0,900))});p.on('pageerror',e=>console.log('[err]',e.stack?.slice(0,600)));
 await p.goto(base+'/page_town.html');await p.waitForFunction('window.ready',null,{timeout:20000});await p.evaluate(([s,W,H,o])=>go(s,W,H,o),[sc,W,H,opt]);return p};
const [,,cmd,...a]=process.argv;const buf=u=>Buffer.from(u.slice(u.indexOf(',')+1),'base64');
if(cmd=='still'){const W=+a[2],H=+a[3];for(const s of a[0].split(',')){const t0=Date.now();const p=await open(s,W,H,a[5]?JSON.parse(a[5]):undefined);let i=0;for(const t of a[1].split(',')){const t1=Date.now();fs.writeFileSync(`${a[4]}${s}_${t}.jpg`,buf(await p.evaluate(([t,i])=>grab(t,i),[+t,i++])));console.log(s,t,'ms',Date.now()-t1)}
  const t1=Date.now();await p.evaluate(()=>{for(let i=0;i<3;i++){draw(.5+i/30,i);const g=document.querySelector('canvas').getContext('webgl2');g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4))}});console.log(s,'per-frame',(Date.now()-t1)/3|0,'setup',t1-t0);await p.close()}}
else{for(const j of JSON.parse(fs.readFileSync(a[0]))){if(fs.existsSync(j.out))continue;const t0=Date.now();const p=await open(j.scene,j.W,j.H,j.opt);const tmp=j.out.replace('.mp4','.tmp.mp4');
  const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-',...(j.vf?['-vf',j.vf]:[]),'-c:v','libx264','-preset','veryfast','-crf',String(j.crf||17),'-pix_fmt','yuv420p','-r','30',tmp],{stdio:['pipe','inherit','inherit']});
  const n=Math.round(j.dur*30);for(let i=0;i<n;i++){const d=buf(await p.evaluate(([t,i])=>grab(t,i),[(j.t0||0)+i/30,i]));if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))}
  f.stdin.end();const c=await new Promise(r=>f.on('close',r));if(c==0)fs.renameSync(tmp,j.out);await p.close();console.log(j.out,n,'f',((Date.now()-t0)/1000)|0,'s')}}
await b.close();srv.close();
