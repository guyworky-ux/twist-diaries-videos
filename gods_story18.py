# Gods18 - Persephone and the pomegranate seeds (Homeric Hymn to Demeter; Ovid Met. 5; Apollodorus 1.5)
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

# ---------------- Gods16: Tantalus ----------------
TINT=set()
def G(name,t,a,b,fx0,fy0,z0,fx1,fy1,z1,ct=0.0,cb=0.0):
    # exact focus for any image aspect: fraction point (fx,fy) centred at zoom z
    im=load(name,ct,cb); w,h=im.size
    def p(fx,fy,z):
        s0=max(W/w,H/h)*z; cwf=W/(s0*w); chf=H/(s0*h)
        px=0.5 if cwf>=0.999 else min(1,max(0,(fx-cwf/2)/(1-cwf)))
        py=0.5 if chf>=0.999 else min(1,max(0,(fy-chf/2)/(1-chf)))
        return px,py
    px0,py0=p(fx0,fy0,z0); px1,py1=p(fx1,fy1,z1)
    draw_img(cr_g[0],name,t,a,b,z0,z1,px0,px1,py0,py1,ct,cb)
def V(cr,t,a,b,name,f0,f1,z0,z1,shake=0,**kw):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.08,shake=shake); G(name,t,a,b,f0[0],f0[1],z0,f1[0],f1[1],z1,**kw); cr.restore(); grad_over(cr,0.5,0.6)
IVORY=(1,0.95,0.82); BLUE=(0.55,0.8,1)
def card(cr,t,a,l1,l2,c2=GOLD):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,860,520+40*math.sin(t*8),(0.45,0.2,0.1),0.4)
    text_center(cr,l1,760,130,fill=(1,1,1),sw=12,a=ease(lt/0.15))
    if lt>0.3: text_center(cr,l2,920,170,fill=c2,sw=14,a=ease((lt-0.3)/0.15))
def water(cr,t,top,a=0.55):
    # translucent pool with a rippling surface from y=top to the bottom
    cr.move_to(0,H); cr.line_to(0,top)
    for x in range(0,W+20,20): cr.line_to(x,top+10*math.sin(x/70+t*3)+5*math.sin(x/23-t*5))
    cr.line_to(W,H); cr.close_path()
    g=cairo.LinearGradient(0,top,0,H); g.add_color_stop_rgba(0,0.35,0.6,0.8,a); g.add_color_stop_rgba(1,0.02,0.1,0.2,a+0.25)
    cr.set_source(g); cr.fill()
    cr.set_source_rgba(0.8,0.95,1,0.5); cr.set_line_width(4)
    cr.move_to(0,top)
    for x in range(0,W+20,20): cr.line_to(x,top+10*math.sin(x/70+t*3)+5*math.sin(x/23-t*5))
    cr.stroke()
TINT=set()
SNOWC=(0.85,0.93,1); PINK=(1,0.7,0.8); POM=(1,0.25,0.3)
def snowfall(cr,t,a=1.0,n=120,seed=5):
    rnd=random.Random(seed)
    for i in range(n):
        x0=rnd.random()*W; sp=60+rnd.random()*140; r=2+rnd.random()*5; ph=rnd.random()*H
        y=(ph+t*sp)%H; x=x0+25*math.sin(t*1.3+i)
        cr.set_source_rgba(1,1,1,0.75*a); cr.arc(x,y,r,0,6.3); cr.fill()
def petals(cr,t,a=1.0,n=60,seed=9):
    rnd=random.Random(seed)
    for i in range(n):
        x0=rnd.random()*W; sp=50+rnd.random()*90; r=5+rnd.random()*7; ph=rnd.random()*H
        y=(ph+t*sp)%H; x=x0+40*math.sin(t*1.1+i)
        cr.save(); cr.translate(x,y); cr.rotate(t*2+i); cr.scale(1,0.55)
        cr.set_source_rgba(1,0.72+0.1*(i%3),0.82,0.85*a); cr.arc(0,0,r,0,6.3); cr.fill(); cr.restore()
def desat(cr,k):
    if k<=0: return
    cr.set_source_rgba(0.35,0.38,0.42,0.35*k); cr.set_operator(cairo.OPERATOR_HSL_SATURATION); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
    cr.set_source_rgba(0,0,0,0.25*k); cr.paint()

def s_hook(cr,t,a,b):
    tw=wtime(0,"winter")
    if t<tw-0.1:
        V(cr,t,a,tw,"pom",(0.45,0.5),(0.5,0.5),1.0,1.35)
        T(cr,t,a+0.05,"A FEW SEEDS",300,130,POM); T(cr,t,wtime(0,"trapped"),"TRAPPED A GODDESS",450,90,WH)
    else:
        V(cr,t,tw-0.1,b,"snow",(0.75,0.35),(0.75,0.4),1.0,1.1); snowfall(cr,t)
        T(cr,t,tw-0.1,"...AND MADE",300,100,WH); T(cr,t,tw,"WINTER",450,170,SNOWC)
def s_abduct(cr,t,a,b):
    ts=wtime(1,"split"); tk=wtime(1,"kingdom")
    if t<ts-0.1:
        V(cr,t,a,ts,"crane",(0.12,0.4),(0.14,0.38),1.3,1.6)
        T(cr,t,a+0.05,"PERSEPHONE",300,120,PINK); T(cr,t,wtime(1,"flowers"),"PICKING FLOWERS",1560,90,WH)
    elif t<tk-0.1:
        V(cr,t,ts-0.1,tk,"crane",(0.73,0.3),(0.74,0.27),1.4,1.7,shake=3)
        redflash(cr,t,ts,0.05)
        T(cr,t,ts,"THE EARTH SPLIT",300,100,WH); T(cr,t,wtime(1,"Hades"),"HADES",440,160,RED)
    else:
        V(cr,t,tk-0.1,b,"k_hell",(0.4,0.3),(0.4,0.35),1.2,1.45); embers(cr,t,seed=4,n=50,rise=150)
        T(cr,t,tk,"KINGDOM",300,130,WH); T(cr,t,wtime(1,"dead"),"OF THE DEAD",450,110,RED)
def s_demeter(cr,t,a,b):
    V(cr,t,a,b,"ceres",(0.5,0.22),(0.38,0.22),1.7,2.2)
    T(cr,t,wtime(2,"Demeter"),"DEMETER",300,140,GOLD); T(cr,t,wtime(2,"harvest"),"GODDESS OF THE HARVEST",450,66,WH)
    tt=wtime(2,"torches")
    if t>tt: embers(cr,t,seed=2,n=60,rise=220); T(cr,t,tt,"BURNING TORCHES",1580,96,(1,0.6,0.2))
def s_famine(cr,t,a,b):
    V(cr,t,a,b,"snow",(0.22,0.68),(0.3,0.66),1.6,1.9)
    tc=wtime(3,"Crops"); desat(cr,ease((t-a)/1.5))
    T(cr,t,wtime(3,"nothing"),"NOTHING GREW",300,120,WH)
    if t>tc: T(cr,t,tc,"CROPS DIED",450,100,RED)
    if t>wtime(3,"starved"): T(cr,t,wtime(3,"starved"),"PEOPLE STARVED",1560,100,RED)
    if t>wtime(3,"sacrifices"): T(cr,t,wtime(3,"sacrifices"),"NO GIFTS FOR THE GODS",1690,70,GOLD)
def s_hermes(cr,t,a,b):
    th=wtime(4,"Hermes")
    if t<th-0.1:
        V(cr,t,a,th,"k_zeusface",(0.5,0.25),(0.5,0.22),1.3,1.5); T(cr,t,a+0.05,"ZEUS",300,160,GOLD)
    else:
        V(cr,t,th-0.1,b,"leigh",(0.6,0.32),(0.62,0.34),1.6,1.9)
        T(cr,t,th,"HERMES",300,150,GOLD); T(cr,t,wtime(4,"go"),"HADES LET HER GO",1560,90,WH)
def s_seeds(cr,t,a,b):
    tp=wtime(5,"pomegranate")
    if t<tp-0.1:
        V(cr,t,a,tp,"vase",(0.68,0.4),(0.66,0.42),1.8,2.2)
        T(cr,t,wtime(5,"first"),"BUT FIRST...",300,110,WH)
    else:
        V(cr,t,tp-0.1,b,"pom",(0.6,0.45),(0.6,0.5),1.4,1.8)
        T(cr,t,tp,"POMEGRANATE",300,120,POM); T(cr,t,wtime(5,"seeds"),"SEEDS",450,150,WH)
def s_rule(cr,t,a,b):
    tw=wtime(6,"Whoever")
    if t<tw-0.05: card(cr,t,a,"THE CRAZIEST","PART?"); return
    V(cr,t,tw-0.05,b,"ross",(0.42,0.2),(0.42,0.22),1.5,1.9)
    T(cr,t,wtime(6,"eats"),"EAT THE FOOD",300,110,WH); T(cr,t,wtime(6,"dead"),"OF THE DEAD...",440,110,RED)
    if t>wtime(6,"return"): redflash(cr,t,wtime(6,"return"),0.05); T(cr,t,wtime(6,"return"),"YOU MUST RETURN",1580,96,RED)
def s_owl(cr,t,a,b):
    to=wtime(7,"screech")
    if t<to-0.1:
        V(cr,t,a,to,"ross",(0.45,0.27),(0.45,0.3),1.7,2.0)
        T(cr,t,wtime(7,"gardener"),"A GARDENER SAW HER",300,80,WH); T(cr,t,wtime(7,"Ascalaphus"),"ASCALAPHUS",440,110,GOLD)
        if t>wtime(7,"told"): T(cr,t,wtime(7,"told"),"...AND TOLD",1580,110,RED)
    else:
        V(cr,t,to-0.1,b,"owl",(0.8,0.6),(0.82,0.6),1.0,1.12,shake=2)
        T(cr,t,to,"TURNED INTO",300,96,WH); T(cr,t,wtime(7,"owl"),"A SCREECH OWL",440,120,GOLD)
def s_winter(cr,t,a,b):
    tw=wtime(8,"winter")
    if t<wtime(8,"Demeter")-0.1:
        V(cr,t,a,b,"vase",(0.3,0.42),(0.32,0.4),1.7,2.0)
        T(cr,t,wtime(8,"every"),"EVERY YEAR",300,110,WH); T(cr,t,wtime(8,"Hades"),"BACK TO HADES",450,100,RED)
    else:
        V(cr,t,wtime(8,"Demeter")-0.1,b,"snow",(0.3,0.3),(0.32,0.25),1.2,1.45); snowfall(cr,t,ease((t-wtime(8,"Demeter"))/0.5))
        T(cr,t,wtime(8,"mourns"),"DEMETER MOURNS",300,100,WH)
        if t>tw: T(cr,t,tw,"WINTER",1580,180,SNOWC)
def s_spring(cr,t,a,b):
    V(cr,t,a,b,"leigh",(0.55,0.45),(0.55,0.38),1.0,1.25); petals(cr,t,ease((t-a)/0.6))
    T(cr,t,wtime(9,"returns"),"SHE RETURNS",300,110,WH)
    ts=wtime(9,"spring")
    if t>ts: T(cr,t,ts,"SPRING",1580,190,(0.6,1,0.6))
def s_eleusis(cr,t,a,b):
    V(cr,t,a,b,"eleu",(0.45,0.6),(0.5,0.65),1.0,1.25)
    T(cr,t,wtime(10,"secret"),"SECRET RITUALS",300,100,WH); T(cr,t,wtime(10,"Eleusis"),"AT ELEUSIS",440,120,GOLD)
    ty=wtime(10,"thousand")
    if t>ty: T(cr,t,ty,"~2,000 YEARS",1580,140,GOLD)
def s_end(cr,t,a,b):
    V(cr,t,a,b,"ross",(0.42,0.2),(0.42,0.2),1.3,1.6)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(2),s_abduct),(LS(2),LS(3),s_demeter),(LS(3),LS(4),s_famine),(LS(4),LS(5),s_hermes),
     (LS(5),LS(6),s_seeds),(LS(6),LS(7),s_rule),(LS(7),LS(8),s_owl),(LS(8),LS(9),s_winter),(LS(9),LS(10),s_spring),(LS(10),LS(11),s_eleusis),(LS(11),99,s_end)]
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
    h+=[[0.02,"big"],[wtime(0,"trapped"),"boom"],[wtime(0,"winter"),"big"],[wtime(1,"split"),"big"],[wtime(1,"Hades"),"boom"],[wtime(1,"kingdom"),"whoosh"],
        [wtime(2,"Demeter"),"boom"],[wtime(2,"torches"),"boom"],[wtime(3,"Crops"),"boom"],[wtime(3,"starved"),"boom"],
        [wtime(4,"Hermes"),"whoosh"],[wtime(5,"pomegranate"),"boom"],[wtime(5,"seeds"),"big"],
        [LS(6),"riser"],[wtime(6,"dead"),"boom"],[wtime(6,"return"),"big"],[wtime(7,"Ascalaphus"),"boom"],[wtime(7,"screech"),"big"],
        [wtime(8,"Hades"),"boom"],[wtime(8,"winter"),"big"],[wtime(9,"spring"),"big"],[wtime(10,"Eleusis"),"boom"],[wtime(10,"thousand"),"big"]]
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
