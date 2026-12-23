"""FiveDownRanks long video (16:9 1920x1080 30fps): chapter cards with our own narration + full-frame Twitch/Kick clips.
python3 render_long.py spec.json out.mp4
spec: {"tts":"narr/", "items":[
  {"type":"card","num":"1","title":"LINE ONE","sub":"small line","bg":"clip.mp4","bg_t":3.0,"narr":"text"} ,
  {"type":"clip","src":"x.mp4","t":[a,b],"credit":"twitch.tv/kaicenat","blur":[[x,y,w,h],...],"bleep":[[a,b],...],"zoom":[cx,cy,z] optional}
 ]}
times in source seconds. Narration wavs are made by tts_long.py first (narr/NN.wav, name = index of the card)."""
import json,subprocess,sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=json.load(open(sys.argv[1]));OUT=sys.argv[2];W,H,FPS,SR=1920,1080,30,48000
G="/usr/share/fonts/truetype/google-fonts/ofl/";A=G+"anton/Anton-Regular.ttf"
WD=os.path.dirname(os.path.abspath(OUT))+"/segs";os.makedirs(WD,exist_ok=True)
def fit(t,p,s,m):
    while ImageFont.truetype(p,s).getlength(t)>m:s-=2
    return ImageFont.truetype(p,s)
def pcm(src,a,d):
    x=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(d),"-i",src,"-af","loudnorm=I=-16:TP=-2:LRA=11","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(x,np.int16).astype(np.float32)/32768
def fitlen(x,n):
    return x[:n] if len(x)>=n else np.pad(x,(0,n-len(x)))
segs=[];track=[]
for i,it in enumerate(S["items"]):
    seg=f"{WD}/{i:03d}.mp4"
    if it["type"]=="card":
        nw=f"{S['tts']}/{i:03d}.wav"
        na=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",nw,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
        d=len(na)/SR+0.9;n=int(round(d*FPS));d=n/FPS
        fr=subprocess.run(["ffmpeg","-v","error","-ss",str(it.get("bg_t",1)),"-i",it["bg"],"-frames:v","1","-vf","scale=1920:1080","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        open(f"{WD}/bg.png","wb").write(fr);bg=Image.open(f"{WD}/bg.png").convert("RGB").filter(ImageFilter.GaussianBlur(18))
        bg=Image.eval(bg,lambda v:int(v*0.42));d0=ImageDraw.Draw(bg)
        if it.get("num"):
            d0.text((W/2,300),f"CHAPTER {it['num']}" if it["num"]!="0" else "",font=ImageFont.truetype(A,70),fill=(60,255,20),stroke_width=5,stroke_fill="black",anchor="mm")
        d0.text((W/2,500),it["title"],font=fit(it["title"],A,170,1750),fill="white",stroke_width=9,stroke_fill="black",anchor="mm")
        if it.get("sub"):d0.text((W/2,690),it["sub"],font=fit(it["sub"],A,74,1650),fill=(255,215,0),stroke_width=5,stroke_fill="black",anchor="mm")
        bg.save(f"{WD}/card.png")
        z=f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
        subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-i",f"{WD}/card.png","-vf",z+",format=yuv420p","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","18",seg],check=True)
        x=np.zeros(n*SR//FPS,np.float32);k=int(0.35*SR);m=min(len(na),len(x)-k);x[k:k+m]=na[:m]*float(S.get("narr_gain",1.0))
    else:
        a,b=it["t"];d=b-a;n=int(round(d*FPS));d=n/FPS
        f=f"[0:v]fps={FPS},scale=1920:1080,setsar=1[v0]";last="v0"
        if "zoom" in it:
            cx,cy,zz=it["zoom"];w=int(1920/zz)//2*2;h=int(1080/zz)//2*2
            f+=f";[{last}]crop={w}:{h}:{max(0,min(1920-w,int(cx*1920-w/2)))}:{max(0,min(1080-h,int(cy*1080-h/2)))},scale=1920:1080[vz]";last="vz"
        for j,(X,Y,w,h) in enumerate(it.get("blur",[])):
            f+=f";[{last}]split[m{j}][c{j}];[c{j}]crop={w}:{h}:{X}:{Y},scale={max(2,w//40)}:{max(2,h//40)},scale={w}:{h}:flags=bicubic,boxblur=6[b{j}];[m{j}][b{j}]overlay={X}:{Y}[o{j}]";last=f"o{j}"
        if it.get("credit"):
            im=Image.new("RGBA",(W,H));dd=ImageDraw.Draw(im);t=it["credit"];fo=ImageFont.truetype(A,34)
            tw=fo.getlength(t);dd.rounded_rectangle((36,H-92,36+tw+40,H-38),12,fill=(0,0,0,150));dd.text((56,H-65),t,font=fo,fill="white",anchor="lm");im.save(f"{WD}/cr{i}.png")
            f+=f";[{last}][1:v]overlay=0:0:enable='lt(t,4)'[cr]";last="cr"
        cmd=["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(d+0.2),"-i",it["src"]]+(["-i",f"{WD}/cr{i}.png"] if it.get("credit") else [])
        subprocess.run(cmd+["-filter_complex",f+f";[{last}]format=yuv420p[out]","-map","[out]","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","19","-an",seg],check=True)
        x=fitlen(pcm(it["src"],a,d),n*SR//FPS);tt=np.arange(len(x))/SR+a
        for u,v in it.get("bleep",[]):
            mm=(tt>=u)&(tt<v);x=np.where(mm,.06*np.sin(2*np.pi*1000*tt),x).astype(np.float32)
        fl=int(0.012*SR);x[:fl]*=np.linspace(0,1,fl);x[-fl:]*=np.linspace(1,0,fl)
    segs.append(seg);track.append(x.astype(np.float32));print(i,it["type"],round(len(x)/SR,2),flush=True)
open(f"{WD}/list.txt","w").write("".join(f"file '{s}'\n" for s in segs))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{WD}/list.txt","-c","copy",f"{WD}/v.mp4"],check=True)
x=np.concatenate(track);(np.clip(x,-.98,.98)*32767).astype(np.int16).tofile(f"{WD}/a.raw")
subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","1","-i",f"{WD}/a.raw","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar",str(SR),f"{WD}/a.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{WD}/v.mp4","-i",f"{WD}/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-shortest","-movflags","+faststart",OUT],check=True)
# chapter times for the description
t=0;ch=[]
for it,x in zip(S["items"],track):
    if it["type"]=="card":ch.append((t,it["title"]))
    t+=len(x)/SR
json.dump(ch,open(OUT[:-4]+".chapters.json","w"));print("done",OUT,round(t,1))
