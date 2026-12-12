# Gods13 - The binding of Fenrir (Snorri, Prose Edda, Gylfaginning 34 & 51)
import cairo, math, json, random, sys, subprocess
from godsgfx import *

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
IMG={}
TINT={'tempesta'}
def load(name,ct=0.0,cb=0.0):
    k=(name,ct,cb)
    if k in IMG: return IMG[k]
    im=Image.open(f"img/{name}.jpg").convert("RGB"); w,h=im.size
    im=im.crop((0,int(h*ct),w,int(h*(1-cb))))
    if name in TINT:
        g=np.asarray(im.convert('L')).astype(np.float32)[...,None]/255.0
        lo=np.array([28,18,10],np.float32); hi=np.array([236,214,170],np.float32)
        im=Image.fromarray(np.clip(lo+(hi-lo)*g,0,255).astype(np.uint8))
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
RED=(1,0.3,0.22); WH=(1,1,1); GREEN=(0.55,1,0.6)
def wexact(li,word):
    for w in WORDS:
        if w[3]==li and w[2].strip(".,?!:")==word: return w[0]
    return LS(li)


PURP=(0.75,0.5,1)
TINT=set()
def T(cr,t,st,txt,y,sz,col):
    if t>=st: al=ease((t-st)/0.15); text_center(cr,txt,y,sz*lerp(1.3,1,al),fill=col,sw=12,a=al)
def sparkles(cr,t,seed=1,n=40,area=(0,0,W,H),a=1.0):
    rnd=random.Random(seed)
    for i in range(n):
        x=area[0]+rnd.random()*(area[2]-area[0]); y=area[1]+rnd.random()*(area[3]-area[1]); ph=rnd.random()*6.28; sp=2+rnd.random()*4
        k=max(0,math.sin(t*sp+ph))**6*a
        if k<0.02: continue
        r=6+rnd.random()*14
        cr.set_source_rgba(1,0.92,0.6,k); cr.set_line_width(3)
        cr.move_to(x-r*2,y); cr.line_to(x+r*2,y); cr.move_to(x,y-r*2); cr.line_to(x,y+r*2); cr.stroke()
        radial(cr,x,y,r*2.2,(1,0.85,0.4),0.5*k)
FIT={}
def draw_fit(cr,name,t,a,b,z0=1.0,z1=1.08,y0=0.36,hf=0.6):
    if name not in FIT:
        im=load(name); w,h=im.size; s=max(W/w,H/h)
        bg=im.resize((int(w*s)+2,int(h*s)+2)).crop((0,0,W,H)).filter(ImageFilter.GaussianBlur(30))
        bg=ImageEnhance.Brightness(bg).enhance(0.45); FIT[name]=(im,bg)
    im,bg=FIT[name]; w,h=im.size; f=ease((t-a)/max(0.01,b-a)); z=lerp(z0,z1,f)
    s=min(W*0.96/w,H*hf/h)*z; nw,nh=int(w*s),int(h*s); fr=bg.copy(); fr.paste(im.resize((nw,nh),Image.BICUBIC),((W-nw)//2,int(H*y0-nh/2)))
    arr=np.dstack([np.asarray(fr)[...,::-1],np.full((H,W),255,np.uint8)]).copy()
    surf=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,W,H); cr.set_source_surface(surf,0,0); cr.paint()
def redflash(cr,t,st,base=0.1):
    if t>st: cr.set_source_rgba(0.6,0,0,0.35*max(0,1-(t-st)/0.5)+base); cr.paint()

# ---------------- Gods14: Metis swallowed / Athena born from Zeus's head ----------------
# Sources: Hesiod Theogony 886-900, 924-926; Pindar Olympian 7.35-38; Homeric Hymn 28; Apollodorus 1.3.6
TINT=set()
def s_hook(cr,t,a,b):
    cr_g[0]=cr; th=wtime(0,"headache")
    if t<th-0.1:
        cr.save(); cam(cr,t,a,th,1.0,1.08); foc("kzeus",t,a,th,0.5,0.32,1.25,0.5,0.3,1.6); cr.restore(); grad_over(cr,0.55,0.6)
        T(cr,t,a,"ZEUS",300,150,GOLD); T(cr,t,wtime(0,"swallowed"),"SWALLOWED",450,120,RED)
        T(cr,t,wtime(0,"pregnant"),"HIS PREGNANT WIFE",1560,88,WH)
    else:
        cr.save(); cam(cr,t,th-0.1,b,1.0,1.12,shake=7); foc("houasse",t,th-0.1,b,0.41,0.44,2.6,0.41,0.45,3.2); cr.restore(); grad_over(cr,0.5,0.6)
        redflash(cr,t,th,0.05); T(cr,t,th-0.1,"THE WORST",320,110,WH); T(cr,t,th,"HEADACHE",460,150,RED); T(cr,t,wtime(0,"history"),"IN HISTORY",1560,100,GOLD)
def s_metis(cr,t,a,b):
    lt=t-a; tp=wtime(1,"prophecy")
    cr.set_source_rgb(0.01,0.01,0.03); cr.paint()
    if t<tp-0.1:
        radial(cr,W/2,760,560+40*math.sin(t*3),(0.55,0.4,0.1),0.55); sparkles(cr,t,seed=7,n=30,area=(100,300,W-100,1150),a=0.8)
        T(cr,t,wtime(1,"Metis"),"METIS",700,220,GOLD); T(cr,t,wtime(1,"wisest"),"THE WISEST",880,96,WH); T(cr,t,wtime(1,"gods"),"OF ALL THE GODS",1000,80,WH)
        T(cr,t,wtime(1,"Metis"),"his first wife",1520,70,(0.85,0.8,0.7))
    else:
        cr.save(); cam(cr,t,tp-0.1,b,1.0,1.1); foc("night",t,tp-0.1,b,0.5,0.5,1.0,0.5,0.5,1.15); cr.restore()
        cr.set_source_rgba(0,0,0,0.6); cr.paint()
        T(cr,t,tp-0.1,"THE PROPHECY",330,110,GOLD); T(cr,t,wtime(1,"daughter"),"1. A DAUGHTER",520,90,WH); T(cr,t,wtime(1,"son"),"2. A SON...",660,90,WH)
        redflash(cr,t,wtime(1,"overthrow"),0.05); T(cr,t,wtime(1,"overthrow"),"WHO OVERTHROWS",1500,96,RED); T(cr,t,wtime(1,"overthrow"),"ZEUS",1640,150,RED)
def s_father(cr,t,a,b):
    cr_g[0]=cr; tf=wtime(2,"so")
    if t<tf-0.1:
        cr.save(); cam(cr,t,a,tf,1.0,1.08); foc("vase_kronos",t,a,tf,0.5,0.3,1.0,0.5,0.25,1.3); cr.restore(); grad_over(cr,0.55,0.6)
        T(cr,t,wtime(2,"father"),"HIS FATHER KRONOS",320,90,GOLD); T(cr,t,wtime(2,"babies"),"SWALLOWED",1500,120,RED); T(cr,t,wtime(2,"babies"),"HIS BABIES",1640,110,WH)
    else:
        cr.save(); cam(cr,t,tf-0.1,b,1.0,1.1); draw_img(cr,"zeus",t,tf-0.1,b,1.05,1.3,0.77,0.74,0.5,0.5); cr.restore(); grad_over(cr,0.5,0.6)
        T(cr,t,wtime(2,"further"),"ONE STEP",320,120,WH); T(cr,t,wtime(2,"further"),"FURTHER",460,150,GOLD)
def s_swallow(cr,t,a,b):
    cr_g[0]=cr; ts=wtime(3,"swallowed")
    cr.save(); cam(cr,t,a,b,1.0,1.15,shake=8 if t>ts else 0); foc("kzeus",t,a,b,0.5,0.3,1.6,0.5,0.32,2.4); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(3,"sweet"),"SWEET WORDS...",320,110,GOLD); redflash(cr,t,ts,0.08); T(cr,t,ts,"SWALLOWED",1500,140,RED); T(cr,t,wtime(3,"whole"),"WHOLE",1650,130,WH)
def s_pain(cr,t,a,b):
    cr_g[0]=cr; tp=wtime(4,"splitting")
    cr.save(); cam(cr,t,a,b,1.0,1.1,shake=4+8*max(0,math.sin(t*9))); foc("houasse",t,a,b,0.42,0.45,3.0,0.41,0.44,3.6); cr.restore(); grad_over(cr,0.5,0.6)
    k=0.18+0.14*max(0,math.sin(t*9)); cr.set_source_rgba(0.6,0,0,k); cr.paint()
    T(cr,t,wtime(4,"Months"),"MONTHS LATER...",320,100,WH); T(cr,t,tp,"SPLITTING",1500,150,RED); T(cr,t,wtime(4,"pain"),"PAIN",1650,140,WH)
def s_axe(cr,t,a,b):
    lt=t-a; ti=wtime(5,"In"); tsp=wtime(5,"split")
    if t<ti-0.05:
        cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,860,520+40*math.sin(t*8),(0.45,0.3,0.05),0.4)
        text_center(cr,"THE CRAZIEST",760,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",920,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
        return
    cr_g[0]=cr; sh=12 if tsp<t<tsp+0.6 else 0
    cr.save(); cam(cr,t,ti,b,1.0,1.12,shake=sh)
    if t<tsp-0.1: foc("houasse",t,ti,tsp,0.33,0.33,2.4,0.32,0.36,2.9)
    else: foc("houasse",t,tsp-0.1,b,0.38,0.38,2.2,0.38,0.38,2.8)
    cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(5,"Hephaestus"),"HEPHAESTUS",320,140,GOLD); T(cr,t,wtime(5,"axe"),"+ AN AXE",470,110,WH)
    if t>tsp:
        cr.set_source_rgba(1,1,1,max(0,1-(t-tsp)/0.25)); cr.paint()
        T(cr,t,tsp,"SPLIT",1500,170,RED); T(cr,t,wtime(5,"open"),"WIDE OPEN",1650,120,WH)
def s_birth(cr,t,a,b):
    cr_g[0]=cr; tf=wtime(6,"armor")
    if t<tf-0.6:
        cr.save(); cam(cr,t,a,tf,1.0,1.1); foc("kuhn",t,a,tf,0.42,0.33,1.5,0.45,0.22,2.0); cr.restore(); grad_over(cr,0.5,0.6)
        cr.set_source_rgba(1,0.9,0.5,0.35*max(0,1-(t-a)/0.4)); cr.paint()
        T(cr,t,wtime(6,"Athena"),"ATHENA",320,170,GOLD); T(cr,t,wtime(6,"grown"),"FULLY GROWN",1560,100,WH)
    else:
        cr.save(); cam(cr,t,tf-0.6,b,1.0,1.1,shake=6 if t>wtime(6,"war") else 0); foc("rembrandt",t,tf-0.6,b,0.5,0.32,1.0,0.48,0.34,1.3); cr.restore(); grad_over(cr,0.5,0.6)
        T(cr,t,tf-0.4,"IN FULL ARMOR",320,110,GOLD); T(cr,t,wtime(6,"war"),"WAR CRY!",1560,150,RED)
def s_shook(cr,t,a,b):
    cr_g[0]=cr; ts=wtime(7,"sun")
    cr.save(); cam(cr,t,a,b,1.0,1.12,shake=14 if t<ts else 3); foc("olympus",t,a,b,0.45,0.5,1.0,0.5,0.45,1.2); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(7,"Olympus"),"OLYMPUS SHOOK",320,110,WH); T(cr,t,wtime(7,"sea"),"THE SEA HEAVED",460,96,(0.55,0.85,1))
    if t>ts:
        radial(cr,W/2,250,500,(1,0.8,0.3),0.6*ease((t-ts)/0.4)); T(cr,t,ts,"THE SUN STOPPED",1520,100,GOLD); T(cr,t,wtime(7,"watch"),"TO WATCH",1650,100,WH)
def s_never(cr,t,a,b):
    cr_g[0]=cr; tn=wtime(8,"never")
    cr.save(); cam(cr,t,a,b,1.0,1.1); foc("nash",t,a,b,0.47,0.22,1.5,0.47,0.2,2.0); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(8,"son"),"THE SON?",320,130,WH)
    if t>tn: redflash(cr,t,tn,0.05); T(cr,t,tn,"NEVER BORN",1560,140,RED)
def s_twist(cr,t,a,b):
    cr_g[0]=cr; th=wtime(9,"Hesiod")
    if t<th-0.1:
        cr.save(); cam(cr,t,a,th,1.0,1.08); foc("houasse",t,a,th,0.41,0.5,2.0,0.41,0.55,2.4); cr.restore(); grad_over(cr,0.5,0.6)
        cr.set_source_rgba(0,0,0,0.35); cr.paint()
        T(cr,t,a,"THE TWIST?",320,140,GOLD); T(cr,t,wtime(9,"never"),"METIS NEVER LEFT",1520,100,WH)
    else:
        cr.save(); cam(cr,t,th-0.1,b,1.0,1.08); foc("kuhn",t,th-0.1,b,0.32,0.42,2.0,0.32,0.45,2.5); cr.restore(); grad_over(cr,0.5,0.6)
        cr.set_source_rgba(0,0,0,0.25); cr.paint(); radial(cr,W*0.4,1000,380,(1,0.75,0.2),0.35)
        T(cr,t,th-0.1,"HESIOD:",300,90,WH); T(cr,t,wtime(9,"inside"),"INSIDE ZEUS",430,120,GOLD)
        T(cr,t,wtime(9,"good"),"GOOD",1520,130,GOLD); T(cr,t,wtime(9,"evil"),"& EVIL",1660,130,RED)
def s_advisor(cr,t,a,b):
    cr_g[0]=cr; tst=wtime(10,"stomach")
    cr.save(); cam(cr,t,a,b,1.0,1.1); draw_img(cr,"zeus",t,a,b,1.6,1.1,0.72,0.76,0.6,0.5); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(10,"wisest"),"HIS WISEST ADVISOR",320,90,GOLD)
    if t>tst: T(cr,t,tst,"IN HIS STOMACH",1560,110,RED)
def s_end(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.08); foc("rembrandt",t,a,b,0.5,0.3,1.4,0.5,0.3,1.7); cr.restore(); grad_over(cr,0.5,0.6)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(2),s_metis),(LS(2),LS(3),s_father),(LS(3),LS(4),s_swallow),(LS(4),LS(5),s_pain),
     (LS(5),LS(6),s_axe),(LS(6),LS(7),s_birth),(LS(7),LS(8),s_shook),(LS(8),LS(9),s_never),(LS(9),LS(10),s_twist),(LS(10),LS(11),s_advisor),(LS(11),99,s_end)]
SHOTS=build()
OUT0=L[11]["start"]

def outro(cr,t):
    o=OUT0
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
    if L[0]["end"]<=t<OUT0: caption(cr,t)
    outro(cr,t); return s

def cuts():
    h=[[a,"whoosh"] for a,b,f in SHOTS[1:]]
    h+=[[0.02,"big"],[wtime(0,"swallowed"),"boom"],[wtime(0,"pregnant"),"boom"],[wtime(0,"headache"),"big"],[wtime(1,"Metis"),"boom"],[wtime(1,"prophecy"),"riser"],[wtime(1,"overthrow"),"big"],
        [wtime(2,"babies"),"boom"],[wtime(2,"further"),"boom"],[wtime(3,"swallowed"),"big"],[wtime(4,"splitting"),"boom"],[LS(5),"riser"],[wtime(5,"Hephaestus"),"boom"],[wtime(5,"split"),"big"],
        [wtime(6,"Athena"),"big"],[wtime(6,"war"),"boom"],[wtime(7,"Olympus"),"big"],[wtime(7,"sun"),"boom"],[wtime(8,"never"),"big"],[wtime(9,"never"),"boom"],[wtime(9,"evil"),"boom"],[wtime(10,"stomach"),"big"]]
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
