# Gods09 - King Midas golden touch (Hawthorne added the daughter in 1852)
import cairo, math, json, random, sys, subprocess
from godsgfx import *

import numpy as np
from PIL import Image, ImageEnhance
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
# ---------------- Gods09: King Midas ----------------
TINT={'temp_r','temp_l'}
GOLDC=None
def gold_of(im):
    g=np.asarray(im.convert('L')).astype(np.float32)/255.0
    g=np.clip((g-0.08)*1.25,0,1)[...,None]
    lo=np.array([40,20,2],np.float32); mid=np.array([214,150,40],np.float32); hi=np.array([255,240,175],np.float32)
    out=np.where(g<0.6, lo+(mid-lo)*(g/0.6), mid+(hi-mid)*((g-0.6)/0.4))
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
GIMG={}
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def draw_gold(cr,name,t,a,b,fx0,fy0,z0,fx1,fy1,z1,gc=(0.5,0.5),gr=0.0,shim=True):
    """image with a gold transformation spreading from gc (frame fraction) with radius gr (0..1.3 of frame height)"""
    im=load(name); w,h=im.size; f=ease((t-a)/max(0.01,b-a))
    z=lerp(z0,z1,f); px=lerp(F(fx0,z0),F(fx1,z1),f); py=lerp(F(fy0,z0),F(fy1,z1),f)
    s0=max(W/w,H/h)*z; cw=W/s0; ch=H/s0; x0=(w-cw)*px; y0=(h-ch)*py
    box=(x0,y0,x0+cw,y0+ch)
    fr=np.asarray(im.transform((W,H),Image.EXTENT,box,Image.BILINEAR)).astype(np.float32)
    if gr>0:
        if name not in GIMG: GIMG[name]=gold_of(im)
        gf=np.asarray(GIMG[name].transform((W,H),Image.EXTENT,box,Image.BILINEAR)).astype(np.float32)
        d=np.sqrt((XX-gc[0]*W)**2+(YY-gc[1]*H)**2)/H
        m=np.clip((gr-d)/0.06,0,1)[...,None]
        if shim:
            sh=0.5+0.5*np.sin((XX+YY)*0.012-t*9); gf=gf*(0.9+0.2*sh[...,None])
        edge=np.clip(1-np.abs(gr-d)/0.03,0,1)[...,None]*(gr<1.3)
        fr=fr*(1-m)+gf*m+edge*np.array([255,230,140],np.float32)*0.8
    arr=np.dstack([np.clip(fr,0,255).astype(np.uint8)[...,::-1],np.full((H,W),255,np.uint8)]).copy()
    surf=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,W,H); cr.set_source_surface(surf,0,0); cr.paint()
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
def T(cr,t,st,txt,y,sz,col):
    if t>=st: al=ease((t-st)/0.15); text_center(cr,txt,y,sz*lerp(1.3,1,al),fill=col,sw=12,a=al)
def spread(t,st,dur=0.9): return 0 if t<st else 1.35*ease((t-st)/dur)

def s_hook(cr,t,a,b):
    tw=wtime(0,"wish"); ts=wtime(0,"starved")
    cr.save(); cam(cr,t,a,b,1.0,1.03,shake=10 if t>ts else 0)
    draw_gold(cr,"crane",t,a,b,0.6,0.22,2.4,0.58,0.26,1.8,gc=(0.5,0.25),gr=spread(t,tw,1.2))
    cr.restore(); grad_over(cr,0.5,0.6); sparkles(cr,t,seed=2,n=30,a=1 if t>tw else 0)
    if t>ts: cr.set_source_rgba(0.55,0,0,0.3*max(0,1-(t-ts)/0.6)+0.1); cr.paint()
    T(cr,t,a,"KING MIDAS",400,130,WH); T(cr,t,tw,"ONE WISH",560,110,GOLD)
    T(cr,t,ts,"ALMOST KILLED HIM",720,86,RED)
S_SILENUS=shot("stamnos",0.45,0.55,1.0,0.42,0.52,1.2,[((1,"Silenus"),"SILENUS",400,150,GOLD),((1,"drunken"),"DRUNK & LOST",560,100,WH)])
S_TEACHER=shot("bacchus",0.35,0.42,1.4,0.3,0.45,1.9,[((1,"teacher"),"TEACHER OF",400,100,WH),((1,"Dionysus"),"DIONYSUS",540,140,PURP)])
S_KING=shot("bourdon",0.55,0.7,1.5,0.55,0.68,1.9,[((2,"king"),"TREATED LIKE",400,100,WH),((2,"king"),"A KING",540,140,GOLD)])
def s_reward(cr,t,a,b):
    cr_g[0]=cr; foc("temp_l",t,a,b,0.5,0.25,1.4,0.6,0.3,1.9); grad_over(cr,0.5,0.6)
    radial(cr,W*0.55,H*0.3,450+40*math.sin(t*5),PURP,0.18)
    T(cr,t,wtime(3,"reward"),"A REWARD",400,120,WH); T(cr,t,wtime(3,"anything"),"ANY WISH",560,140,GOLD)
def s_wish(cr,t,a,b):
    tg=wtime(4,"gold")
    draw_gold(cr,"temp_r",t,a,b,0.38,0.2,2.0,0.3,0.28,1.5,gc=(0.15,0.27),gr=spread(t,wtime(4,"touch"),1.4))
    grad_over(cr,0.5,0.6); sparkles(cr,t,seed=4,n=40,a=1 if t>tg else 0)
    T(cr,t,wtime(4,"everything"),"EVERYTHING I TOUCH",400,86,WH); T(cr,t,tg,"= GOLD",560,170,GOLD)
def s_touch(cr,t,a,b):
    t1=wtime(5,"twig"); t2=wtime(5,"stone"); t3=wtime(5,"apple"); t4=wtime(5,"shining")
    draw_gold(cr,"crane",t,a,b,0.12,0.58,3.0,0.15,0.6,3.5,gc=(0.4,0.55),gr=spread(t,t1,2.2))
    cr.set_source_rgba(0,0,0,0.25); cr.paint(); sparkles(cr,t,seed=6,n=50)
    for k,(st,txt) in enumerate([(t1,"A TWIG"),(t2,"A STONE"),(t3,"AN APPLE")]): T(cr,t,st,txt,360+130*k,110,WH)
    T(cr,t,t4,"ALL GOLD",800,150,GOLD)
def s_eat(cr,t,a,b):
    cr_g[0]=cr; tb=wtime(6,"bread"); tw=wtime(6,"wine")
    if t<tw:
        draw_gold(cr,"crane",t,a,tw,0.12,0.6,2.2,0.1,0.58,2.8,gc=(0.25,0.58),gr=spread(t,tb+0.2,1.0))
        grad_over(cr,0.5,0.6)
        T(cr,t,a,"TIME TO EAT...",400,110,WH); T(cr,t,tb,"BREAD → GOLD",560,110,GOLD)
    else:
        draw_gold(cr,"crane",t,tw,b,0.06,0.76,3.0,0.06,0.74,3.6,gc=(0.3,0.5),gr=spread(t,tw,0.5))
        grad_over(cr,0.5,0.6); sparkles(cr,t,seed=8,n=40)
        T(cr,t,tw,"WINE → MOLTEN GOLD",420,86,GOLD)
def s_starve(cr,t,a,b):
    cr_g[0]=cr; tbg=wtime(7,"begged")
    if t<tbg:
        cr.save(); cam(cr,t,a,tbg,1.0,1.06,shake=8); draw_gold(cr,"crane",t,a,tbg,0.58,0.22,2.6,0.6,0.22,3.2,gc=(0.5,0.5),gr=1.4,shim=False); cr.restore()
        grad_over(cr,0.5,0.6); cr.set_source_rgba(0.5,0,0,0.25); cr.paint()
        T(cr,t,a,"STARVING",420,150,RED)
    else:
        foc("temp_r",t,tbg,b,0.15,0.3,2.2,0.25,0.25,1.7); grad_over(cr,0.5,0.6)
        T(cr,t,tbg,"\"TAKE IT",400,130,WH); T(cr,t,wtime(7,"back"),"BACK!\"",560,150,RED)
def s_river(cr,t,a,b):
    cr_g[0]=cr; tf=wtime(8,"flowed")
    foc("pactolus",t,a,b,0.5,0.5,1.5,0.45,0.62,1.15); grad_over(cr,0.45,0.55)
    if t>tf:
        k=ease((t-tf)/1.0); g=cairo.LinearGradient(0,H*0.55,0,H); g.add_color_stop_rgba(0,1,0.75,0.2,0); g.add_color_stop_rgba(0.5,1,0.75,0.2,0.35*k); g.add_color_stop_rgba(1,1,0.7,0.15,0.5*k)
        cr.set_source(g); cr.paint(); sparkles(cr,t,seed=9,n=60,area=(0,H*0.6,W,H*0.95),a=k)
    T(cr,t,wtime(8,"river"),"THE RIVER",400,110,WH); T(cr,t,wtime(8,"Pactolus"),"PACTOLUS",550,140,GOLD)
    T(cr,t,tf,"THE GOLD WASHED OUT",700,76,GOLD)
def s_crazy(cr,t,a,b):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.6,0.4,0.1),0.35); sparkles(cr,t,seed=11,n=25,a=0.6)
    text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
def s_real(cr,t,a,b):
    cr_g[0]=cr; tr=wtime(10,"river"); tc=wtime(10,"used")+0.5
    if t<tr:
        foc("bourdon",t,a,tr,0.55,0.62,2.6,0.55,0.6,3.2); grad_over(cr,0.5,0.6)
        T(cr,t,wtime(10,"real"),"A REAL KING",400,130,GOLD); T(cr,t,wtime(10,"Phrygia"),"OF PHRYGIA",550,110,WH)
        T(cr,t,wtime(10,"Phrygia")+0.3,"(MODERN TURKEY)",660,64,WH)
    elif t<tc-0.5:
        foc("pactolus",t,tr,tc,0.3,0.85,1.6,0.4,0.88,2.0); grad_over(cr,0.45,0.55)
        cr.set_source_rgba(1,0.75,0.2,0.25); cr.paint(); sparkles(cr,t,seed=12,n=50)
        T(cr,t,tr,"REAL GOLD",420,150,GOLD); T(cr,t,tr+0.4,"IN THE RIVER",580,100,WH)
    else:
        foc("coins",t,tc-0.5,b,0.17,0.4,2.2,0.2,0.4,1.4); grad_over(cr,0.45,0.6); sparkles(cr,t,seed=13,n=30)
        T(cr,t,tc-0.5,"THE FIRST",400,110,WH); T(cr,t,tc,"COINS EVER",540,130,GOLD)
def s_daughter(cr,t,a,b):
    cr_g[0]=cr; tn=wtime(11,"not"); tw=wtime(11,"writer"); ty=wtime(11,"1852")
    k=1-ease((t-(TOTAL-2.0))/0.3) if t>TOTAL-2.0 else 1
    if t<tn:
        draw_gold(cr,"crane",t,a,tn,0.68,0.5,1.5,0.68,0.45,1.8,gc=(0.55,0.5),gr=spread(t,a+0.4,1.4),shim=True)
        grad_over(cr,0.5,0.6)
        T(cr,t,wtime(11,"daughter"),"HIS DAUGHTER",400,120,WH); T(cr,t,wtime(11,"gold"),"TURNED TO GOLD?",550,96,GOLD)
    else:
        foc("crane_full",t,tn,b,0.45,0.5,1.0,0.45,0.5,1.2); cr.set_source_rgba(0,0,0,0.5); cr.paint()
        def item(st,txt,y,sz,col):
            if t>=st: al=ease((t-st)/0.15)*k; text_center(cr,txt,y,sz*(lerp(1.3,1,ease((t-st)/0.15))),fill=col,sw=12,a=al)
        item(tn,"NOT IN THE",360,110,WH); item(tn+0.25,"ANCIENT MYTH",490,110,RED)
        item(tw,"ADDED BY A WRITER",680,80,WH); item(ty,"IN 1852",830,150,GOLD)
        item(ty+0.4,"(NATHANIEL HAWTHORNE)",960,56,WH)
def build():
    return [(0,LS(1),s_hook),(LS(1),wtime(1,"teacher")-0.1,S_SILENUS),(wtime(1,"teacher")-0.1,LS(2),S_TEACHER),
     (LS(2),LS(3),S_KING),(LS(3),LS(4),s_reward),(LS(4),LS(5),s_wish),(LS(5),LS(6),s_touch),(LS(6),LS(7),s_eat),
     (LS(7),LS(8),s_starve),(LS(8),LS(9),s_river),(LS(9),LS(10),s_crazy),(LS(10),LS(11),s_real),(LS(11),99,s_daughter)]
SHOTS=build()

def outro(cr,t):
    o=TOTAL-2.0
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
    if L[0]["end"]<=t<TOTAL-2.0: caption(cr,t)
    outro(cr,t); return s

def cuts():
    h=[[a,"whoosh"] for a,b,f in SHOTS[1:]]
    h+=[[0.02,"big"],[wtime(0,"wish"),"boom"],[wtime(0,"starved"),"big"],[wtime(4,"gold"),"boom"],[wtime(5,"shining"),"big"],[wtime(6,"wine"),"big"],[wtime(7,"begged"),"boom"],[LS(9),"riser"],[LS(10),"big"],[wtime(10,"coins"),"boom"],[wtime(11,"not"),"boom"],[wtime(11,"1852"),"big"]]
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
