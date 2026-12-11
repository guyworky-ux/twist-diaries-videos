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

# ---------------- Gods13: The binding of Fenrir ----------------
BLUE=(0.55,0.85,1)
TINT={'hardy','bauer_tyr','dwarves','odin'}
def s_hook(cr,t,a,b):
    cr_g[0]=cr; tw=wtime(0,"wolf"); te=wtime(0,"end")
    cr.save(); cam(cr,t,a,b,1.0,1.1,shake=6 if t>tw else 0); foc("hardy",t,a,b,0.3,0.32,1.5,0.3,0.34,1.9); cr.restore(); grad_over(cr,0.55,0.6)
    T(cr,t,a,"A WOLF SO",260,110,WH); T(cr,t,wtime(0,"dangerous"),"DANGEROUS",400,130,RED)
    redflash(cr,t,te,0.0)
    T(cr,t,wtime(0,"chain"),"CHAINED UNTIL",1480,90,WH); T(cr,t,te,"THE END OF THE WORLD",1610,84,GOLD)
def s_intro(cr,t,a,b):
    cr_g[0]=cr; tf=wtime(1,"grew")
    if t<tf-0.1:
        cr.save(); cam(cr,t,a,tf,1.0,1.06); foc("bauer_tyr",t,a,tf,0.45,0.62,1.6,0.42,0.62,2.0); cr.restore(); grad_over(cr,0.5,0.6)
        T(cr,t,wtime(1,"Fenrir"),"FENRIR",360,170,GOLD); T(cr,t,wtime(1,"Loki"),"SON OF LOKI",1560,100,WH)
    else:
        cr.save(); cam(cr,t,tf,b,1.0,1.08); foc("bauer_tyr",t,tf-0.1,b,0.72,0.6,1.5,0.76,0.58,2.0); cr.restore(); grad_over(cr,0.5,0.6)
        T(cr,t,tf-0.1,"HE GREW SO FAST...",320,86,WH); T(cr,t,wtime(1,"Tyr"),"ONLY TYR",460,140,GOLD); T(cr,t,wtime(1,"feed"),"DARED TO FEED HIM",1560,90,WH)
def s_chains(cr,t,a,b):
    cr_g[0]=cr; ts=wtime(2,"snapped"); tt=wtime(2,"twice"); tsh=wtime(2,"shattered")
    sh=9 if (ts<t<ts+0.5 or tsh<t<tsh+0.5) else 0
    cr.save(); cam(cr,t,a,b,1.0,1.12,shake=sh)
    if t<tt-0.1: foc("hardy",t,a,tt,0.55,0.55,2.0,0.6,0.5,2.4)
    else: foc("hardy",t,tt-0.1,b,0.35,0.6,1.6,0.35,0.55,2.1)
    cr.restore(); grad_over(cr,0.5,0.6)
    if t<tt-0.1:
        T(cr,t,wtime(2,"iron"),"AN IRON CHAIN",320,110,WH); redflash(cr,t,ts,0.0); T(cr,t,ts,"SNAPPED",1560,170,RED)
    else:
        T(cr,t,tt-0.1,"TWICE AS STRONG",320,100,WH); redflash(cr,t,tsh,0.0); T(cr,t,tsh,"SHATTERED",1560,160,RED)
def s_dwarves(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.08); foc("dwarves",t,a,b,0.5,0.45,1.3,0.5,0.5,1.6); cr.restore(); grad_over(cr,0.55,0.6)
    embers(cr,t,seed=4,n=40,rise=200)
    T(cr,t,wtime(3,"dwarves"),"THE DWARVES",300,120,WH); T(cr,t,wtime(3,"silk"),"SOFT AS SILK",1450,90,WH)
    if t>wtime(3,"Gleipnir"): sparkles(cr,t,seed=2,n=24,area=(80,1500,W-80,1760)); T(cr,t,wtime(3,"Gleipnir"),"GLEIPNIR",1620,160,GOLD)
def s_crazy(cr,t,a,b):
    lt=t-a; tsix=wtime(4,"six")
    cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,520+40*math.sin(t*8),(0.45,0.3,0.05),0.4)
    text_center(cr,"THE CRAZIEST",620,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",780,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
    if t>tsix: al=ease((t-tsix)/0.2); text_center(cr,"6",1010,260*lerp(1.4,1,al),fill=RED,sw=14,a=al); text_center(cr,"IMPOSSIBLE THINGS",1160,84,fill=WH,sw=12,a=al)
ITEMS=[("footsteps","A CAT'S FOOTSTEPS"),("beard","A WOMAN'S BEARD"),("roots","A MOUNTAIN'S ROOTS"),("sinews","A BEAR'S SINEWS"),("breath","A FISH'S BREATH"),("spit","A BIRD'S SPIT")]
def s_six(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.06); foc("sam",t,a,b,0.5,0.85,1.6,0.5,0.85,2.0); cr.restore()
    cr.set_source_rgba(0,0,0,0.62); cr.paint()
    for k,(trig,txt) in enumerate(ITEMS):
        st=wtime(5,trig)
        if t>=st:
            al=ease((t-st)/0.15); y=230+k*150
            radial(cr,W/2,y-30,300,(1,0.75,0.2),0.18*al)
            text_center(cr,f"{k+1}. {txt}",y,78*lerp(1.3,1,al),fill=GOLD if k%2==0 else WH,sw=12,a=al)
def s_trick(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.1); foc("sam",t,a,b,0.4,0.55,1.7,0.42,0.52,2.3); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(6,"trick"),"A TRICK?",320,150,RED); T(cr,t,wtime(6,"hand"),"A HAND",1450,130,WH); T(cr,t,wtime(6,"mouth"),"IN HIS MOUTH",1590,110,GOLD)
def s_tyr(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.1); foc("bauer_tyr",t,a,b,0.8,0.55,1.8,0.82,0.5,2.4); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(7,"Only"),"ONLY TYR",360,160,GOLD); T(cr,t,wtime(7,"forward"),"STEPPED FORWARD",1560,96,WH)
def s_bite(cr,t,a,b):
    cr_g[0]=cr; tb=wtime(8,"bit")
    cr.save(); cam(cr,t,a,b,1.0,1.12,shake=10 if tb<t<tb+0.6 else 0); foc("sam",t,a,b,0.55,0.4,1.4,0.62,0.38,2.4); cr.restore(); grad_over(cr,0.5,0.6)
    T(cr,t,wtime(8,"held"),"THE RIBBON HELD",300,96,WH); T(cr,t,wtime(8,"laughed"),"THE GODS LAUGHED",430,90,GOLD)
    redflash(cr,t,tb,0.0)
    if t>tb: cr.set_source_rgba(0.5,0,0,0.4*ease((t-tb)/0.25)); cr.paint(); T(cr,t,tb,"HIS HAND",1580,170,RED)
def s_twist(cr,t,a,b):
    cr_g[0]=cr; cr.save(); cam(cr,t,a,b,1.0,1.08); foc("dwarves",t,a,b,0.45,0.62,1.5,0.45,0.66,2.0); cr.restore(); grad_over(cr,0.5,0.6)
    cr.set_source_rgba(0,0,0,0.3); cr.paint(); sparkles(cr,t,seed=5,n=22,a=0.6)
    T(cr,t,a,"THE TWIST?",280,130,GOLD); T(cr,t,wtime(9,"silently"),"CATS: SILENT",450,96,WH); T(cr,t,wtime(9,"roots"),"MOUNTAINS: NO ROOTS",580,84,WH)
    T(cr,t,wtime(9,"used"),"ALL USED UP",1580,140,RED)
def s_rag(cr,t,a,b):
    cr_g[0]=cr; to=wtime(10,"swallow")
    if t<to-0.1:
        cr.save(); cam(cr,t,a,to,1.0,1.1,shake=6); foc("doepler",t,a,to,0.45,0.18,1.3,0.45,0.2,1.7); cr.restore(); grad_over(cr,0.5,0.6)
        redflash(cr,t,a+0.05,0.08); T(cr,t,wtime(10,"Ragnarok"),"RAGNAROK",360,160,RED); T(cr,t,wtime(10,"free"),"HE BREAKS FREE",1560,100,WH)
    else:
        cr.save(); cam(cr,t,to-0.1,b,1.0,1.15,shake=4); foc("odin",t,to-0.1,b,0.4,0.3,1.4,0.4,0.25,2.2); cr.restore(); grad_over(cr,0.5,0.6)
        cr.set_source_rgba(0.4,0,0,0.25); cr.paint()
        T(cr,t,to-0.1,"AND SWALLOWS",320,110,WH); T(cr,t,wtime(10,"Odin"),"ODIN",480,200,RED)
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(2),s_intro),(LS(2),LS(3),s_chains),(LS(3),LS(4),s_dwarves),(LS(4),LS(5),s_crazy),
     (LS(5),LS(6),s_six),(LS(6),LS(7),s_trick),(LS(7),LS(8),s_tyr),(LS(8),LS(9),s_bite),(LS(9),LS(10),s_twist),(LS(10),99,s_rag)]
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
    h+=[[0.02,"big"],[wtime(0,"dangerous"),"boom"],[wtime(0,"end"),"big"],[wtime(1,"Fenrir"),"boom"],[wtime(1,"Tyr"),"boom"],[wtime(2,"snapped"),"big"],[wtime(2,"shattered"),"big"],[wtime(3,"Gleipnir"),"boom"],[LS(4),"riser"],[wtime(4,"six"),"big"],
        [wtime(5,"footsteps"),"boom"],[wtime(5,"beard"),"boom"],[wtime(5,"roots"),"boom"],[wtime(5,"sinews"),"boom"],[wtime(5,"breath"),"boom"],[wtime(5,"spit"),"boom"],[wtime(6,"trick"),"boom"],[wtime(7,"Only"),"boom"],[wtime(8,"bit"),"big"],[wtime(9,"used"),"boom"],[wtime(10,"Ragnarok"),"big"],[wtime(10,"Odin"),"big"]]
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
