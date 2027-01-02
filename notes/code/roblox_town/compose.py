import json, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SR=1080,1920,30,48000; END=25.6; T0=11.6
A="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F=lambda s: ImageFont.truetype(A,int(s))
words=[(a,b,t.strip()) for a,b,t in json.load(open("long1.words.json"))]
groups=[];cur=[]
for a,b,w in words:
    cur.append((a,b,w))
    if len(cur)==3 or w.endswith((".",",","!","?")): groups.append(cur);cur=[]
if cur: groups.append(cur)
def caption(t):
    for g in groups:
        if g[0][0]<=t<g[-1][1]+0.15: return " ".join(w for _,_,w in g).upper().replace("HUS.","HUSS.")
bubbles=[(0.9,1.75,720,430,"I'M 25"),(2.75,4.2,700,440,"HOMEWORK\nIS FUN!"),(5.65,7.1,700,400,"THIS WON'T\nHURT A BIT"),(8.7,10.15,720,430,"THE SHOT\nWON'T HURT"),(11.55,13.45,720,430,"I LOVE YOUR\nHAIRCUT"),(15.25,17.15,540,370,"FREE PIZZA\nFOR EVERYONE!")]
def bubble(d,x,y,text):
    f=F(74);lines=text.split("\n");w=max(f.getlength(l) for l in lines)+80;h=len(lines)*88+50
    x=min(max(x,w/2+20),W-w/2-20)
    d.rounded_rectangle([x-w/2,y-h,x+w/2,y],radius=44,fill="white",outline="black",width=8)
    d.polygon([(x-34,y-5),(x+34,y-5),(x+60,y+70)],fill="white",outline="black");d.line([(x-30,y-4),(x+30,y-4)],fill="white",width=10)
    for i,l in enumerate(lines): d.text((x,y-h+25+i*88),l,font=F(74),fill="black",anchor="ma")
# decode the recording segment: crop viewport, rotate, crop top 9:16, scale
vf="crop=1452:688:286:155,transpose=2,crop=688:1223:0:0,scale=1080:1920:flags=lanczos,fps=30"
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(T0),"-t",str(END),"-i","rec2.mp4","-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","v_.mp4"],stdin=subprocess.PIPE)
n=0
while True:
    r=p.stdout.read(W*H*3)
    if len(r)<W*H*3: break
    t=n/FPS;n+=1
    f=np.frombuffer(r,np.uint8).reshape(H,W,3)
    if False:   # digital close-up on the tiny mom (post zoom)
        z=1.9;cx,cy=870,560
        M=np.float32([[z,0,W/2-cx*z],[0,z,H*0.45-cy*z]]);M[0,2]=min(0,max(W-W*z,M[0,2]));M[1,2]=min(0,max(H-H*z,M[1,2]))
        f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
    im=Image.fromarray(f);d=ImageDraw.Draw(im)
    for a,b,x,y,tx in bubbles:
        if a<=t<b: bubble(d,x,y,tx)
    c=caption(t)
    if c:
        fz=118
        while F(fz).getlength(c)>980: fz-=4
        d.text((W/2,1640),c,font=F(fz),fill="white",stroke_width=12,stroke_fill="black",anchor="mm")
    enc.stdin.write(im.tobytes())
enc.stdin.close();enc.wait()
nar=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","long1.mp3","-af","loudnorm=I=-15:TP=-1.5","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
a=np.zeros(int(END*SR),np.float32);a[:len(nar)]+=nar[:len(a)]
def bwoop(t0,vol=0.22):
    dd=0.42;tt=np.arange(int(dd*SR))/SR;fr=900*np.exp(-tt*5)+180
    x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*4)*vol;i=int(t0*SR);k=min(len(x),len(a)-i);a[i:i+k]+=x[:k]
for t0 in [1.75,4.2,7.1,10.15,13.45,17.15,22.05]: bwoop(t0)
(np.clip(a,-0.98,0.98)*32767).astype(np.int16).tofile("a_.raw")
subprocess.run(["ffmpeg","-v","error","-y","-i","v_.mp4","-f","s16le","-ar",str(SR),"-ac","1","-i","a_.raw","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-movflags","+faststart","roblox_town.mp4"],check=True)
print(n)
