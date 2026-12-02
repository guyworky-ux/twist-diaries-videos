# Gods04 - Pandora (retention style: fast cuts, camera kicks, word-by-word captions)
import cairo, math, json, random, sys, subprocess
from godsgfx import *

import numpy as np
from PIL import Image, ImageEnhance
IMG={}
def load(name,ct=0.0,cb=0.0):
    k=(name,ct,cb)
    if k in IMG: return IMG[k]
    im=Image.open(f"img/{name}.jpg").convert("RGB"); w,h=im.size
    im=im.crop((0,int(h*ct),w,int(h*(1-cb))))
    # cinematic grade: a bit darker, more contrast, warm
    im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Brightness(im).enhance(0.86); im=ImageEnhance.Color(im).enhance(1.08)
    a=np.asarray(im).astype(np.float32); a[...,0]*=1.04; a[...,2]*=0.92
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); IMG[k]=im; return im
def draw_img(cr,name,t,a,b,z0=1.05,z1=1.18,px0=0.5,px1=0.5,py0=0.5,py1=0.5,ct=0.0,cb=0.0):
    im=load(name,ct,cb); w,h=im.size; f=ease((t-a)/max(0.01,b-a))
    z=lerp(z0,z1,f); px=lerp(px0,px1,f); py=lerp(py0,py1,f)
    s0=max(W/w,H/h)*z; cw=W/s0; ch=H/s0
    x0=(w-cw)*px; y0=(h-ch)*py
    fr=im.transform((W,H),Image.EXTENT,(x0,y0,x0+cw,y0+ch),Image.BILINEAR)
    arr=np.dstack([np.asarray(fr)[...,::-1],np.full((H,W),255,np.uint8)]).copy()
    surf=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,W,H)
    cr.set_source_surface(surf,0,0); cr.paint()
def img_shot(name,label=None,lab_col=(1,1,1),**kw):
    def fn(cr,t,a,b):
        draw_img(cr,name,t,a,b,**kw)
        g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgba(0,0,0,0,0.45); g.add_color_stop_rgba(0.35,0,0,0,0); g.add_color_stop_rgba(0.6,0,0,0,0.1); g.add_color_stop_rgba(1,0,0,0,0.6)
        cr.set_source(g); cr.paint()
        if label: text_center(cr,label,400,120 if len(label)<12 else 78,fill=lab_col,sw=12,a=ease((t-a)/0.2))
    fn.__name__="img_"+name; return fn
FPS=30
TM=json.load(open("timing.json")); L=TM["lines"]; TOTAL=TM["total"]
GOLD=(1,0.78,0.25); KR=(0,0,0)
STORM=[(0,(0.02,0.03,0.07)),(0.6,(0.08,0.09,0.16)),(1,(0.02,0.02,0.04))]
def LS(i,f=0.0): a,b=L[i]["start"],L[i]["end"]; return a+(b-a)*f

# ---- word timings (char-weighted, punctuation pauses) ----
WORDS=[]
for li,ln in enumerate(L):
    ws=ln["text"].split(); wt=[len(w)+(4 if w[-1] in ".?!" else 2 if w[-1] in ",:" else 1) for w in ws]
    tot=sum(wt); t=ln["start"]; d=ln["end"]-ln["start"]
    for w,x in zip(ws,wt): dd=d*x/tot; WORDS.append([t,t+dd,w,li]); t+=dd
# group into chunks of <=3 words, break on punctuation
CHUNKS=[]; cur=[]
for w in WORDS:
    cur.append(w)
    if len(cur)>=3 or w[2][-1] in ".,?!:" : CHUNKS.append(cur); cur=[]
if cur: CHUNKS.append(cur)
def wtime(li,word):
    for w in WORDS:
        if w[3]==li and w[2].strip(".,?!").lower()==word.lower(): return w[0]
    return LS(li)

def caption(cr,t):
    for ch in CHUNKS:
        a=ch[0][0]; b=ch[-1][1]
        if a<=t<b+0.08:
            pop=ease((t-a)/0.08); sz=96*(0.88+0.12*pop)
            cr.select_font_face("DejaVu Sans",0,1); cr.set_font_size(sz)
            words=[w[2].upper().rstrip(",") for w in ch]
            sp=cr.text_extents(" ").x_advance
            widths=[cr.text_extents(w).x_advance for w in words]; tw=sum(widths)+sp*(len(words)-1)
            if tw>W-100: sz*= (W-100)/tw; cr.set_font_size(sz); sp=cr.text_extents(" ").x_advance; widths=[cr.text_extents(w).x_advance for w in words]; tw=sum(widths)+sp*(len(words)-1)
            x=W/2-tw/2; y=1300
            for w,wd,info in zip(words,widths,ch):
                active=info[0]<=t<info[1]
                cr.move_to(x,y); cr.text_path(w)
                cr.set_source_rgb(0,0,0); cr.set_line_width(16); cr.set_line_join(1); cr.stroke_preserve()
                cr.set_source_rgb(*(GOLD if active else (1,1,1))); cr.fill()
                x+=wd+sp
            return

def cam(cr,t,t0,t1,z0=1.0,z1=1.12,cx=W/2,cy=H/2,shake=0):
    f=ease((t-t0)/max(0.01,t1-t0)); z=lerp(z0,z1,f); sx=sy=0
    if shake: sx=math.sin(t*53)*shake; sy=math.cos(t*41)*shake
    cr.translate(cx+sx,cy+sy); cr.scale(z,z); cr.translate(-cx,-cy)
def flash(t,times,dur=0.18): return max([max(0,1-(t-x)/dur) for x in times if t>=x] or [0])


def grad_over(cr,top=0.45,bot=0.6):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgba(0,0,0,0,top); g.add_color_stop_rgba(0.35,0,0,0,0); g.add_color_stop_rgba(0.6,0,0,0,0.1); g.add_color_stop_rgba(1,0,0,0,bot); cr.set_source(g); cr.paint()
def s_hook(cr,t,a,b):
    lt=t-a; m=a+(b-a)*0.5
    if t<m: draw_img(cr,"open",t,a,m,1.0,1.35,0.3,0.15,0.4,0.33)
    else: draw_img(cr,"rossetti",t,m,b,1.6,1.9,0.5,0.5,0.22,0.24)
    grad_over(cr,0.5,0.5); embers(cr,t,seed=3,n=50,rise=200)
    s=ease(lt/0.15); text_center(cr,"THE FIRST WOMAN",1150,96*lerp(1.5,1,s),sw=14,a=s)
    text_center(cr,"WAS A PUNISHMENT",1300,100*lerp(1.5,1,s),fill=(1,0.3,0.2),sw=14,a=s)
S_PROM=img_shot("prometheus","PROMETHEUS",GOLD,z0=1.0,z1=1.2,px0=0.5,px1=0.6,py0=0.35,py1=0.45)
S_FORGE=img_shot("forge","HEPHAESTUS",(1,0.7,0.4),z0=1.1,z1=1.3,px0=0.3,px1=0.4,py0=0.3,py1=0.4)
GODS=[("Athena","ATHENA",(0.8,0.9,1)),("Aphrodite","APHRODITE",(1,0.6,0.75)),("Hermes","HERMES",GOLD)]
def s_gifts(cr,t,a,b):
    lt=t-a
    draw_img(cr,"rossetti",t,a,b,1.25,1.45,0.5,0.5,0.15,0.25)
    cr.set_source_rgba(0,0,0,0.45); cr.paint()
    for i,(w,n,c) in enumerate(GODS):
        st=wtime(2,w.rstrip(","))
        if t>st:
            al=ease((t-st)/0.12); text_center(cr,n,420+i*190,lerp(160,110,al),fill=c,sw=12,a=al)
S_NAME=img_shot("rossetti","PANDORA",GOLD,z0=1.15,z1=1.0,py0=0.2,py1=0.3)
def s_epi(cr,t,a,b):
    lt=t-a
    vgrad(cr,[(0,(0.05,0.04,0.1)),(0.6,(0.22,0.12,0.12)),(1,(0.03,0.02,0.02))]); stars(cr,t,150,seed=6)
    cr.save(); cam(cr,t,a,b,1.0,1.15,cy=1300)
    temple(cr,W/2,1700,900,700,(0.07,0.05,0.06))
    human(cr,W*0.3,1750,700,KR,beard=True,t=t); human(cr,W*0.7,1750,640,KR,pose="reach",t=t)
    radial(cr,W*0.55,1180,170+20*math.sin(t*5),GOLD,0.55); cr.restore()
    text_center(cr,"EPIMETHEUS",400,130,fill=(1,0.85,0.6),sw=12,a=ease(lt/0.2))
    tw=wtime(4,"never")
    if t>tw: al=ease((t-tw)/0.15); text_center(cr,"“NEVER ACCEPT",560,70,fill=(1,0.4,0.3),sw=8,a=al); text_center(cr,"A GIFT FROM ZEUS”",650,70,fill=(1,0.4,0.3),sw=8,a=al)
def s_accept(cr,t,a,b):
    draw_img(cr,"rossetti",t,a,b,1.7,2.0,0.55,0.55,0.62,0.6)
    grad_over(cr); text_center(cr,"HE ACCEPTED.",420,120,fill=(1,1,1),sw=12,a=ease((t-a)/0.15))
def s_jar(cr,t,a,b):
    lt=t-a
    draw_img(cr,"vase",t,a,b,1.05,1.35,0.4,0.55,0.25,0.6)
    grad_over(cr)
    tn=wtime(5,"never")
    if t>tn: text_center(cr,"NEVER OPEN IT.",400,120,fill=(1,0.35,0.25),sw=12,a=ease((t-tn)/0.12))
def s_open(cr,t,a,b):
    draw_img(cr,"open",t,a,b,1.6,2.1,0.2,0.18,0.3,0.31)
    fl=flash(t,[a+0.05],0.3); cr.set_source_rgba(1,0.95,0.8,fl*0.6); cr.paint()
EVILS=[("sickness","SICKNESS"),("toil","TOIL"),("evil","EVIL")]
def s_evils(cr,t,a,b):
    lt=t-a
    draw_img(cr,"open",t,a,b,1.3,1.1,0.15,0.2,0.32,0.3)
    cr.set_source_rgba(0.12,0,0,0.55+0.1*math.sin(t*9)); cr.paint()
    cr.save(); cam(cr,t,a,b,1.0,1.1,shake=4)
    clouds(cr,t,700,(0.05,0.02,0.03),0.75,seed=12,n=18,speed=160); clouds(cr,t,300,(0.1,0.03,0.03),0.6,seed=5,n=14,speed=-120)
    embers(cr,t,seed=9,n=120,rise=420,col=(1,0.3,0.1)); cr.restore()
    for i,(w,n) in enumerate(EVILS):
        st=wtime(7,w)
        if t>st: al=ease((t-st)/0.1); text_center(cr,n,420+i*170,lerp(170,120,al),fill=(1,0.25,0.2) if i==2 else (1,1,1),sw=12,a=al)
def s_hope(cr,t,a,b):
    lt=t-a; th=wtime(8,"Hope")
    draw_img(cr,"open",t,a,b,1.5,1.7,0.15,0.18,0.3,0.31)
    cr.set_source_rgba(0,0,0,0.6); cr.paint()
    if t>th:
        g=ease((t-th)/0.6); radial(cr,W*0.3,880,lerp(50,520,g),(1,0.85,0.45),0.75*g)
        text_center(cr,"HOPE",420,lerp(240,180,g),fill=GOLD,sw=14,a=g)
def s_crazy(cr,t,a,b):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.6,0.4,0.1),0.35)
    text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
def s_notbox(cr,t,a,b):
    lt=t-a; tb=wtime(10,"box")
    draw_img(cr,"rossetti",t,a,b,1.9,2.2,0.55,0.55,0.62,0.62); grad_over(cr)
    if t>tb:
        al=ease((t-tb)/0.12); cr.set_source_rgba(1,0.15,0.1,al); cr.set_line_width(36); cr.set_line_cap(1)
        cr.move_to(W/2-300,680); cr.line_to(W/2+300,1280); cr.move_to(W/2+300,680); cr.line_to(W/2-300,1280); cr.stroke()
        text_center(cr,"NOT A BOX",420,140,fill=(1,1,1),sw=12,a=al)
def s_pithos(cr,t,a,b):
    lt=t-a
    draw_img(cr,"pithos",t,a,b,1.25,1.05,0.5,0.5,0.35,0.4)
    grad_over(cr,0.55,0.6)
    text_center(cr,"PITHOS",330,170,fill=GOLD,sw=14,a=ease(lt/0.15))
    text_center(cr,"A REAL ONE · KNOSSOS, CRETE",470,52,fill=(1,1,1),sw=7,a=ease((lt-0.4)/0.3) if lt>0.4 else 0)
def s_erasmus(cr,t,a,b):
    lt=t-a; tm=wtime(11,"translation")
    draw_img(cr,"erasmus",t,a,b,1.0,1.2,0.6,0.7,0.25,0.3); grad_over(cr,0.55,0.6)
    if t<tm:
        text_center(cr,"ERASMUS",360,150,fill=(1,1,1),sw=12,a=ease(lt/0.2)); text_center(cr,"1500s",500,90,fill=GOLD,sw=10,a=ease((lt-0.3)/0.2) if lt>0.3 else 0)
    else:
        al=ease((t-tm)/0.15)
        text_center(cr,"PITHOS = JAR",360,100,fill=(1,1,1),sw=10,a=al)
        text_center(cr,"PYXIS = BOX",500,100,fill=(1,0.35,0.25),sw=10,a=ease((t-tm-0.5)/0.15) if t>tm+0.5 else 0)
def wexact(li,word):
    for w in WORDS:
        if w[3]==li and w[2].strip(".,?!")==word: return w[0]
    return LS(li)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(1,0.45),S_PROM),(LS(1,0.45),LS(2),S_FORGE),(LS(2),LS(3),s_gifts),(LS(3),LS(4),S_NAME),
     (LS(4),wtime(4,"He"),s_epi),(wtime(4,"He"),LS(5),s_accept),(LS(5),LS(6),s_jar),(LS(6),LS(7),s_open),(LS(7),LS(8),s_evils),
     (LS(8),LS(9),s_hope),(LS(9),LS(10),s_crazy),(LS(10),wexact(10,"It"),s_notbox),(wexact(10,"It"),LS(11),s_pithos),(LS(11),99,s_erasmus)]
SHOTS=build()

def outro(cr,t):
    o=TOTAL-3.0
    if t<o: return
    a=ease((t-o)/0.3); cr.set_source_rgba(0,0,0,0.5*a); cr.paint()
    text_center(cr,"FOLLOW",820,150,fill=(1,1,1),sw=14,a=a); text_center(cr,"FOR MORE GODS",1000,120,fill=GOLD,sw=12,a=a)
    bolt(cr,W/2-200,1080,W/2+200,1110,seed=int(t*8),width=5,a=a*0.8,branches=0)

def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); cr=cairo.Context(s)
    # camera kick on every caption chunk (constant motion)
    tk=max([c[0][0] for c in CHUNKS if c[0][0]<=t] or [-9]); kz=1+0.035*math.exp(-(t-tk)*9)
    cr.save(); cr.translate(W/2,H/2); cr.scale(kz,kz); cr.translate(-W/2,-H/2)
    for a,b,fn in SHOTS:
        if a<=t<b: fn(cr,t,a,b); break
    cr.restore()
    for a,b,fn in SHOTS[1:]:
        if a<=t<a+0.16:
            k=1-(t-a)/0.16; s.flush(); arr=np.ndarray((H,W,4),np.uint8,s.get_data())
            sh=int(220*k); acc=np.zeros((H,W,3),np.float32)
            for j in range(8): acc+=np.roll(arr[...,:3],int(sh*j/7)-sh,axis=1)
            arr[...,:3]=(acc/8).astype(np.uint8); s.mark_dirty()
    vignette(cr); grain(cr,t)
    if L[0]["end"]<=t<TOTAL-3.0: caption(cr,t)
    outro(cr,t); return s

def cuts():
    h=[[a,"whoosh"] for a,b,f in SHOTS[1:]]
    h+=[[0.02,"big"],[LS(6),"big"],[wtime(8,"slammed"),"boom"],[wtime(8,"Hope"),"boom"],[LS(9),"riser"],[LS(10),"big"],[wtime(10,"box"),"boom"],[wtime(11,"translation"),"boom"]]
    json.dump(h,open("cuts.json","w"))

if __name__=="__main__":
    if sys.argv[1]=="cuts": cuts()
    elif sys.argv[1]=="still":
        for tt in sys.argv[2:]: frame(float(tt)).write_to_png(f"qa_{float(tt):05.1f}.png")
    else:
        i0,i1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(i0,i1): p.stdin.write(bytes(frame(i/FPS).get_data()))
        p.stdin.close(); p.wait()
