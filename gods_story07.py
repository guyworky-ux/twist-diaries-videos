# Gods07 - Isis poisons Ra for his secret name (spell against snakebite) (retention style: fast cuts, camera kicks, word-by-word captions)
import cairo, math, json, random, sys, subprocess
from godsgfx import *

import numpy as np
from PIL import Image, ImageEnhance
IMG={}
TINT=set()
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
S_HOOK=shot("isis",0.68,0.26,3.0,0.66,0.32,1.5,[(None,"SHE POISONED",400,110,WH),((0,"king"),"THE KING OF GODS",560,90,RED)])
S_SPIT=shot("ra",0.52,0.26,2.6,0.52,0.24,3.3,[((0,"spit"),"WITH HIS OWN SPIT",420,92,GOLD)])
S_RA=shot("ra",0.48,0.12,2.2,0.5,0.3,1.15,[(None,"RA",400,160,GOLD),((1,"sun"),"THE SUN GOD",570,100,WH)])
S_OLD=shot("ra",0.56,0.27,3.0,0.56,0.29,3.8,[((1,"old"),"SO OLD...",420,120,WH),((1,"drooled"),"HE DROOLED",570,110,GOLD)],dark=0.1)
S_GATHER=shot("isis",0.4,0.62,2.6,0.42,0.58,2.0,[((2,"spit"),"HIS SPIT",420,120,GOLD),((2,"dirt"),"+ DIRT",570,110,WH)])
S_SNAKE=shot("snake",0.3,0.56,1.1,0.22,0.56,2.2,[((2,"venomous"),"A VENOMOUS SNAKE",420,92,RED)])
S_PATH=shot("snake",0.75,0.45,1.6,0.45,0.55,1.15,[(None,"HIDDEN",420,120,WH),((3,"path"),"ON HIS PATH",570,100,GOLD)],dark=0.1)
def s_bite(cr,t,a,b):
    cr_g[0]=cr; lt=t-a; tb=wtime(3,"bit")
    cr.save(); cam(cr,t,a,b,1.0,1.05,shake=12 if t>tb else 2)
    foc("apep",t,a,b,0.6,0.8,1.8,0.58,0.8,2.6); cr.restore(); grad_over(cr,0.5,0.6)
    fl=flash(t,[tb],0.4); cr.set_source_rgba(0.7,0,0,0.1+0.45*fl); cr.paint()
    if t>tb: text_center(cr,"IT BIT HIM",420,140,fill=RED,sw=12,a=ease((t-tb)/0.12))
S_FIRE=shot("ra",0.52,0.3,1.6,0.52,0.28,2.4,[((4,"fire"),"LIKE FIRE",420,140,RED)],red=(4,"burned"))
S_NOGOD=shot("tomb",0.5,0.5,1.15,0.62,0.4,1.5,[((4,"gods"),"NO GOD",420,130,WH),((4,"heal"),"COULD HEAL HIM",570,96,RED)],dark=0.2)
def s_whisper(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("isis",t,a,b,0.68,0.27,1.8,0.68,0.27,2.6); grad_over(cr,0.55,0.6)
    radial(cr,W*0.62,H*0.3,330+30*math.sin(t*4),GOLD,0.2)
    ts=wtime(5,"secret")
    if t>=ts: al=ease((t-ts)/0.15); text_center(cr,"YOUR SECRET",420,110*lerp(1.3,1,al),fill=WH,sw=12,a=al); text_center(cr,"NAME",570,150*lerp(1.3,1,al),fill=GOLD,sw=12,a=al)
S_SAVE=shot("isis",0.66,0.42,1.5,0.66,0.4,1.1,[((5,"save"),"AND I'LL SAVE YOU",420,90,GREEN)])
S_TRICK=shot("ra",0.5,0.25,1.3,0.5,0.25,1.7,[((6,"trick"),"A TRICK",420,140,RED)])
def s_names(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("khepri",t,a,b,0.62,0.32,1.9,0.6,0.4,1.25); grad_over(cr,0.6,0.6)
    cr.set_source_rgba(0,0,0,0.25); cr.paint()
    for word,(txt,sub),y in [("Khepri",("KHEPRI","DAWN"),330),("noon",("RA","NOON"),500),("Atum",("ATUM","DUSK"),670)]:
        st=wexact(6,word) if word!="noon" else wtime(6,"noon")-0.25
        if t>=st:
            al=ease((t-st)/0.15); text_center(cr,txt+" · "+sub,y,100*lerp(1.3,1,al),fill=GOLD if word!="noon" else WH,sw=12,a=al)
S_WORSE=shot("apep",0.6,0.8,2.0,0.6,0.78,2.9,[((7,"stronger"),"STRONGER",420,150,RED)],red=(7,"poison"))
def s_crazy(cr,t,a,b):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.6,0.4,0.1),0.35)
    text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
S_TRUE=shot("ra",0.5,0.1,2.0,0.5,0.16,1.4,[((9,"true"),"HIS TRUE NAME",420,110,GOLD)])
def s_pass(cr,t,a,b):
    cr_g[0]=cr; lt=t-a; th=wtime(9,"hers"); f=ease(lt/max(0.1,b-a))
    foc("isis",t,a,b,0.66,0.3,2.2,0.66,0.3,1.6); grad_over(cr,0.5,0.6)
    radial(cr,W*0.6,H*0.32,250+300*f,GOLD,0.15+0.3*f); embers(cr,t,seed=7,n=50,rise=220)
    text_center(cr,"FROM HIS BODY",420,100,fill=WH,sw=12,a=ease(lt/0.15))
    if t>th: text_center(cr,"INTO HERS",570,130,fill=GOLD,sw=12,a=ease((t-th)/0.12))
S_HEALED=shot("isis",0.62,0.45,1.15,0.62,0.4,1.45,[((9,"healed"),"HEALED",420,140,GREEN),((9,"else"),"NO ONE ELSE KNEW",580,90,GOLD)])
S_PAPYRUS=shot("papyrus",0.25,0.5,2.2,0.75,0.5,2.2,[(None,"REAL PAPYRI",400,110,GOLD),((10,"thousand"),"3,000+ YEARS AGO",560,92,WH)])
def s_spell(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("papyrus",t,a,b,0.5,0.5,1.25,0.5,0.5,1.5); cr.set_source_rgba(0.05,0.03,0.02,0.62); cr.paint()
    radial(cr,W/2,700,520+30*math.sin(t*5),(0.75,0.5,0.15),0.3)
    k=1-ease((t-(TOTAL-3.0))/0.3) if t>TOTAL-3.0 else 1
    def item(txt,y,sz,col,t0):
        if t>=t0: al=ease((t-t0)/0.15)*k; text_center(cr,txt,y,sz*lerp(1.3,1,al if k==1 else 1),fill=col,sw=12,a=al)
    item("A MAGIC SPELL",300,120,GOLD,wtime(10,"magic")); tm=wtime(10,"magic")
    if t>=tm: radial(cr,W/2,300,300,GOLD,0.25*max(0,1-(t-tm)/0.6))
    item("TO CURE",470,90,WH,wtime(10,"cure"))
    item("SNAKEBITES",600,120,GREEN,wtime(10,"snakebites"))
    item("+ SCORPION STINGS",740,90,RED,wtime(10,"scorpion"))
def build():
    return [(0,wtime(0,"using"),S_HOOK),(wtime(0,"using"),LS(1),S_SPIT),(LS(1),wtime(1,"had"),S_RA),(wtime(1,"had"),LS(2),S_OLD),
     (LS(2),wtime(2,"shaped"),S_GATHER),(wtime(2,"shaped"),LS(3),S_SNAKE),(LS(3),wtime(3,"when"),S_PATH),(wtime(3,"when"),LS(4),s_bite),
     (LS(4),wtime(4,"not"),S_FIRE),(wtime(4,"not"),LS(5),S_NOGOD),(LS(5),wtime(5,"will")-0.15,s_whisper),(wtime(5,"will")-0.15,LS(6),S_SAVE),
     (LS(6),wexact(6,"Khepri"),S_TRICK),(wexact(6,"Khepri"),LS(7),s_names),(LS(7),LS(8),S_WORSE),(LS(8),LS(9),s_crazy),
     (LS(9),wtime(9,"pass"),S_TRUE),(wtime(9,"pass"),wtime(9,"healed")-0.1,s_pass),(wtime(9,"healed")-0.1,LS(10),S_HEALED),
     (LS(10),wtime(10,"as"),S_PAPYRUS),(wtime(10,"as"),99,s_spell)]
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
    h+=[[0.02,"big"],[wtime(0,"poisoned"),"boom"],[wtime(3,"bit"),"boom"],[wtime(4,"fire"),"big"],[wtime(5,"secret"),"boom"],[LS(8),"riser"],[LS(9),"big"],[wtime(9,"healed"),"boom"],[wtime(10,"magic"),"big"]]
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
