"""Apply comedy effects to ONE raw clip before the renderer adds title/list.
python3 fx.py in.mp4 START END out.mp4 events.json
events (t = seconds in the source clip): [{"t":7.9,"fx":"freeze","dur":0.8,"zoom":1.5,"cx":0.4,"cy":0.35,"sfx":"boom"},
 {"t":3,"fx":"punch","dur":1.2,"zoom":1.25,...}, {"t":5,"fx":"shake","dur":0.35,"amp":14}, {"t":9,"fx":"push","dur":2,"zoom":1.35}, {"t":2,"sfx":"whoosh","gain":0.6}]
freeze stops picture AND sound (only the effect is heard); cx,cy = face position 0..1."""
import cv2,numpy as np,json,subprocess,sys,os
from sfx import KIT,SR
src,a,b,out,ev=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],json.load(open(sys.argv[5]))
ev=sorted([e for e in ev if a<=e["t"]<b],key=lambda e:e["t"]);FPS=30
W,H=map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0:s=x",src]).decode().strip().split("x")[:2])
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",src,"-vf",f"fps={FPS}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
au=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",src,"-ac","1","-ar",str(SR),"-af","loudnorm=I=-16:TP=-2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",out+".v.mp4"],stdin=subprocess.PIPE)
def tf(f,z,cx,cy,dx=0,dy=0):
    if z==1 and not dx and not dy:return f
    w,h=W/z,H/z;x=min(max(cx*W-w/2,0),W-w);y=min(max(cy*H-h/2,0),H-h)
    return cv2.warpAffine(f,np.float32([[z,0,-x*z+dx],[0,z,-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
ins=[];n=0;rng=np.random.default_rng(1);done=set()
while True:
    r=p.stdout.read(W*H*3)
    if len(r)<W*H*3:break
    f=np.frombuffer(r,np.uint8).reshape(H,W,3);t=a+n/FPS;z,cx,cy,dx,dy=1,.5,.5,0,0
    for i,e in enumerate(ev):
        k=e.get("fx")
        if k=="freeze" and i not in done and t>=e["t"]:
            done.add(i);m=int(e.get("dur",.8)*FPS);ins.append((e["t"],m/FPS))
            for j in range(m):
                zz=1+(e.get("zoom",1.5)-1)*min(1,(j+1)/3)+.0015*j
                s=max(0,5-j)*4;q.stdin.write(tf(f,zz,e.get("cx",.5),e.get("cy",.4),*(rng.integers(-s,s+1,2) if s else (0,0))).tobytes())
        d=e.get("dur",1)
        if k in("punch","push") and e["t"]<=t<e["t"]+d:
            u=min(1,(t-e["t"])/(.1 if k=="punch" else d));z=1+(e.get("zoom",1.25)-1)*u;cx,cy=e.get("cx",.5),e.get("cy",.4)
        if k=="shake" and e["t"]<=t<e["t"]+d:
            s=int(e.get("amp",14)*(1-(t-e["t"])/d))
            if s>0:z=max(z,1.04);dx,dy=rng.integers(-s,s+1,2)
    q.stdin.write(tf(f,z,cx,cy,dx,dy).tobytes());n+=1
q.stdin.close();q.wait()
shift=lambda t:sum(d for s,d in ins if s<t)
for s,d in reversed(ins):
    i=int((s-a)*SR);au=np.r_[au[:i],np.zeros(int(d*SR),np.float32),au[i:]]
for e in ev:
    if e.get("sfx"):
        x=KIT[e["sfx"]]()*e.get("gain",.8);i=int((e["t"]-a+shift(e["t"]))*SR);m=min(len(x),len(au)-i)
        if m>0:au[i:i+m]+=x[:m]
au=np.tanh(au*1.05)*.97;(au*32767).astype(np.int16).tofile(out+".a.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i",out+".v.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i",out+".a.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-shortest",out],check=True)
os.remove(out+".v.mp4");os.remove(out+".a.raw");print(out,"added",round(sum(d for _,d in ins),2),"s")
