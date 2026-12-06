import json,subprocess,os,sys
c=json.load(open('long.json'))
W,H=1920,1080
def probe(src):
    o=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',src]).decode().strip().split(',')
    n,d=o[2].split('/'); return int(o[0]),int(o[1]),float(n)/float(d)
def seg(out,vid,ss,ln,speed=1.0,zoom=1.0,cx=0.5,cy=0.5,dark=0.0):
    if os.path.exists(out): return
    src=f'../clips/{vid}.mp4'; w,h,fps=probe(src)
    sp=f"setpts=(PTS-STARTPTS)/{speed},"
    interp=""
    if speed<1:
        interp="minterpolate=fps=30:mi_mode=blend," if fps*speed<29 else ""
    if w/h>1.5:  # landscape
        ch=h/zoom; cw=ch*16/9
        x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch)
        vf=f"[0:v]{sp}crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)},scale={W}:{H}:flags=lanczos,{interp}fps=30,setsar=1"
    else:  # portrait -> blurred bg
        vf=(f"[0:v]{sp}split[a][b];[a]scale={W}:-2,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
            f"[b]scale=-2:{H}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,{interp}fps=30,setsar=1")
    if dark>0: vf+=f",eq=brightness=-{dark}:saturation=0.6"
    vf+="[v]"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',src,'-t',str(ln),'-filter_complex',vf,'-map','[v]','-t',str(ln/speed),'-an','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',out],check=True)
os.makedirs('segs',exist_ok=True)
plan=[]  # (name, file)
i=c['intro']; seg('segs/00_intro.mp4',i['id'],i['ss'],i['len'],i['speed']); plan.append(('intro','segs/00_intro.mp4'))
for e in c['entries']:
    kw=dict(zoom=e.get('zoom',1.0),cx=e.get('cx',0.5),cy=e.get('cy',0.5))
    for k,(ss,ln) in enumerate(e['main']):
        f=f"segs/{31-e['rank']:02d}_m{k}.mp4"; seg(f,e['id'],ss,ln,1.0,**kw); plan.append((f"e{e['rank']}_m{k}",f))
    rs,rl,sp=e['rep']; f=f"segs/{31-e['rank']:02d}_r.mp4"; seg(f,e['id'],rs,rl,sp,**kw); plan.append((f"e{e['rank']}_r",f))
    print('done',e['rank'],flush=True)
o=c['outro']; seg('segs/99_outro.mp4',o['id'],o['ss'],o['len'],1.0,dark=0.28); plan.append(('outro','segs/99_outro.mp4'))
durs=[]
for n,f in plan:
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode()); durs.append((n,f,d))
json.dump(durs,open('plan.json','w'),indent=0)
open('segs.txt','w').write(''.join(f"file '{f}'\n" for n,f,d in durs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','segs.txt','-c','copy','base.mp4'],check=True)
print('total',sum(d for *_,d in durs))
