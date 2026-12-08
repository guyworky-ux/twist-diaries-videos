# Gods10 - Thor dressed as a bride to get Mjolnir back (Thrymskvida, Poetic Edda)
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

# ---------------- Gods10: Thor the bride ----------------
def s_hook(cr,t,a,b):
    cr_g[0]=cr; tb=wtime(0,"bride")
    if t<tb-0.25:
        foc("g5_thor",t,a,tb,0.42,0.22,2.0,0.42,0.2,2.5); grad_over(cr,0.5,0.6)
        T(cr,t,a,"THOR",420,170,GOLD); T(cr,t,wtime(0,"strongest"),"THE STRONGEST GOD",580,80,WH)
    else:
        cr.save(); cam(cr,t,tb-0.25,b,1.1,1.0); foc("bride",t,tb-0.25,b,0.5,0.2,1.6,0.5,0.22,1.25); cr.restore(); grad_over(cr,0.5,0.6)
        T(cr,t,tb-0.25,"DRESSED AS",420,110,WH); T(cr,t,tb,"A BRIDE?!",580,160,RED)
def s_gone(cr,t,a,b):
    cr_g[0]=cr; tg=wtime(1,"gone")
    cr.save(); cam(cr,t,a,b,1.0,1.05,shake=7 if t>tg else 0); foc("frolich",t,a,b,0.5,0.12,1.3,0.48,0.1,1.7); cr.restore()
    grad_over(cr,0.5,0.6); redflash(cr,t,tg,0.08)
    T(cr,t,wtime(1,"Mjolnir"),"MJOLNIR",1500,150,GOLD)
    if t>tg:
        al=ease((t-tg)/0.15); text_center(cr,"GONE",1680,190*lerp(1.4,1,al),fill=RED,sw=14,a=al)
S_THRYM=shot("g5_thor",0.5,0.85,1.6,0.45,0.8,2.1,[((2,"Thrym"),"THRYM",400,160,RED),((2,"giant"),"A GIANT",560,100,WH),((2,"eight"),"8 LEAGUES",1500,120,GOLD),((2,"under"),"UNDERGROUND",1640,90,WH)])
def s_price(cr,t,a,b):
    cr_g[0]=cr; foc("freyja",t,a,b,0.62,0.3,1.5,0.62,0.28,1.9); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(3,"price"),"HIS PRICE:",400,120,WH); T(cr,t,wtime(3,"Freyja"),"FREYJA",560,170,GOLD)
    T(cr,t,wtime(3,"wife"),"AS HIS WIFE",720,96,WH)
def s_furious(cr,t,a,b):
    cr_g[0]=cr; tf=wtime(4,"furious"); tn=wtime(4,"burst")
    cr.save(); cam(cr,t,a,b,1.0,1.04,shake=9 if t>tf else 0); foc("freyja",t,a,b,0.65,0.32,2.2,0.65,0.34,2.8); cr.restore()
    grad_over(cr,0.5,0.6); redflash(cr,t,tf,0.1)
    T(cr,t,tf,"FURIOUS",420,160,RED)
    if t>tn: sparkles(cr,t,seed=5,n=50,area=(200,700,880,1200)); T(cr,t,tn,"HER NECKLACE",1500,100,WH); T(cr,t,tn+0.2,"BURST APART",1640,110,GOLD)
def s_veil(cr,t,a,b):
    cr_g[0]=cr; tl=wtime(5,"Loki")
    if t<tl-0.2:
        foc("bride",t,a,tl,0.5,0.25,1.3,0.48,0.2,1.7); grad_over(cr,0.5,0.6)
        T(cr,t,wtime(5,"veil"),"A WEDDING VEIL",420,100,WH)
    else:
        foc("hloki",t,tl-0.2,b,0.62,0.3,1.7,0.62,0.32,2.1); grad_over(cr,0.5,0.6)
        T(cr,t,tl-0.2,"LOKI",420,170,PURP); T(cr,t,wtime(5,"bridesmaid"),"= BRIDESMAID",580,110,WH)
def s_feast(cr,t,a,b):
    cr_g[0]=cr; draw_fit(cr,"smith",t,a,b,1.0,1.1); cr.set_source_rgba(0,0,0,0.15); cr.paint()
    items=[(wtime(6,"ox"),"1 WHOLE OX"),(wtime(6,"salmon"),"8 SALMON"),(wtime(6,"barrels"),"3 BARRELS OF MEAD")]
    for k,(st,txt) in enumerate(items):
        if t>=st:
            al=ease((t-st)/0.15); y=1480+k*120
            text_center(cr,txt,y,(92 if k<2 else 80)*lerp(1.3,1,al),fill=GOLD if k==2 else WH,sw=12,a=al)
    T(cr,t,a,"THE BRIDE ATE...",250,90,WH)
def s_whisper(cr,t,a,b):
    cr_g[0]=cr; foc("hloki",t,a,b,0.62,0.31,2.4,0.62,0.31,3.0); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(7,"excited"),"\"SHE WAS SO EXCITED",420,76,WH); T(cr,t,wtime(7,"eaten"),"SHE HASN'T EATEN",560,90,GOLD)
    T(cr,t,wtime(7,"eight"),"IN 8 NIGHTS!\"",700,110,GOLD)
def s_crazy(cr,t,a,b):
    cr_g[0]=cr; th=wtime(8,"Thrym")
    if t<th:
        lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.5,0.1,0.05),0.4)
        text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
    else:
        draw_fit(cr,"smith",t,th,b,1.1,1.3); cr.set_source_rgba(0,0,0,0.2); cr.paint()
        T(cr,t,wtime(8,"hammer"),"THE HAMMER",1480,110,GOLD); T(cr,t,wtime(8,"bless"),"TO BLESS THE BRIDE",1600,80,WH)
        T(cr,t,wtime(8,"lap"),"IN HER LAP",1720,110,RED)
def s_kill(cr,t,a,b):
    cr_g[0]=cr; tg=wtime(9,"grabbed")
    cr.save(); cam(cr,t,a,b,1.05,1.2,shake=12); foc("frolich",t,a,b,0.45,0.15,1.2,0.45,0.15,1.5); cr.restore()
    grad_over(cr,0.5,0.6); redflash(cr,t,tg,0.15)
    bolt(cr,W*0.55,0,W*0.45,700,seed=int(t*10),width=6,a=0.7 if (t*10)%3<1 else 0.0)
    T(cr,t,tg,"THOR STRIKES",1500,120,GOLD); T(cr,t,wtime(9,"survived"),"NO GIANT SURVIVED",1650,90,RED)
def s_real(cr,t,a,b):
    cr_g[0]=cr; draw_fit(cr,"pendant",t,a,b,1.0,1.08)
    T(cr,t,wtime(10,"real"),"A REAL CUSTOM?",300,110,GOLD)
    T(cr,t,wtime(10,"blessing"),"THOR'S HAMMER",1480,100,WH); T(cr,t,wtime(10,"Viking"),"BLESSED WEDDINGS",1600,96,GOLD)
    T(cr,t,wtime(10,"historians")+0.3,"Viking-age Mjolnir pendant",1720,46,WH)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(2),s_gone),(LS(2),LS(3),S_THRYM),(LS(3),LS(4),s_price),(LS(4),LS(5),s_furious),
     (LS(5),LS(6),s_veil),(LS(6),LS(7),s_feast),(LS(7),LS(8),s_whisper),(LS(8),LS(9),s_crazy),(LS(9),LS(10),s_kill),(LS(10),99,s_real)]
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
    h+=[[0.02,"big"],[wtime(0,"bride"),"big"],[wtime(1,"gone"),"boom"],[wtime(2,"Thrym"),"boom"],[wtime(4,"furious"),"big"],[wtime(5,"Loki"),"boom"],[wtime(6,"ox"),"boom"],[wtime(6,"barrels"),"boom"],[LS(8),"riser"],[wtime(8,"Thrym"),"boom"],[wtime(9,"grabbed"),"big"],[wtime(10,"real"),"boom"]]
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
