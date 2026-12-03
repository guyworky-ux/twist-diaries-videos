# Gods05 - Loki, Sif and the short handle of Mjolnir (retention style: fast cuts, camera kicks, word-by-word captions)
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

def F(fx,z):  # crop offset so that fraction fx is centred at zoom z
    cw=1/z; return min(1,max(0,(fx-cw/2)/(1-cw))) if z>1.001 else 0.5
def foc(name,t,a,b,fx0,fy0,z0,fx1,fy1,z1):
    draw_img(cr_g[0],name,t,a,b,z0,z1,F(fx0,z0),F(fx1,z1),F(fy0,z0),F(fy1,z1))
cr_g=[None]
def shot(name,fx0,fy0,z0,fx1,fy1,z1,texts=(),dark=0.0,red=None):
    # texts: list of (word_trigger_or_None,(line,word),txt,y,size,col)
    def fn(cr,t,a,b):
        cr_g[0]=cr; foc(name,t,a,b,fx0,fy0,z0,fx1,fy1,z1); grad_over(cr,0.5,0.6)
        if dark: cr.set_source_rgba(0,0,0,dark); cr.paint()
        if red:
            tr=wtime(*red)
            if t>tr: cr.set_source_rgba(0.6,0,0,0.35*max(0,1-(t-tr)/0.5)+0.12); cr.paint()
        for trig,txt,y,sz,col in texts:
            st=a if trig is None else wtime(*trig)
            if t>=st: al=ease((t-st)/0.15); text_center(cr,txt,y,sz*lerp(1.3,1,al),fill=col,sw=12,a=al)
    fn.__name__="shot_"+name; return fn
RED=(1,0.3,0.22); WH=(1,1,1)
def s_hook(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("thor",t,a,b,0.45,0.12,1.5,0.47,0.2,1.15); grad_over(cr,0.5,0.5)
    fl=flash(t,[a+0.05,a+0.9],0.25); cr.set_source_rgba(0.9,0.95,1,fl*0.5); cr.paint()
    bolt(cr,W*0.2,0,W*0.45,700,seed=int(t*10),width=6,a=0.6*fl)
    s=ease(lt/0.15); text_center(cr,"THOR'S HAMMER",1120,104*lerp(1.5,1,s),sw=14,a=s)
    s2=ease((lt-0.6)/0.15) if lt>0.6 else 0; text_center(cr,"HAS A FLAW",1280,120*lerp(1.5,1,s2),fill=RED,sw=14,a=s2)
S_FAULT=shot("loki",0.65,0.22,2.6,0.65,0.2,3.0,[(None,"LOKI'S FAULT",420,120,RED)])
S_SIF=shot("sif",0.93,0.07,3.0,0.55,0.3,1.4,[(None,"LOKI",420,120,WH),((1,"Sif"),"SIF",560,130,GOLD)])
S_CUT=shot("sif",0.62,0.55,1.8,0.62,0.6,2.2,[((1,"cut"),"SNIP!",420,150,RED)],red=(1,"cut"))
S_RAGE=shot("thor",0.48,0.21,2.4,0.48,0.2,2.9,[(None,"THOR",400,140,GOLD),((2,"bone"),"EVERY BONE",560,110,RED)])
S_GOLD=shot("goldhair",0.6,0.4,1.1,0.5,0.35,1.35,[((2,"gold"),"REAL GOLD",420,130,GOLD)])
S_COCKY=shot("forge",0.88,0.12,2.6,0.85,0.15,2.0,[((3,"cocky"),"COCKY",420,150,GOLD)])
S_BET=shot("loki",0.65,0.25,2.0,0.65,0.2,2.6,[(None,"HE BET",400,130,WH),((3,"head"),"HIS HEAD",560,140,RED)])
S_FORGE=shot("forge",0.5,0.45,1.1,0.5,0.5,1.3,[(None,"BROKKR & EITRI",400,96,GOLD)])
S_FORGE2=shot("forge",0.3,0.45,1.8,0.55,0.4,2.2,[((4,"bet"),"CHALLENGE ACCEPTED",420,80,WH)])
S_FLY=shot("fly",0.07,0.09,4.0,0.2,0.2,2.5,[(None,"A FLY",400,140,WH)])
S_BITE=shot("fly",0.25,0.45,1.6,0.42,0.6,2.2,[((5,"bellows"),"THE BELLOWS",420,110,GOLD)])
S_EYE=shot("fly",0.42,0.61,2.6,0.42,0.62,3.6,[((6,"eyelid"),"THE EYELID",420,130,RED)],red=(6,"eyelid"))
S_LETGO=shot("forge",0.6,0.5,1.4,0.55,0.56,2.0,[((6,"go"),"ONE SECOND",420,120,WH)])
def s_mjolnir(cr,t,a,b):
    cr_g[0]=cr; lt=t-a; th=wtime(7,"handle")
    foc("forge",t,a,b,0.55,0.55,2.0,0.56,0.57,3.0); grad_over(cr,0.5,0.6)
    radial(cr,W*0.5,H*0.55,300+30*math.sin(t*6),GOLD,0.35)
    text_center(cr,"MJOLNIR",400,170,fill=GOLD,sw=14,a=ease(lt/0.15))
    if t>th: al=ease((t-th)/0.12); text_center(cr,"HANDLE TOO SHORT",560,92,fill=RED,sw=10,a=al)
S_BEST=shot("thor",0.43,0.1,2.0,0.45,0.15,1.4,[(None,"GREATEST",400,130,GOLD),(None,"TREASURE",540,130,GOLD)])
S_LOST=shot("goldhair",0.48,0.3,2.2,0.48,0.3,2.6,[((8,"lost"),"LOKI LOST",420,140,RED)])
def s_crazy(cr,t,a,b):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.6,0.4,0.1),0.35)
    text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
def s_neck(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("loki",t,a,b,0.65,0.2,2.2,0.65,0.24,2.8); grad_over(cr,0.55,0.6)
    th=wtime(10,"head"); tn=wtime(10,"neck")
    if t>th: al=ease((t-th)/0.12); text_center(cr,"HEAD: YES",400,130,fill=(0.5,1,0.5),sw=12,a=al)
    if t>tn: al=ease((t-tn)/0.12); text_center(cr,"NECK: NO",560,130,fill=RED,sw=12,a=al)
def s_sewn(cr,t,a,b):
    cr_g[0]=cr; lt=t-a; ts=wtime(11,"sewed")
    foc("loki",t,a,b,0.66,0.22,3.4,0.66,0.23,4.2); grad_over(cr,0.55,0.6)
    cr.set_source_rgba(0,0,0,0.35); cr.paint()
    if t>ts:
        n=min(7,int((t-ts)/0.12)+1); cr.set_line_cap(1)
        for k in range(n):
            x=W/2-240+k*80
            for col,lw in [((0,0,0),22),((0.75,0.1,0.08),11)]:
                cr.set_source_rgb(*col); cr.set_line_width(lw); cr.move_to(x-22,890); cr.line_to(x+22,1010); cr.stroke()
        cr.set_source_rgba(0.75,0.1,0.08,1); cr.set_line_width(8); cr.move_to(W/2-280,950); cr.line_to(W/2-280+min(560,(t-ts)*700),950); cr.stroke()
        text_center(cr,"LIPS SEWN",380,140,fill=RED,sw=12,a=ease((t-ts)/0.15))
        text_center(cr,"SHUT",540,160,fill=WH,sw=12,a=ease((t-ts-0.3)/0.15) if t>ts+0.3 else 0)
def wexact(li,word):
    for w in WORDS:
        if w[3]==li and w[2].strip(".,?!")==word: return w[0]
    return LS(li)
def build():
    return [(0,wexact(0,"And"),s_hook),(wexact(0,"And"),LS(1),S_FAULT),(LS(1),wtime(1,"cut"),S_SIF),(wtime(1,"cut"),LS(2),S_CUT),
     (LS(2),wtime(2,"so"),S_RAGE),(wtime(2,"so"),LS(3),S_GOLD),(LS(3),wexact(3,"He"),S_COCKY),(wexact(3,"He"),LS(4),S_BET),(LS(4),wtime(4,"took"),S_FORGE),(wtime(4,"took"),LS(5),S_FORGE2),
     (LS(5),wtime(5,"trying"),S_FLY),(wtime(5,"trying"),LS(6),S_BITE),(LS(6),wtime(6,"and"),S_EYE),(wtime(6,"and"),LS(7),S_LETGO),
     (LS(7),LS(8),s_mjolnir),(LS(8),wexact(8,"Loki"),S_BEST),(wexact(8,"Loki"),LS(9),S_LOST),(LS(9),LS(10),s_crazy),
     (LS(10),LS(11),s_neck),(LS(11),99,s_sewn)]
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
    h+=[[0.02,"big"],[wtime(1,"cut"),"boom"],[wtime(3,"head"),"boom"],[wtime(6,"eyelid"),"boom"],[wtime(7,"handle"),"boom"],[LS(9),"riser"],[LS(10),"big"],[wtime(10,"neck"),"boom"],[wtime(11,"sewed"),"big"]]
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
