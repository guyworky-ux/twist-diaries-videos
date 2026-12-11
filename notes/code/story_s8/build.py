import json,subprocess,sys
T=json.load(open('timeline.json'))
GR={'mummy':'eq=saturation=1.1:contrast=1.05:brightness=0.08:gamma=1.3','pink':'eq=saturation=1.25:contrast=1.08,colorbalance=rs=0.06:bs=0.02','salt':'eq=saturation=1.2:contrast=1.1,colorbalance=rs=0.1:gs=-0.02:bs=-0.04','stone':'eq=saturation=0.8:contrast=1.12:brightness=-0.03','dusk':'eq=saturation=1.2:contrast=1.1,colorbalance=rs=0.08:bs=0.04','reef':'eq=saturation=1.2:contrast=1.08','reef2':'eq=saturation=1.25:contrast=1.12:gamma=0.95,colorbalance=rs=0.12:gs=-0.06:bs=-0.04:rm=0.08:gm=-0.04','tank':'eq=saturation=1.2:contrast=1.08:brightness=0.06:gamma=1.15','':'eq=saturation=1.12:contrast=1.04','lift':'eq=saturation=1.3:contrast=1.05:brightness=0.05:gamma=1.3','bright':'eq=saturation=1.2:contrast=1.1:gamma=0.9:brightness=-0.02',
    'cold':'eq=saturation=0.75:contrast=1.06:brightness=-0.02,colorbalance=bs=0.18:bm=0.08:rs=-0.08',
    'dark':'eq=saturation=0.7:contrast=1.08:brightness=-0.08,colorbalance=bs=0.2:bm=0.1:rs=-0.1',
    'electric':'eq=saturation=1.25:contrast=1.12:brightness=0.02,colorbalance=bs=0.08:rs=0.04',
    'warm':'eq=saturation=1.1:contrast=1.08,colorbalance=rs=0.08:bs=-0.06',
    'old':'eq=saturation=0.45:contrast=1.1:brightness=-0.08,colorbalance=rs=0.1:gs=0.04:bs=-0.08',
    'frozen':'eq=saturation=0.35:contrast=1.1:brightness=-0.03,colorbalance=bs=0.25:bm=0.12:rs=-0.12'}
only=[int(a) for a in sys.argv[1:]]
for i,s in enumerate(T['shots']):
    if only and i not in only: continue
    src=f"clips/{s['id']}.mp4"
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().split(',')[:2])
    z=s['z0']; ch=h/z; cw=ch*9/16
    if cw>w: cw=w; ch=cw*16/9
    cw=int(cw)//2*2; ch=int(ch)//2*2
    x=min(max(s['x']*w-cw/2,0),w-cw); y=min(max(s['y']*h-ch/2,0),h-ch)
    D=s['dur']; r=s['z1']/s['z0']
    sp=s['speed']
    vf=(f"setpts=(PTS-STARTPTS)/{sp},fps=30,crop={cw}:{ch}:{int(x)}:{int(y)},scale=1080:1920:flags=lanczos,"
        f"scale=w='2*trunc(1080*(1+{r-1}*t/{D})/2)':h=-2:eval=frame:flags=bicubic,crop=1080:1920,{GR[s['grade']]},setsar=1,format=yuv420p")
    if s.get('fw'):
        fw=int(w*s['fw'])//2*2; fx=int(min(max(s['x']*w-fw/2,0),w-fw)); fh=int(1080*h/fw)//2*2
        vf=(f"setpts=(PTS-STARTPTS)/{sp},fps=30,split[a][b];[a]{vf.split(',',2)[2]}"
            f",boxblur=30:3,eq=brightness=-0.12[bg];[b]crop={fw}:{h}:{fx}:0,scale=1080:{fh}:flags=lanczos,"
            f"scale=w='2*trunc(1080*(1+{r-1}*t/{D})/2)':h=-2:eval=frame:flags=bicubic,crop=1080:{fh},{GR[s['grade']]}[fg];"
            f"[bg][fg]overlay=0:(H-h)/2,setsar=1,format=yuv420p")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['ss']),'-i',src,'-t',str(D),'-an','-vf',vf,'-r','30','-c:v','libx264','-crf','12','-preset','fast',f'seg{i:02d}.mp4'],check=True)
    print(i,'ok',flush=True)
open('segs.txt','w').write(''.join(f"file 'seg{i:02d}.mp4'\n" for i in range(len(T['shots']))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','segs.txt','-c','copy','base.mp4'],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','base.mp4']).decode())
