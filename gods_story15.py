# Gods15 - The death of Baldur (Snorri, Prose Edda, Gylfaginning 49)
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

# ---------------- Gods15: The death of Baldur (Snorri, Prose Edda, Gylfaginning 49) ----------------
TINT={'arrow','doe','hermod','frigg'}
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
MIST=(0.6,1,0.45); ICE=(0.7,0.9,1)
def s_hook(cr,t,a,b):
    te=wtime(0,"except")
    if t<te-0.1:
        V(cr,t,a,te,"arrow",(0.5,0.22),(0.5,0.2),1.3,1.7)
        T(cr,t,a,"EVERYTHING",300,130,WH); T(cr,t,wtime(0,"swore"),"SWORE AN OATH",440,96,GOLD)
        T(cr,t,wtime(0,"harm"),"NEVER TO HARM HIM",1560,84,WH)
    else:
        V(cr,t,te-0.1,b,"mist",(0.45,0.42),(0.47,0.45),2.2,3.0)
        T(cr,t,te-0.1,"EXCEPT ONE",320,110,WH); T(cr,t,wtime(0,"tiny"),"TINY PLANT",470,140,MIST)
def s_baldur(cr,t,a,b):
    td=wtime(1,"death")
    V(cr,t,a,b,"eckp",(0.72,0.69),(0.72,0.705),2.4,2.9)
    cr.set_source_rgba(0.05,0.02,0.1,0.25+0.25*ease((t-a)/(b-a))); cr.paint()
    T(cr,t,wtime(1,"Baldur"),"BALDUR",300,170,GOLD); T(cr,t,wtime(1,"beloved"),"THE MOST BELOVED GOD",450,80,WH)
    if t>td: redflash(cr,t,td,0.05); T(cr,t,wtime(1,"dreaming"),"DREAMED OF",1500,90,WH); T(cr,t,td,"HIS OWN DEATH",1630,110,RED)
    elif t>wtime(1,"dreaming"): T(cr,t,wtime(1,"dreaming"),"DREAMED OF",1500,90,WH)
def s_oath(cr,t,a,b):
    V(cr,t,a,b,"frigg",(0.37,0.24),(0.37,0.28),1.8,2.2)
    cr.set_source_rgba(0,0,0,0.35); cr.paint()
    T(cr,t,wtime(2,"Frigg"),"FRIGG",260,150,GOLD); T(cr,t,wtime(2,"mother"),"HIS MOTHER",380,70,WH)
    items=[("fire","FIRE",(1,0.5,0.2)),("water","WATER",(0.5,0.8,1)),("iron","IRON",(0.8,0.8,0.85)),("stones","STONES",(0.85,0.8,0.7)),
           ("trees","TREES",MIST),("beasts","BEASTS",(1,0.8,0.5)),("poisons","POISONS",(0.7,1,0.3))]
    for i,(wd,txt,col) in enumerate(items):
        st=wtime(2,wd)
        if t>=st:
            al=ease((t-st)/0.12); cr.save(); cr.translate((-170 if i%2==0 else 170),0); text_center(cr,txt,760+i*64,64*lerp(1.4,1,al),fill=col,sw=10,a=al); cr.restore()
    ts=wtime(2,"swear")
    if t>ts: T(cr,t,ts,"ALL SWORE",1530,110,GOLD); T(cr,t,wtime(2,"hurt"),"NEVER TO HURT HIM",1660,80,WH)
def s_game(cr,t,a,b):
    tn=wtime(3,"nothing"); sp=wtime(3,"spears")
    V(cr,t,a,b,"arrow",(0.45,0.3),(0.45,0.55),1.2,1.5,shake=6 if sp<t<tn else 0)
    T(cr,t,wtime(3,"game"),"A GAME",300,150,GOLD)
    T(cr,t,sp,"SPEARS",440,100,WH); T(cr,t,wtime(3,"stones"),"STONES",560,100,WH)
    if t>tn: cr.set_source_rgba(1,0.9,0.5,0.4*max(0,1-(t-tn)/0.3)); cr.paint(); T(cr,t,tn,"NOTHING",1520,140,GOLD); T(cr,t,wtime(3,"touch"),"COULD TOUCH HIM",1650,90,WH)
def s_loki(cr,t,a,b):
    tm=wtime(4,"Frigg")
    if t<tm-0.1:
        V(cr,t,a,tm,"arrow",(0.74,0.52),(0.72,0.5),2.4,3.0)
        T(cr,t,wtime(4,"Loki"),"LOKI",300,170,RED); T(cr,t,wtime(4,"disguised"),"AS AN OLD WOMAN",450,84,WH)
        T(cr,t,wtime(4,"secret"),"THE SECRET",1560,110,GOLD)
    else:
        V(cr,t,tm-0.1,b,"mist",(0.4,0.4),(0.45,0.42),1.6,2.4)
        T(cr,t,wtime(4,"skipped"),"FRIGG SKIPPED",300,100,WH); T(cr,t,wtime(4,"mistletoe"),"THE MISTLETOE",440,120,MIST)
        T(cr,t,wtime(4,"young"),"\"TOO YOUNG",1520,100,WH); T(cr,t,wtime(4,"swear"),"TO SWEAR\"",1650,100,GOLD)
def s_hoder(cr,t,a,b):
    tg=wtime(5,"guided"); th=wtime(5,"Hoder")
    if t<tg-0.1:
        V(cr,t,a,tg,"doe",(0.2,0.5),(0.18,0.47),1.5,1.9,cb=0.1)
        T(cr,t,wtime(5,"mistletoe"),"A MISTLETOE BRANCH",300,84,MIST)
        T(cr,t,wtime(5,"blind"),"HIS BLIND BROTHER",1520,84,WH); T(cr,t,th,"HODER",1640,140,GOLD)
    else:
        V(cr,t,tg-0.1,b,"doe",(0.3,0.46),(0.45,0.45),1.8,2.4,shake=4,cb=0.1)
        cr.set_source_rgba(0.5,0,0,0.2); cr.paint()
        T(cr,t,tg-0.1,"LOKI",300,150,RED); T(cr,t,tg,"GUIDED HIS AIM",440,96,WH)
def s_dead(cr,t,a,b):
    td=wtime(6,"dead")
    V(cr,t,a,b,"eckp",(0.62,0.69),(0.66,0.705),2.3,2.9,shake=10 if t>td else 3)
    if t>td:
        cr.set_source_rgba(1,1,1,max(0,1-(t-td)/0.25)); cr.paint(); redflash(cr,t,td,0.15)
        T(cr,t,td,"DEAD",420,200,RED)
def s_hel(cr,t,a,b):
    lt=t-a; th=wtime(7,"Hel")
    if t<th-0.05:
        cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,860,520+40*math.sin(t*8),(0.25,0.35,0.5),0.4)
        text_center(cr,"THE CRAZIEST",760,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",920,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
        return
    V(cr,t,th-0.05,b,"hermod",(0.5,0.17),(0.5,0.2),1.6,2.1)
    T(cr,t,th,"HEL",300,190,(0.75,0.9,1)); T(cr,t,wtime(7,"release"),"WILL LET HIM GO...",450,80,WH)
    T(cr,t,wtime(7,"everything"),"IF EVERYTHING",1520,100,WH); T(cr,t,wtime(7,"wept"),"WEEPS FOR HIM",1650,110,ICE)
def s_wept(cr,t,a,b):
    te=wtime(8,"except")
    if t<te-0.1:
        V(cr,t,a,te,"eck",(0.15,0.25),(0.3,0.28),1.6,1.9)
        T(cr,t,wtime(8,"everything"),"EVERYTHING",300,130,WH); T(cr,t,wtime(8,"did"),"WEPT",450,160,ICE)
        return
    lt=t-te; cr.set_source_rgb(0.01,0.01,0.015); cr.paint()
    # cave mouth + glowing eyes
    radial(cr,W/2,820,620,(0.12,0.1,0.08),0.9); radial(cr,W/2,860,300,(0,0,0),0.9)
    k=ease((t-wtime(8,"giantess"))/0.4) if t>wtime(8,"giantess") else 0
    for ex in (-70,70): radial(cr,W/2+ex,820,40,(1,0.35,0.1),k*(0.7+0.3*math.sin(t*6))); radial(cr,W/2+ex,820,12,(1,0.85,0.5),k)
    embers(cr,t,seed=5,n=25,rise=90)
    T(cr,t,te,"EXCEPT ONE...",300,110,WH); T(cr,t,wtime(8,"giantess"),"GIANTESS IN A CAVE",450,84,GOLD)
    tl=wtime(8,"Loki")
    if t>tl: redflash(cr,t,tl,0.05); T(cr,t,tl,"LOKI?",1560,170,RED)
def s_twist(cr,t,a,b):
    ts=wtime(9,"Snorri"); tf=wtime(9,"frost")
    if t<ts-0.1:
        V(cr,t,a,ts,"eckp",(0.72,0.7),(0.72,0.705),2.7,3.0); cr.set_source_rgba(0,0,0,0.35); cr.paint()
        T(cr,t,a,"THE TWIST?",320,140,GOLD); return
    V(cr,t,ts-0.1,b,"icicle",(0.62,0.35),(0.64,0.72),1.3,1.8)
    T(cr,t,ts-0.1,"SNORRI (c. 1220):",280,70,WH); T(cr,t,wtime(9,"stones"),"STONES & METALS",400,96,(0.9,0.85,0.75)); T(cr,t,wtime(9,"weep"),"STILL WEEP",530,130,ICE)
    if t>tf: T(cr,t,tf,"FROST",1520,120,ICE)
    if t>wtime(9,"heat"): T(cr,t,wtime(9,"heat"),"→ HEAT",1650,120,(1,0.55,0.2))
def s_drop(cr,t,a,b):
    V(cr,t,a,b,"icicle",(0.64,0.7),(0.64,0.73),2.2,2.9)
    sparkles(cr,t,seed=4,n=20,area=(200,500,W-200,1100),a=0.6)
    T(cr,t,wtime(10,"drop"),"EVERY DROP",300,130,ICE)
    T(cr,t,wtime(10,"crying"),"STILL CRYING",1520,110,WH); T(cr,t,wtime(10,"Baldur"),"FOR BALDUR",1650,120,GOLD)
def s_end(cr,t,a,b):
    V(cr,t,a,b,"eckp",(0.72,0.66),(0.72,0.69),2.0,2.4)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(2),s_baldur),(LS(2),LS(3),s_oath),(LS(3),LS(4),s_game),(LS(4),LS(5),s_loki),
     (LS(5),LS(6),s_hoder),(LS(6),LS(7),s_dead),(LS(7),LS(8),s_hel),(LS(8),LS(9),s_wept),(LS(9),LS(10),s_twist),(LS(10),LS(11),s_drop),(LS(11),99,s_end)]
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
    h+=[[0.02,"big"],[wtime(0,"swore"),"boom"],[wtime(0,"except"),"riser"],[wtime(0,"tiny"),"big"],[wtime(1,"Baldur"),"boom"],[wtime(1,"death"),"big"],
        [wtime(2,"Frigg"),"boom"],[wtime(2,"poisons"),"boom"],[wtime(2,"swear"),"big"],[wtime(3,"spears"),"boom"],[wtime(3,"nothing"),"big"],
        [wtime(4,"Loki"),"big"],[wtime(4,"mistletoe"),"boom"],[wtime(5,"Hoder"),"boom"],[wtime(5,"guided"),"riser"],[wtime(6,"dead"),"big"],
        [LS(7),"riser"],[wtime(7,"Hel"),"big"],[wtime(7,"wept"),"boom"],[wtime(8,"giantess"),"boom"],[wtime(8,"Loki"),"big"],
        [wtime(9,"weep"),"boom"],[wtime(9,"heat"),"boom"],[wtime(10,"Baldur"),"big"]]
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
