"""R6 look: clip fills the screen, title on top, one-word list, word captions, clip left ALONE except no freeze (UPDATE 2026-12-23); endtext overlay on running clip.
python3 full.py spec.json out.mp4
spec: {"title":["WHITE LINE","GREEN LINE"],"labels":["#1",...],"clips":[{"src","t":[a,b],"rank":n,"keys":[[t,cx],...] or jump cuts "cuts":[[t,cx],...],
 "blur":[x,y,w,h],"freeze":{"t","dur","zoom","cx","cy"},"push":[t0,t1,zoom,cx,cy],"words":[[t0,t1,"TEXT"]],"bleep":[[a,b]]}]}   times = seconds in the source"""
import cv2,numpy as np,json,subprocess,sys,os,glob
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import fftconvolve,butter,lfilter
S=json.load(open(sys.argv[1]));OUT=sys.argv[2];W,H,FPS,SR=1080,1920,30,48000;CW,TOP=S.get("crop_w",650),112
G="/usr/share/fonts/truetype/google-fonts/ofl/";A=G+"anton/Anton-Regular.ttf";B=(glob.glob(G+"bebasneue/*.ttf") or [A])[0]
def fit(t,p,s,m):
    while ImageFont.truetype(p,s).getlength(t)>m:s-=2
    return ImageFont.truetype(p,s)
def arr(im):
    a=np.asarray(im);ys,xs=np.where(a[...,3]>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return a[y0:y1,x0:x1,:3].astype(np.uint16),a[y0:y1,x0:x1,3:].astype(np.uint16),y0,x0
def put(f,o):
    c,a,y,x=o;r=f[y:y+c.shape[0],x:x+c.shape[1]];r[:]=((c*a+r*(255-a)+127)//255).astype(np.uint8)
def base(rev):
    im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im)
    for t,y,c in((S["title"][0],116,"white"),(S["title"][1],240,(60,255,20))):d.text((W/2,y),t,font=fit(t,A,112,980),fill=c,stroke_width=11,stroke_fill="black",anchor="mm")
    col=[(255,215,0),(215,215,225),(225,125,40)]+["white"]*7;N=len(S["labels"])
    for i,l in enumerate(S["labels"]):
        y=550+i*138;d.text((30,y),f"{i+1}.",font=ImageFont.truetype(B,98),fill=col[i],stroke_width=7,stroke_fill="black",anchor="lm")
        if (i<rev if S.get("levels") else N-i<=rev):d.text((108,y+8),l,font=ImageFont.truetype(B,60),fill="white",stroke_width=6,stroke_fill="black",anchor="lm")
    return arr(im)
def word(t):
    im=Image.new("RGBA",(W,H));ImageDraw.Draw(im).text((W/2,1450),t,font=fit(t,B,150,900),fill="white",stroke_width=12,stroke_fill="black",anchor="mm");return arr(im)
def boom():
    t=np.arange(int(1.5*SR))/SR;f=46+70*np.exp(-t*20);x=np.tanh(2.6*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-2.6*t))
    x=lfilter(*butter(2,420/(SR/2)),x+.35*np.random.default_rng(3).standard_normal(len(t))*np.exp(-60*t))
    r=np.random.default_rng(4).standard_normal(SR)*np.exp(-4.5*np.arange(SR)/SR);r=lfilter(*butter(2,500/(SR/2)),r);r/=np.sqrt((r**2).sum())
    x=.8*x+.3*fftconvolve(x,r)[:len(x)];x*=np.minimum(1,(1.5-t)/.3);return x/np.abs(x).max()*.95
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","v_.mp4"],stdin=subprocess.PIPE)
track=[];N=len(S["labels"])
for c in S["clips"]:
    a,b=c["t"];p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",c["src"],"-vf",f"fps={FPS},scale=1920:1080","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",c["src"],"-af","loudnorm=I=-16:TP=-2","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    tt=np.arange(len(x))/SR+a
    for u,v in c.get("bleep",[]):
        m=(tt>=u)&(tt<v);x=np.where(m,.07*np.sin(2*np.pi*900*tt),x).astype(np.float32)
    ov=base(N-c["rank"]+1);et=c.get("endtext");eo=None
    if et:
        im=Image.new("RGBA",(W,H));dq=ImageDraw.Draw(im)
        for j,tx in enumerate(et["text"]):dq.text((W/2,et.get("y",1250)+j*150),tx,font=fit(tx,A,120,1000),fill="white" if j==0 else (60,255,20),stroke_width=10,stroke_fill="black",anchor="mm")
        eo=arr(im)
    wd=[(u,v,word(t)) for u,v,t in c.get("words",[])];fr=c.get("freeze");done=False;n=0
    def cx(t):
        if "cuts" in c:return [k for k in c["cuts"] if k[0]<=t+1e-6][-1][1]
        k=np.array(c["keys"],float);sm=c.get("smooth",.35);g=np.linspace(t-sm,t+sm,9);return float(np.interp(g,k[:,0],k[:,1]).mean())
    while True:
        r=p.stdout.read(1920*1080*3)
        if len(r)<1920*1080*3:break
        f=np.frombuffer(r,np.uint8).reshape(1080,1920,3).copy();t=a+n/FPS;n+=1
        bl=c.get("blur",[]);bl=[bl] if bl and not isinstance(bl[0],list) else bl
        for X,Y,w,h,*tw in bl:
            if tw and not (tw[0]<=t<tw[1]):continue
            q=cv2.resize(f[Y:Y+h,X:X+w],(12,5),interpolation=cv2.INTER_AREA);f[Y:Y+h,X:X+w]=cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
        def draw(z,zx,zy):
            x0=min(max(cx(t)-CW/2,0),1920-CW);w=CW/z;h=1080/z;sx=W/w;ch=H-TOP
            X=min(max(x0+zx*CW-w/2,x0),x0+CW-w);Y=min(max(zy*1080-h/2,0),1080-h);sy=ch/h*1.0;s=max(sx,sy)
            X+=(w-W/s)/2;Y=max(Y+(h-ch/s)/2,10)
            g=np.empty((H,W,3),np.uint8);g[TOP:]=cv2.warpAffine(f,np.float32([[s,0,-X*s],[0,s,-Y*s]]),(W,ch),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            g[:TOP]=cv2.resize(cv2.GaussianBlur(cv2.resize(g[TOP:TOP+300],(108,30)),(0,0),4),(W,300))[:TOP];put(g,ov)
            for u,v,o in wd:
                if u<=t<v:put(g,o)
            if eo is not None and t>=et["t"]:put(g,eo)
            return g.tobytes()
        if fr and not done and t>=fr["t"]:
            done=True;z=draw(fr.get("zoom",1.22),fr.get("cx",.5),fr.get("cy",.4));m=int(fr.get("dur",1.1)*FPS)
            if fr.get("text"):
                g=np.frombuffer(z,np.uint8).reshape(H,W,3).copy();im=Image.new("RGBA",(W,H));dq=ImageDraw.Draw(im)
                for j,tx in enumerate(fr["text"]):dq.text((W/2,1250+j*150),tx,font=fit(tx,A,120,1000),fill="white" if j==0 else (60,255,20),stroke_width=10,stroke_fill="black",anchor="mm")
                put(g,arr(im));z=g.tobytes()
            for _ in range(m):enc.stdin.write(z)
            i=int((t-a)*SR);bm=boom();s=np.zeros(int(m/FPS*SR),np.float32);s[:]=bm[:len(s)] if len(bm)>=len(s) else np.pad(bm,(0,len(s)-len(bm)))
            tail=bm[len(s):];x=np.r_[x[:i],s,x[i:]].astype(np.float32);j=i+len(s);k=min(len(tail),len(x)-j);x[j:j+k]+=tail[:k]
            if fr.get("end"):x=x[:j];p.kill();break
        z,zx,zy=1,.5,.4
        if "push" in c and c["push"][0]<=t<c["push"][1]:u,v,zz,zx,zy=c["push"];z=1+(zz-1)*(t-u)/(v-u)
        enc.stdin.write(draw(z,zx,zy))
    track.append(x);p.stdout.close()
enc.stdin.close();enc.wait();x=np.concatenate(track);(np.clip(x,-.98,.98)*32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i","v_.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i","a_.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart",OUT],check=True);os.remove("v_.mp4");os.remove("a_.raw")
