"""R7-style split Short (1080x1920): streamer clip on top half, our own animated visual on the bottom half,
big one-word captions on the seam, title on top. No music, clip's own audio, bleeps.
python3 split.py spec.json out.mp4
spec: {"title":["L1","L2"],"src":clip,"crop":[x,y,w,h] (source px, aspect ~1.125),"segs":[[a,b],...],
 "words":"words.json (faster-whisper [s,e,w])","skip":["fucking"],"bleep":[[a,b]],"bottom":"bottom.mp4","star":[[a,b,"*TEXT*"]]}"""
import json,subprocess,sys,os,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S=json.load(open(sys.argv[1]));OUT=sys.argv[2];W,H,FPS,SR=1080,1920,30,48000;HT=960
A="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
def fit(t,s,m):
    while ImageFont.truetype(A,s).getlength(t)>m:s-=2
    return ImageFont.truetype(A,s)
def rgba(draw_fn):
    im=Image.new("RGBA",(W,H));draw_fn(ImageDraw.Draw(im));a=np.asarray(im);return a[...,:3].astype(np.uint16),a[...,3:].astype(np.uint16)
def put(f,o):
    c,a=o;m=a[...,0]>0;ys,xs=np.where(m)
    if not len(ys):return
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;r=f[y0:y1,x0:x1]
    r[:]=((c[y0:y1,x0:x1]*a[y0:y1,x0:x1]+r*(255-a[y0:y1,x0:x1])+127)//255).astype(np.uint8)
T=rgba(lambda d:[d.text((W/2,y),t,font=fit(t,96,1000),fill=c,stroke_width=9,stroke_fill="black",anchor="mm") for t,y,c in ((S["title"][0],80,"white"),(S["title"][1],185,(60,255,20)))])
skip=set(S.get("skip",[]));ws=[]
for s,e,w in json.load(open(S["words"])):
    k=re.sub(r"[^\w']","",w).upper()
    if k and k.lower() not in skip:ws.append((s,e,k))
for i in range(len(ws)-1):ws[i]=(ws[i][0],min(max(ws[i][1],ws[i][0]+0.18),ws[i+1][0]),ws[i][2])
ws+= [tuple(x) for x in S.get("star",[])]
cache={}
def word(t):
    if t not in cache:cache[t]=rgba(lambda d:d.text((W/2,HT),t,font=fit(t,170,980),fill="white",stroke_width=13,stroke_fill="black",anchor="mm"))
    return cache[t]
X,Y,CWd,CHt=S["crop"]
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","v_.mp4"],stdin=subprocess.PIPE)
bot=subprocess.Popen(["ffmpeg","-v","error","-stream_loop","-1","-i",S["bottom"],"-vf",f"fps={FPS},scale={W}:{H-HT}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
track=[]
for a,b in S["segs"]:
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",S["src"],"-vf",f"fps={FPS},scale=1920:1080,crop={CWd}:{CHt}:{X}:{Y},scale={W}:{HT}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",S["src"],"-af","loudnorm=I=-15:TP=-1.5","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    tt=np.arange(len(x))/SR+a
    for u,v in S.get("bleep",[]):
        m=(tt>=u)&(tt<v);x=np.where(m,.05*np.sin(2*np.pi*1000*tt),x).astype(np.float32)
    n=0;fr=0
    while True:
        r=p.stdout.read(W*HT*3)
        if len(r)<W*HT*3:break
        t=a+n/FPS;n+=1;g=np.empty((H,W,3),np.uint8);g[:HT]=np.frombuffer(r,np.uint8).reshape(HT,W,3)
        g[HT:]=np.frombuffer(bot.stdout.read(W*(H-HT)*3),np.uint8).reshape(H-HT,W,3)
        put(g,T)
        for s,e,k in ws:
            if s<=t<e:put(g,word(k));break
        enc.stdin.write(g.tobytes())
    x=x[:int(n/FPS*SR)];fl=int(.01*SR);x[:fl]*=np.linspace(0,1,fl);x[-fl:]*=np.linspace(1,0,fl);track.append(x)
bot.kill();enc.stdin.close();enc.wait();x=np.concatenate(track);(np.clip(x,-.98,.98)*32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i","v_.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i","a_.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart",OUT],check=True);os.remove("v_.mp4");os.remove("a_.raw")
