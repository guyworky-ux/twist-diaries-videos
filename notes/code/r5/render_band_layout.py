import json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;A="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F=lambda s:ImageFont.truetype(A,s)
def fit(t,s,m):
    while F(s).getlength(t)>m:s-=2
    return F(s)
LIST=["LIE DETECTOR","CLIXMAS SIGN","ONE ARM SHOT","JET SKI"]
def base(rev,cap):
    im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im)
    f=fit("FUNNIEST LACY",150,940);x=(W-f.getlength("FUNNIEST LACY"))/2
    for w,c in(("FUNNIEST ","white"),("LACY",(255,45,45))):
        d.text((x,170),w,font=f,fill=c,stroke_width=9,stroke_fill="black",anchor="lm");x+=f.getlength(w)
    d.text((W/2,300),"STREAM MOMENTS",font=F(92),fill="white",stroke_width=8,stroke_fill="black",anchor="mm")
    col=[(255,210,0),(215,215,225),(230,140,60),"white"]
    for i in range(4):
        y=420+i*78
        d.text((90,y),f"{i+1}.",font=F(62),fill=col[i],stroke_width=6,stroke_fill="black",anchor="lm")
        if 4-i<=rev:d.text((170,y),LIST[i],font=F(54),fill="white" if 4-i<rev else (255,230,0),stroke_width=6,stroke_fill="black",anchor="lm")
    d.text((W/2,1590),cap,font=fit(cap,64,W-90),fill="white",stroke_width=7,stroke_fill="black",anchor="mm")
    return im
def pop(t):
    im=Image.new("RGBA",(W,H));ImageDraw.Draw(im).text((W/2,1455),t,font=fit(t,96,W-120),fill=(255,230,0),stroke_width=10,stroke_fill="black",anchor="mm");return im
def run(c):
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode:print(r.stderr[-2500:]);sys.exit(1)
S=json.load(open("spec.json"));out=[]
for i,s in enumerate(S):
    ss,to=s["t"];D=round(to-ss,3);x,y,w,h=s["crop"];fh=int(1080*h/w/2)*2;fy=735+(800-fh)//2
    base(s["rev"],s["cap"]).save(f"o{i}.png");L=[(f"o{i}.png",0,99)]
    for j,(a,b,t) in enumerate(s.get("pop",[])):
        pop(t).save(f"o{i}_{j}.png");L.append((f"o{i}_{j}.png",a-ss,b-ss))
    inp=["-ss",str(ss),"-t",str(D),"-i",f"c/{s['src']}.mp4"]
    for p,_,_ in L:inp+=["-loop","1","-r","30","-t",str(D),"-i",p]
    pre="[0:v]fps=30,setpts=PTS-STARTPTS"
    if s.get("blur"):
        bx,by,bw,bh=s["blur"];pre+=f"[q];[q]split[q1][q2];[q2]crop={bw}:{bh}:{bx}:{by},boxblur=22:3[q3];[q1][q3]overlay={bx}:{by}"
    z=s.get("zoom");ze="1"
    if z:ze=f"(1+{z[2]-1:.3f}*min(1,max(0,(t-{z[0]-ss:.2f})/0.12))*lt(t,{z[1]-ss:.2f}))"
    fc=(pre+f",crop={w}:{h}:{x}:{y},split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,eq=brightness=-0.22,scale=1080:1920[bg];"
        f"[b]scale=w='trunc(1080*{ze}/2)*2':h='trunc({fh}*{ze}/2)*2':eval=frame:flags=lanczos,eq=saturation=1.15:brightness={s.get('br',0)}[fz];color=black:s=1080x{fh}:r=30:d={D}[cv];[cv][fz]overlay=x='(W-w)/2':y='(H-h)*0.45':eval=frame:shortest=1[fg];[bg][fg]overlay=0:{fy}[v0]")
    for k,(p,a,b) in enumerate(L):fc+=f";[v{k}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{k+1}]"
    af="[0:a]aresample=48000,asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-2,aresample=48000"
    bl=[(a-ss,b-ss) for a,b in s.get("bleep",[])]
    for a,b in bl:af+=f",volume=0:enable='between(t,{a:.2f},{b:.2f})'"
    ex="+".join(f"between(t,{a:.2f},{b:.2f})" for a,b in bl) or "0"
    hit="+0.55*sin(2*PI*62*t)*exp(-9*t)" if s.get("hit") else ""
    fc+=f";{af}[a0];aevalsrc='0.16*sin(2*PI*1000*t)*({ex}){hit}':s=48000:d={D}[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0[au]"
    run(["ffmpeg","-v","error","-y"]+inp+["-filter_complex",fc,"-map",f"[v{len(L)}]","-map","[au]","-t",str(D),"-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",f"s{i}.mp4"]);out.append(f"s{i}.mp4")
im=Image.new("RGBA",(W,H),(0,0,0,165));d=ImageDraw.Draw(im)
for t,y,c,z in(("WHICH ONE",760,"white",130),("GOT YOU? 1-4",910,"white",130),("FOLLOW FOR PART 2",1090,(255,215,0),110)):d.text((W/2,y),t,font=F(z),fill=c,stroke_width=10,stroke_fill="black",anchor="mm")
im.save("e.png")
run(["ffmpeg","-v","error","-y","-i","s0.mp4","-i","e.png","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-filter_complex","[0:v]trim=end_frame=1,loop=-1:1,trim=duration=1.5,setpts=N/30/TB[b];[b][1:v]overlay[v]","-map","[v]","-map","2:a","-t","1.5","-r","30","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","se.mp4"]);out.append("se.mp4")
open("li.txt","w").write("".join(f"file '{o}'\n" for o in out))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","li.txt","-c:v","copy","-af","loudnorm=I=-16:TP=-1.5","-ar","48000","-c:a","aac","-b:a","192k","-movflags","+faststart","lacy.mp4"])
