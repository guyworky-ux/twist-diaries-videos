import json, subprocess, math, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SR=1080,1920,30,48000; END=34.0; REC="take4.mp4"; OUT=sys.argv[1]
MUSIC=os.environ.get("MUSIC","dream34.wav")
A="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"; F=lambda s: ImageFont.truetype(A,int(s))
words=[]
for a,b,t in json.load(open("4cd5.words.json")):
    o=0 if a<2.3 else 3.2; words.append((a+o,b+o,t))
for a,b,t in json.load(open("3b22.words.json")): words.append((a+17.4,b+17.4,t))
words=[(a,b,t.strip().strip(",.!?").upper()) for a,b,t in words]
def cur_word(t):
    for i,(a,b,w) in enumerate(words):
        nxt=words[i+1][0] if i+1<len(words) else b+0.4
        if a<=t<min(nxt,b+0.35): return w,t-a
    return None,0
KEY={"LIE","SHRINKS","SMALLEST","LAUGHED","MIA","NOTE","SCARED","SHRINK","TRUTH","PILOT","GREW","BRAVE","FIVE"}
bubbles=[(2.35,3.3,540,620,"I'M ON MY WAY!","b"),(4.0,5.0,540,620,"I LOVE YOUR\nCOOKING, GRANDMA!","b"),
 (8.6,9.75,540,560,"MY DAD IS\nA PILOT!","b"),(19.0,20.2,540,1330,"Why don't you\never talk?","n"),
 (20.5,22.1,540,1330,"Because I'm scared\nI'll shrink too.","n"),(23.8,24.8,540,330,"MY DAD ISN'T\nA PILOT.","b"),
 (24.85,25.9,540,330,"HE LEFT WHEN\nI WAS FIVE.","b"),(28.9,30.3,540,330,"YOU'RE REALLY\nBRAVE.","b")]
HAND="/usr/share/fonts/truetype/google-fonts/ofl/patrickhand/PatrickHand-Regular.ttf"
if not os.path.exists(HAND):
    import glob; c=glob.glob("/usr/share/fonts/**/*Hand*.ttf",recursive=True)+glob.glob("/usr/share/fonts/**/*Comic*.ttf",recursive=True); HAND=c[0] if c else A
def bubble(d,x,y,text,k,kind):
    s=min(1,0.6+k*4)
    if kind=="n":
        f=ImageFont.truetype(HAND,int(84*s));lines=text.split("\n");w=max(f.getlength(l) for l in lines)+90*s;h=len(lines)*96*s+60*s
        d.rectangle([x-w/2+10,y-h+10,x+w/2+10,y+10],fill=(0,0,0,90))
        d.rectangle([x-w/2,y-h,x+w/2,y],fill=(255,251,225),outline=(150,140,110),width=3)
        for i in range(len(lines)+1): d.line([(x-w/2+20,y-h+30*s+i*96*s+78*s),(x+w/2-20,y-h+30*s+i*96*s+78*s)],fill=(170,200,235),width=2)
        for i,l in enumerate(lines): d.text((x,y-h+30*s+i*96*s),l,font=f,fill=(30,40,90),anchor="ma")
        return
    f=F(86*s);lines=text.split("\n");w=max(f.getlength(l) for l in lines)+80*s;h=len(lines)*100*s+50*s
    d.rounded_rectangle([x-w/2,y-h,x+w/2,y],radius=int(44*s),fill="white",outline="black",width=8)
    d.polygon([(x-30,y-5),(x+30,y-5),(x+10,y+60)],fill="white",outline="black");d.line([(x-26,y-4),(x+26,y-4)],fill="white",width=10)
    for i,l in enumerate(lines): d.text((x,y-h+25*s+i*100*s),l,font=f,fill="black",anchor="ma")
yy,xx=np.mgrid[0:H,0:W];vig=(1-0.55*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)).clip(0.35,1)[...,None].astype(np.float32)
p=subprocess.Popen(["ffmpeg","-v","error","-i",REC,"-t",str(END),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","v_.mp4"],stdin=subprocess.PIPE)
n=0
while True:
    r=p.stdout.read(W*H*3)
    if len(r)<W*H*3: break
    t=n/FPS;n+=1
    f=np.frombuffer(r,np.uint8).reshape(H,W,3)
    if 8.4<=t<10.6:   # flashback look
        g=f.astype(np.float32)@np.array([[0.393,0.349,0.272],[0.769,0.686,0.534],[0.189,0.168,0.131]],np.float32)
        f=np.clip(g*0.85*vig+10,0,255).astype(np.uint8)
    for cut in (2.3,3.9,5.8,8.4,10.6,13.3,17.4,22.3,26.0,28.2,31.6):   # quick flash-fade on cuts
        if cut<=t<cut+0.1: f=np.clip(f.astype(np.int16)+int(90*(1-(t-cut)/0.1)),0,255).astype(np.uint8)
    im=Image.fromarray(np.ascontiguousarray(f));d=ImageDraw.Draw(im,"RGBA")
    if 8.4<=t<10.6: d.text((W/2,230),"1 YEAR AGO",font=F(80),fill="white",stroke_width=8,stroke_fill="black",anchor="mm")
    for a,b,x,y,tx,kd in bubbles:
        if a<=t<b: bubble(d,x,y,tx,t-a,kd)
    w,k=cur_word(t)
    if w:
        sc=1.0+0.18*max(0,1-k/0.09); fz=int(140*sc)
        while F(fz).getlength(w)>960: fz-=4
        d.text((W/2,1560),w,font=F(fz),fill=(255,230,40) if w in KEY else "white",stroke_width=14,stroke_fill="black",anchor="mm")
    if t>=END-0.5: im=Image.blend(im,Image.new("RGB",(W,H)),min(1,(t-(END-0.5))/0.5))
    enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close();enc.wait()
def load(f,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",af,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
a=np.zeros(int(END*SR),np.float32); voice=np.zeros_like(a)
def add(buf,x,t0,vol):
    i=int(t0*SR);k=min(len(x),len(buf)-i);buf[i:i+k]+=x[:k]*vol
na=load("4cd5.wav","loudnorm=I=-19:TP=-3"); nb=load("3b22.wav","loudnorm=I=-19:TP=-3")
add(voice,na[:int(2.3*SR)],0,1); add(voice,na[int(2.6*SR):],5.8,1); add(voice,nb,17.4,1)
a+=voice
rng=np.random.default_rng(2)
from scipy.signal import butter,lfilter
def bwoop():
    tt=np.arange(int(0.45*SR))/SR;fr=1100*np.exp(-tt*6)+160;return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*4)
def whoosh():
    n=int(0.35*SR);x=rng.standard_normal(n);env=np.sin(np.linspace(0,np.pi,n))**2
    return lfilter(*butter(2,[300/(SR/2),3000/(SR/2)],btype="band"),x)*env*0.6
def chime():
    tt=np.arange(int(1.6*SR))/SR;return sum(np.sin(2*np.pi*f0*tt)*np.exp(-tt*(2.5+i))*0.3 for i,f0 in enumerate((1046,1318,1568,2093)))*np.minimum(1,tt*40)
def pop():
    tt=np.arange(int(0.12*SR))/SR;return (np.sin(2*np.pi*620*tt)*0.7+rng.standard_normal(len(tt))*0.3)*np.exp(-tt*40)
for t0 in (3.3,5.0,9.7): add(a,bwoop(),t0,0.13)
for t0 in (2.25,3.85,5.75,8.35,10.55,13.25,17.35,22.25,25.95,28.15,31.55): add(a,whoosh(),t0,0.09)
for b in bubbles: add(a,pop(),b[0],0.25)
add(a,chime(),27.0,0.22)
if MUSIC:
    mus=load(MUSIC,"loudnorm=I=-27")[:len(a)]
    env=np.convolve(np.abs(voice),np.ones(4800)/4800,mode="same");duck=np.convolve(np.where(env>0.01,0.55,1.0),np.ones(9600)/9600,mode="same")
    fade=np.minimum(1,np.arange(len(mus))/SR/0.5)*np.minimum(1,(len(a)-np.arange(len(mus)))/SR/0.8)
    a[:len(mus)]+=mus*duck[:len(mus)]*fade
(np.clip(a,-0.98,0.98)*32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i","v_.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i","a_.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart",OUT],check=True)
print("frames",n)
