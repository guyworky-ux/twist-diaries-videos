# Gods03 v2 - Kronos (retention style: fast cuts, camera kicks, word-by-word captions)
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
def kronos(cr,x,y,s,t,pose="stand",mouth=0.0):
    human(cr,x,y,s,KR,pose=pose,beard=True,t=t); k=s/600; crown(cr,x,y-k*600,k*150)
    if mouth>0: radial(cr,x,y-k*500,k*60*mouth,(0.9,0.15,0.05),0.9)

# ---------------- shots: f(cr,t,a,b) ----------------
def s_hook(cr,t,a,b):
    lt=t-a
    draw_img(cr,"hook",t,a,b,1.05,1.3,0.45,0.55,0.3,0.4,cb=0.07)
    embers(cr,t,seed=3,n=60,rise=200)
    s=ease(lt/0.15); text_center(cr,"HE ATE HIS",1180,140*lerp(1.5,1,s),sw=16,a=s)
    text_center(cr,"CHILDREN.",1370,170*lerp(1.5,1,s),fill=(1,0.3,0.2),sw=16,a=s)
def s_king(cr,t,a,b):
    vgrad(cr,[(0,(0.08,0.06,0.03)),(0.6,(0.4,0.28,0.1)),(1,(0.05,0.03,0.02))]); radial(cr,W/2,800,700,(1,0.75,0.3),0.35)
    cr.save(); cam(cr,t,a,b,1.25,1.0,cy=900)
    cr.set_source_rgb(0.03,0.02,0.01); cr.rectangle(W/2-330,500,660,1100); cr.fill(); cr.rectangle(W/2-440,1600,880,400); cr.fill()
    kronos(cr,W/2,1650,1150,t); sickle(cr,W/2+330,1150,1.5,0.4); cr.restore()
    text_center(cr,"KRONOS",380,170,fill=GOLD,sw=14,a=ease((t-a)/0.2))
def s_prophecy(cr,t,a,b):
    lt=t-a
    vgrad(cr,[(0,(0.01,0.01,0.05)),(1,(0.08,0.05,0.15))]); stars(cr,t,250,seed=5); clouds(cr,t,600,(0.4,0.3,0.6),0.25,seed=4,speed=40)
    cr.save(); cam(cr,t,a,b,1.0,1.3,cy=1500); mountains(cr,1650,200,9,(0.02,0.01,0.03),peaks=6); kronos(cr,W/2,1900,800,t); cr.restore()
    radial(cr,W/2,560,260+30*math.sin(t*4),(0.6,0.5,1),0.45)
    text_center(cr,"“ONE OF YOUR CHILDREN",500,64,fill=(0.85,0.8,1),sw=8,a=ease(lt/0.3))
    text_center(cr,"WILL OVERTHROW YOU.”",600,64,fill=(0.85,0.8,1),sw=8,a=ease((lt-0.6)/0.3) if lt>0.6 else 0)
def s_father(cr,t,a,b):  # Kronos overthrew Ouranos: sickle flash over starry sky
    lt=t-a
    vgrad(cr,[(0,(0.0,0.0,0.04)),(1,(0.1,0.03,0.08))]); stars(cr,t,300,seed=1,yl=H)
    cr.save(); cam(cr,t,a,b,1.0,1.15,shake=3)
    kronos(cr,W*0.45,1950,1200,t,pose="raise")
    sickle(cr,W*0.45+1200/600*190,1950-1200/600*760,2.0,-0.5+lt*1.5)
    cr.restore()
    fl=flash(t,[a+0.4]); cr.set_source_rgba(1,0.9,0.8,fl*0.4); cr.paint()
def s_swallow(cr,t,a,b):
    lt=t-a
    vgrad(cr,[(0,(0.1,0.03,0.03)),(1,(0.02,0,0))])
    cr.save(); cam(cr,t,a,b,1.0,1.2,cy=900,shake=2)
    kronos(cr,W*0.62,2100,1700,t,pose="reach",mouth=0.8)
    radial(cr,W*0.25,1450,420,(1,0.6,0.3),0.45); human(cr,W*0.25,1750,560,KR,pose="reach",t=t)
    f=ease(lt/((b-a)*0.75))
    swaddle(cr,lerp(W*0.25+300,W*0.62,f),lerp(1260,560,f),1.0,a=1-ease((lt-(b-a)*0.8)/0.2) if lt>(b-a)*0.8 else 1)
    cr.restore()
NAMES=["HESTIA","DEMETER","HERA","HADES","POSEIDON"]
def s_names(cr,t,a,b):
    lt=t-a
    cr.set_source_rgb(0.02,0,0); cr.paint(); radial(cr,W/2,960,800,(0.5,0.08,0.05),0.5)
    for i,n in enumerate(NAMES):
        st=wtime(3,n)-a
        if lt>st:
            al=ease((lt-st)/0.12); y=380+i*170
            swaddle(cr,190,y-30,0.75,a=al*0.9)
            text_center(cr,n,y,lerp(150,105,al),fill=GOLD if i==4 else (1,1,1),sw=10,a=al)
def s_plan(cr,t,a,b):
    vgrad(cr,[(0,(0.06,0.03,0.08)),(1,(0.01,0,0.02))])
    cr.save(); cam(cr,t,a,b,1.35,1.15,cy=800)
    radial(cr,W/2,800,500,(1,0.6,0.3),0.5); human(cr,W/2,2000,1500,KR,pose="stand"); cr.restore()
    text_center(cr,"RHEA",420,160,fill=(1,0.8,0.6),sw=14,a=ease((t-a)/0.15))
def s_crete(cr,t,a,b):
    vgrad(cr,[(0,(0.05,0.1,0.2)),(0.5,(0.15,0.25,0.35)),(1,(0.02,0.03,0.05))],0,900)
    cr.set_source_rgb(0.02,0.02,0.03); cr.rectangle(0,900,W,1100); cr.fill()
    cr.save(); cam(cr,t,a,b,1.0,1.25,cy=1250)
    cr.set_source_rgb(0,0,0); cr.move_to(0,700); cr.curve_to(300,500,780,500,W,700); cr.line_to(W,0); cr.line_to(0,0); cr.close_path(); cr.fill()
    radial(cr,W/2,1300,500,(1,0.75,0.4),0.45); human(cr,W/2-120,1500,560,KR); swaddle(cr,W/2+120,1350,1.1)
    radial(cr,W/2+150,1350,140,(1,0.9,0.6),0.3+0.1*math.sin(t*3)); cr.restore()
    text_center(cr,"CRETE",400,130,fill=(0.7,0.9,1),sw=10,a=ease((t-a)/0.2))
def s_trick(cr,t,a,b):
    lt=t-a
    vgrad(cr,[(0,(0.1,0.03,0.03)),(1,(0.02,0,0))])
    cr.save(); cam(cr,t,a,b,1.0,1.12,cy=1100)
    kronos(cr,W*0.62,2100,1700,t,pose="reach",mouth=0.8)
    radial(cr,W*0.25,1450,420,(1,0.6,0.3),0.45); human(cr,W*0.25,1750,560,KR,pose="reach",t=t)
    f=ease(lt/(b-a)); swaddle(cr,lerp(W*0.25+300,W*0.62,f),lerp(1260,560,f),1.2,stone=True)
    cr.restore()
def s_gulp(cr,t,a,b):
    lt=t-a; d=b-a
    cr.set_source_rgb(0.05,0,0); cr.paint(); radial(cr,W/2,1000,700,(0.8,0.12,0.05),0.6)
    cr.save(); cam(cr,t,a,b,1.0,1.4,cy=1000,shake=7*ease((lt-d*0.45)/0.15) if lt>d*0.45 else 0)
    sc=lerp(0.9,0.15,ease((lt-d*0.4)/0.2)) if lt>d*0.4 else 0.9
    cr.set_source_rgb(0,0,0); cr.save(); cr.translate(W/2,980); cr.scale(1,sc); cr.arc(0,0,330,0,6.3); cr.restore(); cr.fill()
    if lt<d*0.45: swaddle(cr,W/2,lerp(300,980,ease(lt/(d*0.42))),1.3,stone=True)
    cr.set_source_rgb(0.08,0.02,0.02); cr.rectangle(0,0,W,560); cr.rectangle(0,1400,W,600); cr.fill(); cr.restore()
def s_zeus(cr,t,a,b):
    lt=t-a
    vgrad(cr,STORM); clouds(cr,t,400,(0.35,0.38,0.5),0.45,seed=9,speed=90)
    fl=flash(t,[a+0.02,a+0.8,a+1.7,a+2.6])
    cr.save(); cam(cr,t,a,b,1.3,1.0,cy=1000,shake=7*fl)
    human(cr,W/2,lerp(2000,1850,ease(lt/0.8)),1250,KR,pose="raise",beard=True)
    if fl>0.05: bolt(cr,W/2+240,0,W/2+250,1850-1250/600*720,seed=int(t*11),width=11,a=fl)
    cr.restore(); cr.set_source_rgba(0.8,0.85,1,fl*0.35); cr.paint()
    text_center(cr,"ZEUS",420,200*lerp(1.4,1,ease(lt/0.15)),fill=(0.75,0.85,1),sw=14,a=ease(lt/0.15))
def s_vomit(cr,t,a,b):
    lt=t-a; tg=wtime(8,"Then")-a
    vgrad(cr,[(0,(0.15,0.05,0.02)),(1,(0.03,0.01,0.01))])
    cr.save(); cam(cr,t,a,b,1.0,1.08,cy=1000,shake=5)
    kronos(cr,W*0.45,2300,1900,t,mouth=1.0); mx,my=W*0.45,2300-1900/600*500
    f=ease(lt/0.7); swaddle(cr,lerp(mx,W*0.9,f),lerp(my,1500,f*f),1.2,stone=True,rot=f*4)
    for i in range(5):
        st=tg+i*0.3
        if lt>st:
            g=ease((lt-st)/0.6); x=lerp(mx,120+i*200,g); y=lerp(my,1500+((i%2)*80),g)
            radial(cr,x,y-120,120,(1,0.85,0.5),0.5*g); human(cr,x,y,lerp(60,300,g),(0.02,0.01,0.01))
    cr.restore()
def s_war(cr,t,a,b):
    vgrad(cr,STORM); clouds(cr,t,500,(0.4,0.3,0.3),0.4,seed=11,speed=120)
    fl=flash(t,[a+i*0.55 for i in range(8)])
    cr.save(); cam(cr,t,a,b,1.0,1.2,cy=1100,shake=9*fl)
    mountains(cr,1700,500,4,(0.03,0.02,0.03),peaks=4); kronos(cr,W*0.75,1900,1100,t)
    human(cr,W*0.22,1800,900,KR,pose="raise",beard=True)
    if fl>0.05: bolt(cr,W*0.22+160,1800-900/600*720,W*0.72,900,seed=int(t*10),width=11,a=fl,branches=4)
    embers(cr,t,seed=8,n=70,rise=260); cr.restore(); cr.set_source_rgba(0.9,0.85,1,fl*0.3); cr.paint()
def s_crazy(cr,t,a,b):
    lt=t-a
    cr.set_source_rgb(0,0,0); cr.paint()
    cr.save(); cam(cr,t,a,b,1.0,1.3,cy=1000)
    radial(cr,W/2,1050,300+40*math.sin(t*8),(1,0.85,0.5),0.25)
    swaddle(cr,W/2,1050,2.2,stone=True,a=ease(lt/0.4)); cr.restore()
    text_center(cr,"THE STONE?",520,150,fill=GOLD,sw=14,a=ease((lt-0.2)/0.2) if lt>0.2 else 0)
def s_delphi(cr,t,a,b):
    lt=t-a; tc=wtime(11,"centuries")
    vgrad(cr,[(0,(0.3,0.25,0.4)),(0.55,(0.95,0.65,0.4)),(1,(0.2,0.12,0.1))]); radial(cr,W/2,900,500,(1,0.9,0.6),0.6)
    cr.save()
    if t<tc:
        cam(cr,t,a,tc,1.0,1.15,cy=1300); mountains(cr,1450,450,22,(0.25,0.15,0.15),peaks=3)
        temple(cr,W/2,1550,700,450,(0.12,0.08,0.08)); omphalos(cr,W/2,1650,110,t,wet=0)
        cr.restore(); text_center(cr,"DELPHI",420,180,fill=(1,1,1),sw=14,a=ease(lt/0.2)); return
    l2=t-tc; cam(cr,t,tc,TOTAL,1.0,1.2,cy=1250)
    cr.set_source_rgb(0.15,0.09,0.07); cr.rectangle(0,1450,W,600); cr.fill()
    for i in range(4): cr.set_source_rgb(0.2,0.13,0.1); cr.rectangle(60+i*280,200,120,1250); cr.fill()
    omphalos(cr,W/2,1400,300,t,wet=ease((l2-0.6)/0.6) if l2>0.6 else 0)
    if l2>0.3:
        jx,jy=W/2+260,700; cr.set_source_rgb(0.35,0.18,0.08)
        cr.save(); cr.translate(jx,jy); cr.rotate(-0.7); cr.scale(1,1.3); cr.arc(0,0,70,0,6.3); cr.restore(); cr.fill()
        cr.set_source_rgba(0.95,0.78,0.3,0.85); cr.set_line_width(10); cr.move_to(jx-70,jy+20); cr.curve_to(jx-110,jy+120,W/2+60,950,W/2+30,1060); cr.stroke()
    cr.restore()
    te=wtime(11,"Every")
    if t>te:
        for i,wd in enumerate(["EVERY.","SINGLE.","DAY."]):
            tw=WORDS[[w[2] for w in WORDS].index("Every.")+i][0] if "Every." in [w[2] for w in WORDS] else te+i*0.35
            if t>tw: text_center(cr,wd,380+i*150,130,fill=GOLD if i==2 else (1,1,1),sw=12,a=ease((t-tw)/0.1))

# shot table built from line timings (auto re-times for any voice/speed)
S_KING=img_shot("king","KRONOS",GOLD,z0=1.1,z1=1.0,py0=0.35,py1=0.45,cb=0.06)
S_PLAN=img_shot("vase_rhea","RHEA",(1,0.85,0.6),z0=1.0,z1=1.25,px0=0.5,px1=0.55,py0=0.2,py1=0.15)
S_CRETE=img_shot("crete","CRETE",(0.8,0.95,1),z0=1.0,z1=1.15,px0=0.6,px1=0.7,py0=0.7,py1=0.8)
def S_TRICK(cr,t,a,b):
    m=(a+b)/2
    if t<m: draw_img(cr,"vase_rhea",t,a,m,1.15,1.25,0.6,0.7,0.35,0.35)
    else: draw_img(cr,"vase_kronos",t,m,b,1.25,1.1,0.3,0.4,0.2,0.25)
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgba(0,0,0,0,0.5); g.add_color_stop_rgba(0.35,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.6); cr.set_source(g); cr.paint()
    al=ease((t-a)/0.3)
    text_center(cr,"A REAL GREEK VASE",330,64,fill=GOLD,sw=8,a=al); text_center(cr,"~460 BC",420,80,fill=(1,1,1),sw=10,a=al)
S_ZEUS_IMG=img_shot("zeus","ZEUS",(0.8,0.9,1),z0=1.0,z1=1.2,py0=0.35,py1=0.3)
S_WAR=img_shot("war",None,z0=1.25,z1=1.4,px0=0.5,px1=0.6,py0=0.85,py1=0.95)
S_DELPHI=img_shot("delphi","DELPHI",(1,1,1),z0=1.0,z1=1.15,px0=0.45,px1=0.5,py0=0.6,py1=0.7)
S_SWALLOW=img_shot("hook",None,z0=1.25,z1=1.5,px0=0.85,px1=0.9,py0=0.8,py1=0.85,cb=0.07)
def S_GULP(cr,t,a,b):
    draw_img(cr,"king",t,a,b,1.6,2.3,0.5,0.5,0.28,0.33,cb=0.06)
    cr.set_source_rgba(0.5,0,0,0.25+0.15*math.sin(t*10)); cr.paint()
def build():
    return [(0,LS(1),s_hook),(LS(1),LS(1,0.30),S_KING),(LS(1,0.30),LS(1,0.72),s_prophecy),(LS(1,0.72),LS(2),s_father),
     (LS(2),LS(3),S_SWALLOW),(LS(3),LS(4),s_names),(LS(4),LS(5),S_PLAN),(LS(5),LS(5,0.52),S_CRETE),(LS(5,0.52),LS(6),S_TRICK),
     (LS(6),LS(7),S_GULP),(LS(7),LS(8,0.45),S_ZEUS_IMG),(LS(8,0.45),LS(9),s_vomit),(LS(9),LS(10),S_WAR),(LS(10),LS(11),s_crazy),(LS(11),wtime(11,'centuries'),S_DELPHI),(wtime(11,'centuries'),99,s_delphi)]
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
    if L[0]["end"]<=t<TOTAL-3.0 and not (SHOTS[-1][0]<=t and t>=wtime(11,"Every")): caption(cr,t)
    outro(cr,t); return s

def cuts():
    h=[[a,"whoosh"] for a,b,f in SHOTS[1:]]
    h+= [[0.02,"big"],[LS(7),"big"],[LS(9),"boom"],[LS(10),"riser"],[LS(11),"big"],[LS(6,0.45),"boom"]]
    for i in range(3): h.append([wtime(11,"Every")+i*0.35,"boom"])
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
