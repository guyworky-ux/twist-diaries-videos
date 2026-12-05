import json,subprocess
c=json.load(open('cfg.json'))
parts=[]
for i,s in enumerate(c['scenes']):
    src=f"clips/{s['id']}.mp4"
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(','))
    z=s['zoom']
    ch=h/z; cw=ch*9/16
    if cw>w: cw=w; ch=cw*16/9
    # piecewise linear x center
    pts=s['x']; expr=None
    def lin(a,b):
        (t0,x0),(t1,x1)=a,b
        return f"({x0}+({x1}-{x0})*(t-{t0})/{t1-t0})"
    e=f"{pts[-1][1]}"
    for k in range(len(pts)-2,-1,-1):
        e=f"if(lt(t,{pts[k+1][0]}),{lin(pts[k],pts[k+1])},{e})"
    xe=f"min(max(({e})*{w}-{cw/2},0),{w-cw})"
    ye=f"min(max({s['cy']}*{h}-{ch/2},0),{h-ch})"
    sp=s.get("speed",1.0)
    vf=f"setpts=(PTS-STARTPTS)/{sp},crop={int(cw)//2*2}:{int(ch)//2*2}:'{xe}':'{ye}',scale=1080:1920:flags=lanczos,"+("minterpolate=fps=30:mi_mode=blend," if sp<1 else "")+"fps=30,setsar=1"
    out=f"seg{i}.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['ss']),'-i',src,'-t',str(s['dur']),'-an','-vf',vf,'-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],check=True)
    parts.append(out)
open('segs.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','segs.txt','-c','copy','base.mp4'],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','base.mp4']).decode())
