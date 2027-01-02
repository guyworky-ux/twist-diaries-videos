import json, subprocess, math, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SR=1080,1920,30,48000; END=20.0; T0=13.35; REC="rec3.mp4"; OUT=sys.argv[1] if len(sys.argv)>1 else "final.mp4"
MUSIC=os.environ.get("MUSIC")   # optional authorized music file, mixed under the narration
A="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"; F=lambda s: ImageFont.truetype(A,int(s))
words=[(a,b,t.strip().strip(",.!").upper()) for a,b,t in json.load(open("nar2.words.json"))]
def cur_word(t):
    for i,(a,b,w) in enumerate(words):
        nxt=words[i+1][0] if i+1<len(words) else b+0.4
        if a<=t<min(nxt,b+0.35): return w,t-a
    return None,0
bubbles=[(0.15,1.5,540,560,"I'M AT THE GYM!"),(6.0,7.05,470,560,"BEST GIFT\nEVER!"),(8.9,10.65,540,560,"I NEVER FORGET\nA STUDENT'S\nBIRTHDAY!"),(13.2,15.3,500,520,"I LOVE BOTH MY KIDS\nEXACTLY THE SAME!")]
def bubble(d,x,y,text,k):
    s=min(1,0.6+k*4)   # pop-in
    f=F(86*s);lines=text.split("\n");w=max(f.getlength(l) for l in lines)+80*s;h=len(lines)*100*s+50*s
    x=min(max(x,w/2+20),W-w/2-20)
    d.rounded_rectangle([x-w/2,y-h,x+w/2,y],radius=int(44*s),fill="white",outline="black",width=8)
    d.polygon([(x-30,y-5),(x+30,y-5),(x+10,y+60)],fill="white",outline="black");d.line([(x-26,y-4),(x+26,y-4)],fill="white",width=10)
    for i,l in enumerate(lines): d.text((x,y-h+25*s+i*100*s),l,font=f,fill="black",anchor="ma")
vf="crop=1452:688:286:155,transpose=2,crop=688:1223:0:0,scale=1080:1920:flags=lanczos,fps=30"
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(T0),"-t",str(END),"-i",REC,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","v_.mp4"],stdin=subprocess.PIPE)
n=0
while True:
    r=p.stdout.read(W*H*3)
    if len(r)<W*H*3: break
    t=n/FPS;n+=1
    f=np.frombuffer(r,np.uint8).reshape(H,W,3)
    if t>=16.3:
        import cv2
        z=1+0.55*min(1,(t-16.3)/2.2)**0.8;z=1+0.55*(0.5-0.5*math.cos(math.pi*min(1,(t-16.3)/2.2)));cx,cy=0.54*W,0.57*H
        M=np.float32([[z,0,cx-cx*z],[0,z,cy-cy*z]]);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4)
    im=Image.fromarray(np.ascontiguousarray(f));d=ImageDraw.Draw(im)
    for a,b,x,y,tx in bubbles:
        if a<=t<b: bubble(d,x,y,tx,t-a)
    w,k=cur_word(t)
    if w:
        sc=1.0+0.18*max(0,1-k/0.09)   # small pop when the word appears
        fz=int(150*sc)
        while F(fz).getlength(w)>960: fz-=4
        col=(255,230,40) if w in ("LIE","SHRINKS","HAMSTER","CAKE","SAME","TALLER","EVER","BIRTHDAY","LOVES") else "white"
        d.text((W/2,1560),w,font=F(fz),fill=col,stroke_width=14,stroke_fill="black",anchor="mm")
    enc.stdin.write(im.tobytes())
enc.stdin.close();enc.wait()
def load(f,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",af,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
nar=load("nar2.wav","loudnorm=I=-15:TP=-1.5")
a=np.zeros(int(END*SR),np.float32);a[:len(nar)]+=nar[:len(a)]
def add(x,t0,vol):
    i=int(t0*SR);k=min(len(x),len(a)-i);a[i:i+k]+=x[:k]*vol
rng=np.random.default_rng(2)
def bwoop():
    tt=np.arange(int(0.45*SR))/SR;fr=1100*np.exp(-tt*6)+160;return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*4)
def whoosh():
    n=int(0.35*SR);x=rng.standard_normal(n);env=np.sin(np.linspace(0,np.pi,n))**2
    from scipy.signal import butter,lfilter
    return lfilter(*butter(2,[300/(SR/2),3000/(SR/2)],btype="band"),x)*env*0.6
def pop():
    tt=np.arange(int(0.12*SR))/SR;return (np.sin(2*np.pi*620*tt)*0.7+rng.standard_normal(len(tt))*0.3)*np.exp(-tt*40)
for t0 in (1.5,7.1,10.7,15.38): add(bwoop(),t0,0.2)
for t0 in (1.85,4.3,7.4,8.3,11.0,11.95): add(whoosh(),t0,0.18)
add(pop(),5.15,0.5)
if MUSIC:
    mus=load(MUSIC,"loudnorm=I=-24")[:len(a)]
    env=np.convolve(np.abs(a),np.ones(4800)/4800,mode="same");duck=np.convolve(np.where(env>0.02,0.5,1.0),np.ones(9600)/9600,mode="same")
    a[:len(mus)]+=mus*duck[:len(mus)]
(np.clip(a,-0.98,0.98)*32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i","v_.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i","a_.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart",OUT],check=True)
print("frames",n)
