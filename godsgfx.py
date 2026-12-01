# Free procedural gfx helpers for "Twist Diaries - Gods" (pycairo)
import cairo, math, random
W,H = 1080,1920
def lerp(a,b,t): return a+(b-a)*t
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(t): t=clamp(t); return t*t*(3-2*t)

def vgrad(cr, stops, y0=0, y1=H):
    g=cairo.LinearGradient(0,y0,0,y1)
    for o,c in stops: g.add_color_stop_rgb(o,*c)
    cr.set_source(g); cr.paint()

def radial(cr,x,y,r,col,a=1.0):
    g=cairo.RadialGradient(x,y,0,x,y,r)
    g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(1,*col,0)
    cr.set_source(g); cr.arc(x,y,r,0,2*math.pi); cr.fill()

def stars(cr,t,n=220,seed=3,yl=H*0.7):
    R=random.Random(seed)
    for i in range(n):
        x=R.random()*W; y=R.random()*yl; s=R.random()*2.2+0.4
        tw=0.5+0.5*math.sin(t*2+R.random()*6)
        cr.set_source_rgba(1,1,0.95,0.3+0.6*tw); cr.arc(x,y,s,0,6.3); cr.fill()

def clouds(cr,t,y,col,a=0.5,seed=1,n=14,speed=20,scale=1.0):
    R=random.Random(seed)
    for i in range(n):
        x=(R.random()*W*1.6 + t*speed*(0.5+R.random()))%(W*1.6)-W*0.3
        yy=y+R.uniform(-120,120)*scale; r=R.uniform(120,300)*scale
        radial(cr,x,yy,r,col,a*R.uniform(0.5,1))

def bolt(cr,x0,y0,x1,y1,seed,width=6,col=(0.75,0.85,1),a=1.0,branches=3):
    R=random.Random(seed)
    def path(xa,ya,xb,yb,depth):
        pts=[(xa,ya)]; n=12
        for i in range(1,n):
            f=i/n; pts.append((lerp(xa,xb,f)+R.uniform(-40,40)*(1+depth*0), lerp(ya,yb,f)+R.uniform(-15,15)))
        pts.append((xb,yb)); return pts
    main=path(x0,y0,x1,y1,0)
    def stroke(pts,w):
        for k,(ww,aa) in enumerate([(w*7,0.08),(w*3.5,0.18),(w*1.6,0.5),(w,1.0)]):
            cr.set_source_rgba(*(col if k<3 else (1,1,1)),aa*a); cr.set_line_width(ww)
            cr.set_line_cap(1); cr.set_line_join(1)
            cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.stroke()
    stroke(main,width)
    for b in range(branches):
        i=R.randint(3,9); x,y=main[i]
        stroke(path(x,y,x+R.uniform(-260,260),y+R.uniform(150,380),1),width*0.5)

def mountains(cr,base,amp,seed,col,peaks=7,sharp=False):
    R=random.Random(seed); cr.set_source_rgb(*col)
    cr.move_to(-50,H+10); x=-50
    while x<W+100:
        cr.line_to(x, base-R.uniform(0.2,1)*amp); x+=W/peaks*R.uniform(0.5,1.2)
        cr.line_to(x, base-R.uniform(0,0.3)*amp); x+=W/peaks*R.uniform(0.2,0.6)
    cr.line_to(W+100,H+10); cr.close_path(); cr.fill()

def volcano(cr,cx,base,w,h,col):
    cr.set_source_rgb(*col); cr.move_to(cx-w,base); cr.line_to(cx-w*0.12,base-h)
    cr.line_to(cx+w*0.12,base-h); cr.line_to(cx+w,base); cr.line_to(cx+w,H+10); cr.line_to(cx-w,H+10); cr.close_path(); cr.fill()

def embers(cr,t,seed=7,n=70,col=(1,0.55,0.15),rise=120,area=(0,H*0.4,W,H)):
    R=random.Random(seed)
    for i in range(n):
        x=area[0]+R.random()*(area[2]-area[0]); sp=R.uniform(0.5,1.5)
        y=area[3]-((R.random()*(area[3]-area[1]) + t*rise*sp)%(area[3]-area[1]))
        x+=math.sin(t*2+i)*15; s=R.uniform(2,5)
        cr.set_source_rgba(*col,0.8); cr.arc(x,y,s,0,6.3); cr.fill()

def temple(cr,cx,base,w,h,col,broken=0.0):
    cr.set_source_rgb(*col); cols=6; cw=w/cols
    cr.rectangle(cx-w/2-20,base-25,w+40,25); cr.fill()
    cr.rectangle(cx-w/2-30,base-12,w+60,30); cr.fill()
    for i in range(cols):
        x=cx-w/2+i*cw+cw*0.2; hh=h if (i%3!=1 or broken==0) else h*(1-broken)
        cr.rectangle(x,base-25-hh,cw*0.6,hh); cr.fill()
    if broken<0.5:
        cr.rectangle(cx-w/2-25,base-25-h-40,w+50,40); cr.fill()
        cr.move_to(cx-w/2-30,base-25-h-40); cr.line_to(cx,base-25-h-170); cr.line_to(cx+w/2+30,base-25-h-40); cr.close_path(); cr.fill()

def human(cr,x,y,s,col,pose="stand",t=0,beard=False,hat=False,goat=False,a=1.0):
    """Silhouette figure; (x,y)=feet center, s=height px."""
    cr.save(); cr.translate(x,y); cr.scale(s/600,s/600); cr.set_source_rgba(*col,a)
    # legs
    if goat:
        for d in (-1,1):
            cr.move_to(d*30,-300); cr.curve_to(d*70,-200,d*10,-140,d*50,-60); cr.line_to(d*40,0); cr.line_to(d*20,0); cr.line_to(d*30,-60); cr.curve_to(d*-10,-150,d*20,-210,d*0,-300); cr.fill()
        for d in (-1,1):
            cr.move_to(d*20,-560); cr.curve_to(d*60,-620,d*90,-600,d*80,-650); cr.curve_to(d*60,-590,d*35,-600,d*25,-570); cr.fill()
    else:
        cr.move_to(-70,-310); cr.line_to(-90,0); cr.line_to(-40,0); cr.line_to(-5,-250); cr.line_to(35,0); cr.line_to(90,0); cr.line_to(70,-310); cr.close_path(); cr.fill()
    # torso (broad)
    cr.move_to(-120,-470); cr.curve_to(-140,-400,-90,-330,-75,-300); cr.line_to(75,-300); cr.curve_to(90,-330,140,-400,120,-470); cr.close_path(); cr.fill()
    # robe for non-goat
    if not goat:
        cr.move_to(-80,-320); cr.line_to(-120,-120); cr.line_to(110,-160); cr.line_to(80,-320); cr.close_path(); cr.fill()
    # head
    cr.arc(0,-525,52,0,6.3); cr.fill()
    if beard:
        cr.move_to(-45,-520); cr.curve_to(-50,-440,-10,-420,0,-410); cr.curve_to(10,-420,50,-440,45,-520); cr.fill()
        cr.arc(0,-545,58,math.pi,2*math.pi); cr.fill()
    if hat:
        cr.save(); cr.scale(1,0.35); cr.arc(0,-575/0.35,95,0,6.3); cr.restore(); cr.fill()
        for d in (-1,1):
            cr.move_to(d*50,-570); cr.curve_to(d*110,-640,d*150,-620,d*170,-650); cr.curve_to(d*130,-580,d*100,-575,d*60,-560); cr.fill()
    # arms
    cr.set_line_width(48); cr.set_line_cap(1)
    if pose=="raise":   # right arm up holding bolt
        cr.move_to(100,-450); cr.line_to(170,-560); cr.line_to(190,-720); cr.stroke()
        cr.move_to(-100,-450); cr.line_to(-170,-360); cr.line_to(-160,-260); cr.stroke()
    elif pose=="reach":
        cr.move_to(100,-450); cr.line_to(220,-430); cr.line_to(330,-450+20*math.sin(t*3)); cr.stroke()
        cr.move_to(-100,-450); cr.line_to(-170,-360); cr.line_to(-150,-260); cr.stroke()
    else:
        cr.move_to(100,-450); cr.line_to(150,-350); cr.line_to(150,-250); cr.stroke()
        cr.move_to(-100,-450); cr.line_to(-150,-350); cr.line_to(-150,-250); cr.stroke()
    cr.restore()

def serpent(cr,x0,y0,ang,length,width,t,phase,col,eye=(1,0.35,0.05),a=1.0):
    """Writhing dragon neck from (x0,y0) toward angle ang."""
    n=24; pts=[]
    for i in range(n+1):
        f=i/n; d=f*length
        off=math.sin(t*2.2+phase+f*5)*60*f
        x=x0+math.cos(ang)*d - math.sin(ang)*off; y=y0+math.sin(ang)*d + math.cos(ang)*off
        pts.append((x,y))
    cr.set_line_cap(1); cr.set_line_join(1)
    for i in range(n):
        w=lerp(width,width*0.55,i/n)
        cr.set_source_rgba(*col,a); cr.set_line_width(w); cr.move_to(*pts[i]); cr.line_to(*pts[i+1]); cr.stroke()
    hx,hy=pts[-1]; px,py=pts[-3]; ha=math.atan2(hy-py,hx-px)
    cr.save(); cr.translate(hx,hy); cr.rotate(ha); cr.set_source_rgba(*col,a)
    hw=width*0.75
    cr.move_to(-hw*0.5,-hw*0.8); cr.line_to(hw*1.6,-hw*0.45); cr.line_to(hw*2.1,0); cr.line_to(hw*1.6,hw*0.35)
    cr.line_to(hw*0.6,hw*0.2); cr.line_to(hw*1.5,hw*0.8); cr.line_to(-hw*0.5,hw*0.8); cr.close_path(); cr.fill()
    radial(cr,hw*0.9,-hw*0.35,hw*0.7,eye,0.9)
    cr.set_source_rgba(1,0.9,0.5,1); cr.arc(hw*0.9,-hw*0.35,hw*0.12,0,6.3); cr.fill()
    cr.restore()

def typhon(cr,cx,cy,s,t,col=(0.03,0.02,0.03),eyes=True,heads=12,a=1.0):
    """Colossal Typhon: torso + many dragon necks; (cx,cy)=chest center, s=scale."""
    cr.save(); cr.translate(cx,cy); cr.scale(s,s)
    for i in range(heads):
        ang=-math.pi/2+ (i-(heads-1)/2)*0.22
        serpent(cr,(i-(heads-1)/2)*25,-160,ang,lerp(330,480,((i*37)%11)/10),46,t,i*1.3,col,a=a)
    cr.set_source_rgba(*col,a)
    cr.move_to(-330,-180); cr.curve_to(-380,0,-240,250,-180,700); cr.line_to(180,700); cr.curve_to(240,250,380,0,330,-180)
    cr.curve_to(200,-260,-200,-260,-330,-180); cr.fill()
    # arms
    cr.set_line_width(110); cr.set_line_cap(1)
    cr.move_to(-300,-120); cr.curve_to(-520,0,-560,200,-640,320); cr.stroke()
    cr.move_to(300,-120); cr.curve_to(520,0,560,200,640,320); cr.stroke()
    # main head + eyes
    cr.arc(0,-250,110,0,6.3); cr.fill()
    if eyes:
        for d in (-1,1):
            radial(cr,d*42,-260,60,(1,0.3,0.03),0.9)
            cr.set_source_rgb(1,0.85,0.4); cr.arc(d*42,-260,12,0,6.3); cr.fill()
    cr.restore()

def coil(cr,cx,cy,r,t,col,width=90,turns=3):
    cr.set_line_cap(1); cr.set_source_rgb(*col); cr.set_line_width(width)
    for k in range(turns):
        yy=cy+(k-(turns-1)/2)*width*1.05
        cr.save(); cr.translate(cx,yy); cr.scale(1,0.35); cr.arc(0,0,r+math.sin(t*3+k)*8,0,6.3); cr.restore(); cr.stroke()
    # scale highlights
    cr.set_source_rgba(0.5,0.15,0.1,0.5); cr.set_line_width(6)
    for k in range(turns):
        yy=cy+(k-(turns-1)/2)*width*1.05
        cr.save(); cr.translate(cx,yy+ -width*0.3); cr.scale(1,0.35); cr.arc(0,0,r,0.2,math.pi-0.2); cr.restore(); cr.stroke()

def sickle(cr,x,y,s,rot,a=1.0):
    cr.save(); cr.translate(x,y); cr.rotate(rot); cr.scale(s,s)
    cr.set_source_rgba(0.85,0.88,0.95,a)
    cr.arc(0,0,100,math.pi*1.05,math.pi*1.95); cr.arc_negative(10,-10,80,math.pi*1.9,math.pi*1.1); cr.close_path(); cr.fill()
    cr.set_source_rgba(0.35,0.2,0.1,a); cr.rectangle(-104,-5,22,120); cr.fill()
    cr.restore()

def bird(cr,x,y,s,t,col,a=1):
    f=math.sin(t*10)*0.6
    cr.set_source_rgba(*col,a); cr.set_line_width(5*s); cr.set_line_cap(1)
    cr.move_to(x-40*s,y-30*s*f); cr.curve_to(x-20*s,y-10*s,x-5*s,y,x,y); cr.curve_to(x+5*s,y,x+20*s,y-10*s,x+40*s,y-30*s*f); cr.stroke()

def quad(cr,x,y,s,t,col,horns=False,a=1):
    """running four-legged animal silhouette (ram/cat/goat)."""
    cr.save(); cr.translate(x,y); cr.scale(s,s); cr.set_source_rgba(*col,a)
    cr.save(); cr.scale(1,0.5); cr.arc(0,-120*2,70,0,6.3); cr.restore(); cr.fill()
    cr.arc(75,-150,28,0,6.3); cr.fill()
    cr.set_line_width(14); cr.set_line_cap(1)
    for i,(lx,ph) in enumerate([(-45,0),(-30,3),(40,1.5),(55,4.5)]):
        sw=math.sin(t*14+ph)*25
        cr.move_to(lx,-110); cr.line_to(lx+sw,-40); cr.stroke()
    if horns:
        cr.set_line_width(9); cr.arc(70,-165,22,math.pi,math.pi*2.3); cr.stroke()
    cr.restore()

def text_center(cr,txt,y,size,fill=(1,1,1),stroke=(0,0,0),sw=10,font="DejaVu Serif",bold=True,a=1.0,maxw=W-120,track=0):
    cr.select_font_face(font,0,1 if bold else 0); cr.set_font_size(size)
    e=cr.text_extents(txt)
    if e.x_advance>maxw:
        size*=maxw/e.x_advance; cr.set_font_size(size); e=cr.text_extents(txt)
    x=W/2-e.x_advance/2
    cr.move_to(x,y); cr.text_path(txt)
    cr.set_source_rgba(*stroke,a); cr.set_line_width(sw); cr.set_line_join(1); cr.stroke_preserve()
    cr.set_source_rgba(*fill,a); cr.fill()
    return size

def vignette(cr,strength=0.75):
    g=cairo.RadialGradient(W/2,H/2,H*0.25,W/2,H/2,H*0.75)
    g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,strength)
    cr.set_source(g); cr.paint()

def grain(cr,t,amount=0.05):
    R=random.Random(int(t*30))
    for i in range(250):
        cr.set_source_rgba(1,1,1,amount*R.random()); cr.rectangle(R.random()*W,R.random()*H,2,2); cr.fill()

# ---------- added for Gods02 (Prometheus) ----------
def eagle(cr,x,y,s,t,col=(0.02,0.02,0.02),flap=True,rot=0.0,a=1.0):
    """Big spread-wing eagle silhouette centered at (x,y)."""
    f=math.sin(t*7)*0.35 if flap else 0.0
    cr.save(); cr.translate(x,y); cr.rotate(rot); cr.scale(s,s); cr.set_source_rgba(*col,a)
    for d in (-1,1):
        cr.move_to(d*30,-10)
        cr.curve_to(d*150,-120-f*200,d*300,-150-f*260,d*430,-60-f*300)
        for k in range(5):  # feather tips
            cr.line_to(d*(430-k*35),-60-f*300+40+k*8); cr.line_to(d*(410-k*35),-60-f*300+20+k*8)
        cr.curve_to(d*250,20-f*80,d*120,40,d*30,30); cr.close_path(); cr.fill()
    cr.save(); cr.scale(1,1.6); cr.arc(0,10,45,0,6.3); cr.restore(); cr.fill()      # body
    cr.move_to(-40,60); cr.line_to(0,160); cr.line_to(40,60); cr.fill()              # tail
    cr.arc(0,-55,32,0,6.3); cr.fill()                                                 # head
    cr.move_to(-12,-40); cr.curve_to(-5,-5,20,-15,10,-20); cr.fill()                  # beak
    cr.move_to(-30,40); cr.line_to(-50,100); cr.move_to(30,40); cr.line_to(50,100)   # talons
    cr.set_line_width(10); cr.stroke()
    radial(cr,8,-62,14,(1,0.75,0.2),0.9*a)
    cr.restore()

def chained(cr,x,y,s,t,col=(0,0,0),chain=(0.45,0.45,0.5),a=1.0,strain=0.0):
    """Titan bound to a rock, arms spread up; (x,y)=feet."""
    cr.save(); cr.translate(x,y); cr.scale(s/600,s/600)
    cr.set_source_rgba(*col,a)
    cr.move_to(-60,-310); cr.line_to(-80,0); cr.line_to(-30,0); cr.line_to(-5,-250); cr.line_to(30,0); cr.line_to(80,0); cr.line_to(60,-310); cr.close_path(); cr.fill()
    cr.move_to(-120,-470); cr.curve_to(-140,-400,-90,-330,-75,-300); cr.line_to(75,-300); cr.curve_to(90,-330,140,-400,120,-470); cr.close_path(); cr.fill()
    cr.arc(math.sin(t*1.5)*6*strain,-530,52,0,6.3); cr.fill()
    cr.set_line_width(44); cr.set_line_cap(1)
    for d in (-1,1):
        cr.move_to(d*100,-450); cr.line_to(d*220,-600); cr.line_to(d*300,-740); cr.stroke()
    # chains
    cr.set_source_rgba(*chain,a); cr.set_line_width(9)
    for d in (-1,1):
        for k in range(7):
            cx=d*(300+k*34); cy=-740-k*28
            cr.save(); cr.translate(cx,cy); cr.rotate(0.6*d+(k%2)*1.57); cr.scale(1,0.55); cr.arc(0,0,20,0,6.3); cr.restore(); cr.stroke()
    for k in range(5):
        cr.save(); cr.translate(-60+k*30,-60); cr.scale(1,0.55); cr.arc(0,0,18,0,6.3); cr.restore(); cr.stroke()
    cr.restore()

def archer(cr,x,y,s,t,col=(0,0,0),draw=1.0,a=1.0):
    """Heracles-like archer facing right, lion-skin hood, bow drawn by `draw` (0..1)."""
    cr.save(); cr.translate(x,y); cr.scale(s/600,s/600); cr.set_source_rgba(*col,a)
    cr.move_to(-70,-310); cr.line_to(-130,0); cr.line_to(-80,0); cr.line_to(-5,-240); cr.line_to(60,0); cr.line_to(110,0); cr.line_to(70,-310); cr.close_path(); cr.fill()
    cr.move_to(-120,-480); cr.curve_to(-150,-400,-90,-330,-75,-300); cr.line_to(75,-300); cr.curve_to(90,-330,150,-400,120,-480); cr.close_path(); cr.fill()
    cr.arc(10,-540,55,0,6.3); cr.fill()
    cr.move_to(-60,-560); cr.curve_to(-40,-640,60,-640,80,-570); cr.line_to(100,-600); cr.line_to(90,-540); cr.fill()  # lion hood
    cr.move_to(-120,-470); cr.curve_to(-200,-380,-170,-250,-140,-180); cr.line_to(-100,-200); cr.close_path(); cr.fill()  # pelt
    cr.set_line_width(42); cr.set_line_cap(1)
    bx=330
    cr.move_to(100,-460); cr.line_to(bx,-560); cr.stroke()            # bow arm
    hx=lerp(bx-60,60,draw)
    cr.move_to(-90,-450); cr.line_to(hx,-560); cr.stroke()            # draw arm
    cr.set_line_width(12); cr.arc(bx-120,-560,170,-1.1,1.1); cr.stroke()   # bow
    cr.set_line_width(3); cr.set_source_rgba(0.8,0.8,0.8,a)
    top=(bx-120+170*math.cos(-1.1),-560+170*math.sin(-1.1)); bot=(bx-120+170*math.cos(1.1),-560+170*math.sin(1.1))
    cr.move_to(*top); cr.line_to(hx,-560); cr.line_to(*bot); cr.stroke()
    cr.restore()

def arrow(cr,x,y,ang,length,col=(0.9,0.85,0.7),a=1.0):
    cr.save(); cr.translate(x,y); cr.rotate(ang); cr.set_source_rgba(*col,a)
    cr.set_line_width(6); cr.move_to(-length,0); cr.line_to(0,0); cr.stroke()
    cr.move_to(0,0); cr.line_to(-28,-12); cr.line_to(-28,12); cr.close_path(); cr.fill()
    for d in (-1,1): cr.move_to(-length,0); cr.line_to(-length-20,d*14); cr.line_to(-length+20,0); cr.fill()
    cr.restore()

def ring(cr,x,y,r,t,a=1.0,glow=1.0):
    """Iron ring set with a rock stone, slowly turning."""
    sq=0.45+0.15*math.sin(t*0.8)
    cr.save(); cr.translate(x,y)
    radial(cr,0,-r*1.05,r*1.2,(1,0.55,0.15),0.35*glow*a)
    cr.save(); cr.scale(1,sq)
    for w,c in [(r*0.32,(0.12,0.12,0.14)),(r*0.22,(0.32,0.32,0.36)),(r*0.06,(0.6,0.6,0.66))]:
        cr.set_source_rgba(*c,a); cr.set_line_width(w); cr.arc(0,0,r,0,6.3); cr.stroke()
    cr.restore()
    # stone
    cr.set_source_rgba(0.28,0.24,0.22,a)
    cr.move_to(-r*0.32,-r*sq-r*0.05); cr.line_to(-r*0.18,-r*sq-r*0.42); cr.line_to(r*0.2,-r*sq-r*0.46); cr.line_to(r*0.34,-r*sq-r*0.08); cr.line_to(r*0.1,-r*sq+r*0.12); cr.close_path(); cr.fill()
    cr.set_source_rgba(0.55,0.5,0.45,a*0.7); cr.move_to(-r*0.18,-r*sq-r*0.42); cr.line_to(r*0.2,-r*sq-r*0.46); cr.line_to(r*0.02,-r*sq-r*0.15); cr.close_path(); cr.fill()
    cr.restore()

def flame(cr,x,y,s,t,a=1.0):
    for k,(c,sc) in enumerate([((1,0.35,0.05),1.0),((1,0.65,0.1),0.7),((1,0.95,0.6),0.4)]):
        h=90*s*sc*(1+0.15*math.sin(t*13+k)); w=34*s*sc
        cr.set_source_rgba(*c,a); cr.move_to(x-w,y); cr.curve_to(x-w,y-h*0.5,x-w*0.2,y-h*0.7,x+math.sin(t*9)*8*s,y-h)
        cr.curve_to(x+w*0.3,y-h*0.6,x+w,y-h*0.5,x+w,y); cr.arc(x,y,w,0,math.pi); cr.fill()
    radial(cr,x,y-40*s,160*s,(1,0.5,0.1),0.4*a)

# ---------- added for Gods03 (Kronos) ----------
def crown(cr,x,y,w,col=(0.85,0.65,0.2),a=1.0):
    cr.set_source_rgba(*col,a); cr.move_to(x-w/2,y)
    for i in range(5):
        cr.line_to(x-w/2+w*(i+0.5)/5,y-w*0.45); cr.line_to(x-w/2+w*(i+1)/5,y-w*0.12)
    cr.line_to(x+w/2,y+w*0.12); cr.line_to(x-w/2,y+w*0.12); cr.close_path(); cr.fill()

def swaddle(cr,x,y,s,col=(0.85,0.8,0.7),head=True,stone=False,a=1.0,rot=0.0):
    """Swaddled baby (or a stone wrapped like one)."""
    cr.save(); cr.translate(x,y); cr.rotate(rot); cr.scale(s,s)
    cr.set_source_rgba(*col,a); cr.save(); cr.scale(1,0.5); cr.arc(0,0,60,0,6.3); cr.restore(); cr.fill()
    cr.set_source_rgba(col[0]*0.7,col[1]*0.7,col[2]*0.7,a); cr.set_line_width(4)
    for k in (-25,0,25): cr.move_to(k-8,-26); cr.line_to(k+8,26); cr.stroke()
    if head:
        if stone: cr.set_source_rgba(0.38,0.36,0.34,a); cr.move_to(52,-22); cr.line_to(88,-14); cr.line_to(92,14); cr.line_to(60,24); cr.close_path(); cr.fill()
        else: cr.set_source_rgba(0.95,0.78,0.62,a); cr.arc(72,0,24,0,6.3); cr.fill()
    cr.restore()

def omphalos(cr,x,y,r,t,wet=1.0,a=1.0):
    """Delphi stone on a plinth, glistening with oil."""
    cr.set_source_rgba(0.1,0.08,0.07,a); cr.rectangle(x-r*1.3,y,r*2.6,r*0.5); cr.fill()
    g=cairo.RadialGradient(x-r*0.35,y-r*0.9,r*0.1,x,y-r*0.5,r*1.2)
    g.add_color_stop_rgba(0,0.75,0.7,0.6,a); g.add_color_stop_rgba(1,0.2,0.17,0.15,a)
    cr.set_source(g); cr.save(); cr.translate(x,y); cr.scale(1,1.15); cr.arc(0,0,r,math.pi,2*math.pi); cr.restore(); cr.fill()
    if wet>0:
        cr.set_source_rgba(1,0.95,0.7,0.6*wet*a); cr.set_line_width(5)
        cr.save(); cr.translate(x,y); cr.scale(1,1.15); cr.arc(0,0,r*0.8,math.pi*1.15,math.pi*1.4); cr.restore(); cr.stroke()
        for k in range(3):
            yy=y-r*0.9+((t*120+k*70)%(r*0.9)); xx=x-r*0.4+k*r*0.4
            cr.set_source_rgba(0.95,0.8,0.35,0.8*wet*a); cr.arc(xx,yy,6,0,6.3); cr.fill()
