# Gods08 - Arachne vs Athena (spiders = arachnids) (retention style: fast cuts, camera kicks, word-by-word captions)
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
def s_hook(cr,t,a,b):
    cr_g[0]=cr; ta=wtime(0,"Athena"); tp=wtime(0,"paid")
    if t<ta:
        foc("hil_spinner",t,a,ta,0.7,0.48,2.2,0.7,0.5,1.7); grad_over(cr,0.5,0.6)
        al=ease((t-a)/0.15); text_center(cr,"A MORTAL GIRL",420,110*lerp(1.3,1,al),fill=WH,sw=12,a=al)
    elif t<tp:
        foc("athena",t,ta,tp,0.59,0.26,3.2,0.59,0.25,2.5); grad_over(cr,0.5,0.6)
        al=ease((t-ta)/0.12); text_center(cr,"VS ATHENA",420,140*lerp(1.3,1,al),fill=GOLD,sw=12,a=al)
    else:
        foc("spider",t,tp,b,0.55,0.48,2.4,0.55,0.45,1.6); grad_over(cr,0.5,0.6)
        cr.set_source_rgba(0.5,0,0,0.25*max(0,1-(t-tp)/0.5)); cr.paint()
        al=ease((t-tp)/0.12); text_center(cr,"SHE PAID",400,130*lerp(1.3,1,al),fill=WH,sw=12,a=al)
        if t>wtime(0,"forever"): al=ease((t-wtime(0,"forever"))/0.12); text_center(cr,"FOREVER",560,140*lerp(1.3,1,al),fill=RED,sw=12,a=al)
S_NAME=shot("hil_spinner",0.62,0.5,1.25,0.68,0.5,1.6,[((1,"Arachne"),"ARACHNE",400,160,GOLD),((1,"gifted"),"A GIFTED WEAVER",570,90,WH)])
S_TAUGHT=shot("giordano",0.6,0.25,2.0,0.62,0.22,2.6,[((1,"taught"),"TAUGHT BY ATHENA?",420,90,GOLD)])
S_LAUGH=shot("hil_spinner",0.4,0.62,2.2,0.5,0.58,1.6,[((2,"goddess"),"\"NO GODDESS",400,105,WH),((2,"taught"),"TAUGHT ME\"",550,105,WH)])
S_COMPETE=shot("athena",0.5,0.3,1.3,0.58,0.26,2.0,[((2,"come"),"LET HER COME",420,110,WH),((2,"compete"),"AND COMPETE",570,110,RED)])
S_OLD=shot("hil_old",0.6,0.55,2.4,0.6,0.52,3.0,[((3,"disguised"),"DISGUISED",400,120,WH),((3,"old"),"AS AN OLD WOMAN",550,92,GOLD)])
S_WARN=shot("hil_old",0.5,0.5,1.4,0.55,0.52,1.9,[((3,"warned"),"BEG FOR",420,110,WH),((3,"forgiveness"),"FORGIVENESS",570,120,GOLD)],dark=0.1)
S_NO=shot("hil_spinner",0.72,0.45,2.6,0.72,0.47,3.2,[((4,"refused"),"SHE REFUSED",420,130,RED)])
def s_reveal(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("giordano",t,a,b,0.6,0.28,1.15,0.62,0.24,1.6); grad_over(cr,0.45,0.6)
    fl=flash(t,[a+0.02],0.5); cr.set_source_rgba(1,0.95,0.8,0.7*fl); cr.paint()
    radial(cr,W*0.62,H*0.22,420+40*math.sin(t*4),GOLD,0.22)
    td=wtime(4,"disguise")
    al=ease(lt/0.15); text_center(cr,"THE GODDESS",400,110*lerp(1.3,1,al),fill=WH,sw=12,a=al)
    if t>td: al=ease((t-td)/0.15); text_center(cr,"REVEALED",560,140*lerp(1.3,1,al),fill=GOLD,sw=12,a=al)
S_GLORY=shot("hil_back",0.22,0.45,2.2,0.3,0.42,1.6,[((5,"glory"),"THE GODS IN GLORY",420,92,GOLD),((5,"mortals"),"+ MORTALS PUNISHED",560,82,RED)])
def s_scandal(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("hil_back",t,a,b,0.62,0.5,1.6,0.82,0.55,2.0); grad_over(cr,0.55,0.6)
    al=ease(lt/0.15); text_center(cr,"THE GODS' SCANDALS",400,90*lerp(1.3,1,al),fill=RED,sw=12,a=al)
    tz=wtime(6,"Zeus")
    if t>tz:
        al=ease((t-tz)/0.15); text_center(cr,"ZEUS IN DISGUISE:",540,80,fill=WH,sw=12,a=al)
        for k,(txt,y) in enumerate([("A BULL",650),("A SWAN",750),("GOLDEN RAIN",850)]):
            st=tz+0.35+0.4*k
            if t>st: al=ease((t-st)/0.12); text_center(cr,txt,y,90*lerp(1.3,1,al),fill=GOLD,sw=12,a=al)
def s_crazy(cr,t,a,b):
    lt=t-a; cr.set_source_rgb(0,0,0); cr.paint(); radial(cr,W/2,960,500+40*math.sin(t*8),(0.6,0.4,0.1),0.35)
    text_center(cr,"THE CRAZIEST",700,130,fill=(1,1,1),sw=12,a=ease(lt/0.15)); text_center(cr,"PART?",860,170,fill=GOLD,sw=14,a=ease((lt-0.3)/0.15) if lt>0.3 else 0)
S_FLAW=shot("giordano",0.63,0.23,2.8,0.63,0.22,3.4,[((8,"single"),"NOT ONE",400,130,WH),((8,"flaw"),"FLAW",560,170,GOLD)])
def s_rage(cr,t,a,b):
    cr_g[0]=cr; ts=wtime(8,"struck"); hits=[ts,wtime(8,"again"),ts+1.1]
    cr.save(); cam(cr,t,a,b,1.0,1.04,shake=14 if t>wtime(8,"tore") else 3)
    if t<ts: foc("houasse",t,a,ts,0.4,0.3,1.5,0.38,0.26,1.9)
    else: foc("houasse",t,ts,b,0.8,0.4,1.9,0.85,0.38,2.5)
    cr.restore(); grad_over(cr,0.5,0.6)
    fl=flash(t,hits,0.3); cr.set_source_rgba(0.7,0,0,0.08+0.45*fl); cr.paint()
    tt=wtime(8,"tore")
    if t>tt and t<ts: al=ease((t-tt)/0.12); text_center(cr,"TORE IT APART",420,110*lerp(1.3,1,al),fill=RED,sw=12,a=al)
    if t>=ts:
        al=ease((t-ts)/0.12); text_center(cr,"STRUCK HER",420,130*lerp(1.3,1,al),fill=RED,sw=12,a=al)
        if t>hits[1]: al=ease((t-hits[1])/0.12); text_center(cr,"AGAIN & AGAIN",570,100,fill=WH,sw=12,a=al)
def s_potion(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("tempesta",t,a,b,0.5,0.28,2.0,0.42,0.3,2.6); grad_over(cr,0.5,0.6)
    cr.set_source_rgba(0.15,0.0,0.25,0.3); cr.paint(); radial(cr,W*0.4,H*0.3,400,PURP,0.25+0.1*math.sin(t*6))
    embers(cr,t,seed=5,n=60,rise=160)
    tp=wtime(9,"potion")
    if t>tp: al=ease((t-tp)/0.15); text_center(cr,"A DARK POTION",420,110*lerp(1.3,1,al),fill=PURP,sw=12,a=al)
def s_shrink(cr,t,a,b):
    cr_g[0]=cr; lt=t-a; f=ease(lt/max(0.1,b-a))
    foc("tempesta",t,a,b,0.25,0.3,1.6,0.25,0.3,3.0); grad_over(cr,0.5,0.6)
    cr.set_source_rgba(0.15,0.0,0.25,0.25); cr.paint()
    sz=150*(1-0.55*f); text_center(cr,"SHRANK",420,sz,fill=WH,sw=12,a=1)
S_LEGS=shot("spider",0.3,0.7,2.2,0.42,0.6,1.5,[((9,"legs"),"THIN, LONG LEGS",420,100,RED)])
S_LIVE=shot("spider",0.55,0.45,1.0,0.55,0.45,1.3,[((10,"Live"),"\"LIVE ON...",400,120,WH),((10,"hang"),"...BUT WEAVE FOREVER\"",560,80,GOLD)])
def s_name(cr,t,a,b):
    cr_g[0]=cr; lt=t-a
    foc("spider",t,a,b,0.5,0.4,1.4,0.5,0.4,1.7); cr.set_source_rgba(0,0,0,0.55); cr.paint()
    k=1-ease((t-(TOTAL-2.4))/0.3) if t>TOTAL-2.4 else 1
    def item(txt,y,sz,col,t0):
        if t>=t0: al=ease((t-t0)/0.15)*k; text_center(cr,txt,y,sz*lerp(1.3,1,al if k==1 else 1),fill=col,sw=12,a=al)
    item("ARACHNE",330,130,GOLD,wtime(11,"name"))
    item("↓",450,80,WH,wtime(11,"spiders"))
    item("ARACHNIDS",570,130,WH,wtime(11,"arachnids"))
    item("ARACHNOPHOBIA",730,105,RED,wtime(11,"Arachnophobia"))
def build():
    return [(0,LS(1),s_hook),(LS(1),wtime(1,"people"),S_NAME),(wtime(1,"people"),LS(2),S_TAUGHT),
     (LS(2),wtime(2,"let"),S_LAUGH),(wtime(2,"let"),LS(3),S_COMPETE),(LS(3),wtime(3,"warned"),S_OLD),(wtime(3,"warned"),LS(4),S_WARN),
     (LS(4),wtime(4,"goddess")-0.1,S_NO),(wtime(4,"goddess")-0.1,LS(5),s_reveal),(LS(5),LS(6),S_GLORY),(LS(6),LS(7),s_scandal),
     (LS(7),LS(8),s_crazy),(LS(8),wtime(8,"rage")-0.1,S_FLAW),(wtime(8,"rage")-0.1,LS(9),s_rage),
     (LS(9),wtime(9,"shrank")-0.1,s_potion),(wtime(9,"shrank")-0.1,wtime(9,"fingers"),s_shrink),(wtime(9,"fingers"),LS(10),S_LEGS),
     (LS(10),LS(11),S_LIVE),(LS(11),99,s_name)]
SHOTS=build()

def outro(cr,t):
    o=TOTAL-2.4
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
    if L[0]["end"]<=t<TOTAL-2.4: caption(cr,t)
    outro(cr,t); return s

def cuts():
    h=[[a,"whoosh"] for a,b,f in SHOTS[1:]]
    h+=[[0.02,"big"],[wtime(0,"Athena"),"boom"],[wtime(0,"paid"),"big"],[wtime(4,"goddess")-0.1,"boom"],[wtime(6,"Zeus"),"big"],[LS(7),"riser"],[LS(8),"big"],[wtime(8,"rage")-0.1,"boom"],[wtime(8,"struck"),"boom"],[wtime(9,"potion"),"big"],[wtime(11,"arachnids"),"boom"]]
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
