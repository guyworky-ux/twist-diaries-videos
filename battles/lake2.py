# ESCAPE05 v2: WHO ESCAPES THE FROZEN LAKE?  SIMULTANEOUS RACE  (1080x1920, 130 BPM grid for Murder In My Mind - Kordhell)
# User 2026-12-30: "boring, I want a simultaneous competition, look at the videos I sent" (Hard Work Beats Money 2 lanes,
# Motivation vs Discipline vs Obsession 4 lanes, Varkyn rockfall 4 stacked lanes + 1ST/2ND placements).
# 4 stacked lanes, ALL run at the same time; the ice breaks behind them (same edge in every lane); hole A and gap B hit every lane at the same x.
# Money: gold sack -> slides back into hole A. Confidence: flips over A, flips over B onto thin ice -> through. Hard Work: plank twice, floes, 2ND by a step.
# Madness: runs straight into hole A ("OUT?")... bursts out far ahead and RUNS ON THE WATER -> 1ST.
import v; from v import *
v.COL.update(confidence=(.22,.45,1)); v.NAME.update(confidence='CONFIDENCE'); v.B=B=60/130; END=60
_fig=v.fig
def fig(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='confidence' and ex not in('dead','shock','hurt'):
        c.save(); c.translate(hx+8*s*d,hy-4*s); c.scale(s*d,s); rgb(c,INK)
        for e in(-1,1): rr(c,e*19-15,-11,30,20,7); c.fill()
        c.rectangle(-6,-6,12,5); c.fill(); c.restore()
    return hx,hy
ORD=['money','confidence','work','madness']; LY,LH,GAP=350,330,8; IY=245; S=.74; SHORE=965
HA,HB=(360,50),(610,75)          # hole A (x, half width), gap B
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
def edge(b): return -60+17.4*b   # the breaking ice front, same in every lane
X=dict(money=[(0,90),(8,322),(8.7,345)],
       confidence=[(0,90),(6.5,300),(8.3,425),(19.5,555),(21.8,668)],
       work=[(0,90),(10,300),(12,300),(14,420),(23.5,555),(25.5,555),(28,680),(38,790),(46,880),(52,975)],
       madness=[(0,90),(7.6,330),(8.2,360),(30,360),(30.6,640),(48,975)])
OUT=dict(money=9.6,confidence=22.4)
PLACE=dict(madness=(48,'1ST',(1,.85,.2)),work=(52,'2ND',(.85,.87,.95)))
def xof(n,b): return I(b,X[n])
def prog(n,b):
    if n in OUT and b>=OUT[n]: return 0
    if n=='madness' and 8.6<b<30: return 0
    return cl((xof(n,b)-90)/(SHORE-90))*100
DEF=[]
def lane_bg(c,i,t,b):
    g=C.LinearGradient(0,0,0,LH); g.add_color_stop_rgb(0,.03,.04,.13); g.add_color_stop_rgb(.68,.10,.16,.32); c.set_source(g); c.paint()
    for k in range(3):   # aurora ribbons
        c.move_to(0,40+k*18)
        for x in range(0,W+40,40): c.line_to(x,40+k*18+14*sin(x*.01+t*.7+k+i))
        rgb(c,(.3,1,.6) if k!=1 else (.5,.6,1),.12); c.set_line_width(14); c.stroke()
    r=np.random.default_rng(i)
    for k in range(18): c.arc(r.uniform(0,W),r.uniform(5,110),r.uniform(1,2.5),0,2*pi); rgb(c,(1,1,1),.6); c.fill()
    g=C.LinearGradient(0,IY,0,LH); g.add_color_stop_rgb(0,.05,.18,.26); g.add_color_stop_rgb(1,.01,.05,.09); c.set_source(g); c.rectangle(0,IY,W,LH-IY); c.fill()
    # shore with pines
    c.move_to(SHORE-20,IY+4); c.curve_to(SHORE+20,IY-40,SHORE+60,IY-50,W+10,IY-55); c.line_to(W+10,LH); c.line_to(SHORE-20,LH); c.close_path(); rgb(c,(.9,.94,1)); c.fill()
    for k,x in enumerate((1010,1055)): c.move_to(x,IY-170+k*20); c.line_to(x-34,IY-50); c.line_to(x+34,IY-50); c.close_path(); rgb(c,(.08,.3,.2)); c.fill()
def ice(c,i,t,b,n):
    e=edge(b); holes=[HA,HB]; segs=[]
    x0=max(0,e)
    cuts=sorted([(hx-hw,hx+hw) for hx,hw in holes])
    xs=x0
    for a,z in cuts+[(SHORE-20,SHORE-20)]:
        if z<=xs: continue
        if a>xs: segs.append((xs,a))
        xs=max(xs,z)
    for a,z in segs:
        thin=(n=='confidence' and a<=668<=z and 655<a+60)
        rr(c,a,IY-4,z-a,22,4); rgb(c,(.82,.92,1)); c.fill(); c.rectangle(a,IY-4,z-a,5); rgb(c,(1,1,1)); c.fill()
    # broken floes behind the front, bobbing
    r=np.random.default_rng(i*7)
    for k in range(int(max(0,e)//70)+1):
        fx=k*70+r.uniform(-10,10)
        if fx>e-20: break
        dy=6*sin(t*2+k)+8; c.save(); c.translate(fx+30,IY+dy); c.rotate(.12*sin(t+k)); rr(c,-28,-6,56,16,4); rgb(c,(.7,.82,.95),.85); c.fill(); c.restore()
    # crack zig-zag at the front
    if 0<e<SHORE:
        c.move_to(e,IY-6)
        for k in range(6): c.line_to(e+(18 if k%2 else -6),IY+4+k*4)
        rgb(c,INK); c.set_line_width(4); c.stroke()
def splash(c,x,y,u,n=14,s=1):
    if not 0<=u<.8: return
    r=np.random.default_rng(int(x))
    for k in range(n): a=r.uniform(-pi,0); v_=r.uniform(150,380)*s; c.arc(x+cos(a)*v_*u,y+sin(a)*v_*u+700*u*u,r.uniform(3,8)*s*(1-u/.8)+.5,0,2*pi); rgb(c,(.8,.95,1)); c.fill()
def plank(c,x,y,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); rr(c,-80,-9,160,18,4); fs(c,(.65,.42,.22),4); c.restore()
def sack(c,x,y): c.arc(x,y,30,0,2*pi); fs(c,(1,.8,.2),4); txt(c,'$',x,y+12,34,INK)
def jumpy(b,b0,b1,h): u=(b-b0)/(b1-b0); return -h*4*u*(1-u) if 0<=u<=1 else 0
def lane_char(c,n,t,b):
    x=xof(n,b); y=IY; p=run(t,3.2); ex='angry'; rot=0; d=1
    if n=='money':
        p=run(t,2.0); ex='angry' if b<6 else 'tired'
        if 8<=b<8.7: y+=jumpy(b,8,8.7,70); p=FLY
        elif b>=8.7:
            u=(b-8.7)*B; x=lp(345,HA[0],cl(u/.4)); y=IY+lp(0,1,cl(u/.4))*30+max(0,u-.4)*260; p=UP; ex='shock'
        fig(c,n,x,y,p,1,S,ex); sack(c,x-34,y-150 if b<8.7 else y-200)
        splash(c,HA[0],IY,(b-9.6)*B)
    elif n=='confidence':
        ex='happy'
        if 6.5<=b<8.3: u=(b-6.5)/1.8; y+=-170*sin(pi*u); p=FLY if .1<u<.9 else CROUCH; rot=-2*pi*sm(cl((u-.1)/.8))
        elif 19.5<=b<21.8: u=(b-19.5)/2.3; y+=-190*sin(pi*u); p=FLY if .1<u<.9 else CROUCH; rot=-2*pi*sm(cl((u-.1)/.8))
        elif b>=21.8: u=(b-21.8)*B; x=668; y=IY+max(0,u-.15)*300; p=UP; ex='shock'
        fig(c,n,x,y,p,1,S,ex,rot=rot)
        splash(c,668,IY,(b-22)*B)
    elif n=='work':
        lay=(10<=b<12) or (23.5<=b<25.5)
        if lay: p=CROUCH
        elif 46<=b<46.8: p=keys([(0,REC),(.3,G)],(b-46)*B); ex='shock'      # slips at 95%... keeps going
        elif b>=52: p=bob(UP,t,8); ex='happy'
        else: p=run(t,2.4 if b<38 else 3.0)
        if 38<=b<46: y+=-abs(sin(pi*(b-38)/2))*40                      # hops floes
        fig(c,n,x,y,p,1,S,ex,thick=1.1)
        if b<10: plank(c,x+20,IY-130,-.2)
        elif b<12: u=(b-10)/2; plank(c,lp(x+20,HA[0],sm(u)),lp(IY-130,IY-4,sm(u)),lp(-.2,0,sm(u)))
        elif b<23.5: plank(c,x+20,IY-130,-.2) if b>=14 else None
        elif b<25.5: u=(b-23.5)/2; plank(c,lp(x+20,HB[0],sm(u)),lp(IY-130,IY-4,sm(u)),lp(-.2,0,sm(u)))
        if 12<=b: plank(c,HA[0],IY-4) if edge(b)<HA[0]+80 else None
        if 25.5<=b: plank(c,HB[0],IY-4) if edge(b)<HB[0]+80 else None
    else:   # madness
        if b<7.6: y+=-abs(sin(pi*b*1.5))*60; p=FLY if (b*1.5)%1<.5 else CROUCH; ex='happy'
        elif b<8.6: u=(b-7.6)*B; p=UP; ex='happy'; y=IY+max(0,u-.15)*300; x=lp(330,HA[0],cl(u/.2))
        elif b<30:
            if b<9.4: splash(c,HA[0],IY,(b-8.6)*B)
            bub=(t*3)%1; c.arc(lp(HA[0],640,cl((b-9)/21)),IY+80-bub*60,5,0,2*pi); rgb(c,(.8,.95,1),.6*(1-bub)); c.fill()
            return
        elif b<30.6: u=(b-30)/.6; x=640; y=IY+lp(120,-90,u); p=UP; ex='happy'; splash(c,640,IY,(b-30)*B,18,1.2)
        elif b<48: p=run(t,6); y=IY+10; ex='angry'
            # step splashes
        else: p=bob(UP,t,8); ex='happy'
        fig(c,n,x,y,p,1,S*1.05,ex)
        if 30.6<=b<48:
            for k in range(10):
                bb=b-k*.3
                if bb>30.6: splash(c,xof('madness',bb),IY+12,(b-bb)*B,6,.5)
            rgb(c,(1,1,1),.45); c.set_line_width(4)
            for k in range(4): yy=IY-50-k*30; c.move_to(x-60,yy); c.line_to(x-170-30*k,yy); c.stroke()
def head(c,i,n,b):
    col=COL[n]; s=prog(n,b); out=(n in OUT and b>=OUT[n])
    c.arc(42,40,26,0,2*pi); rgb(c,col); c.fill_preserve(); rgb(c,INK); c.set_line_width(4); c.stroke(); txt(c,str(i+1),42,54,38,INK)
    txt(c,NAME[n],80,54,40,col,1,8,0)
    if not out: rr(c,80,66,220,16,8); rgb(c,INK,.8); c.fill(); rr(c,82,68,216*s/100,12,6); rgb(c,col); c.fill(); txt(c,f'{round(s)}%',312,84,34,(1,1,1),1,6,0)
def stamp(c,s,x,y,u,col):
    if u<0: return
    k=lp(2.2,1,out(u/.16)); c.save(); c.translate(x,y); c.rotate(-.15); c.scale(k,k)
    c.select_font_face(FONT); c.set_font_size(80); e=c.text_extents(s); rr(c,-e[2]/2-22,-72,e[2]+44,94,10); rgb(c,INK,.55*cl(u/.1)); c.fill_preserve(); rgb(c,col,cl(u/.1)); c.set_line_width(9); c.stroke()
    txt(c,s,0,0,80,col,cl(u/.1)); c.restore()
HITS=[(0,8),(8.6,14),(9.6,16),(22.4,18),(30,24),(46,8),(48,20),(52,16)]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    rgb(c,(.02,.02,.06)); c.paint()
    a=sum(k*math.exp(-(b-h)*B*12) for h,k in HITS if b>=h)
    c.save(); c.translate(a*sin(t*97)*.6,a*cos(t*83)*.6)
    for i,n in enumerate(ORD):
        c.save(); c.translate(0,LY+i*(LH+GAP)); c.rectangle(0,0,W,LH); c.clip()
        lane_bg(c,i,t,b); ice(c,i,t,b,n); lane_char(c,n,t,b); head(c,i,n,b)
        if n in OUT and b>=OUT[n]: rgb(c,INK,.45*sm((b-OUT[n]-1.2)/1.2)); c.paint(); stamp(c,'OUT',560,150,(b-OUT[n])*B,(1,.25,.25))
        if n=='madness' and 8.8<=b<30: stamp(c,'OUT?',560,150,(b-8.8)*B,(1,.25,.25))
        if n in PLACE and b>=PLACE[n][0]: stamp(c,PLACE[n][1],760,130,(b-PLACE[n][0])*B,PLACE[n][2])
        c.restore()
        c.rectangle(0,LY+i*(LH+GAP),W,LH); rgb(c,(1,1,1) if not (n in OUT and b>=OUT[n]) else (.8,.2,.2)); c.set_line_width(5); c.stroke()
    c.restore()
    if b<3.4:
        k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,170); c.scale(k,k); txt(c,'WHO DO YOU PICK?',0,0,116,(1,1,1),1,18); c.restore(); txt(c,'COMMENT 1, 2, 3 OR 4',540,285,66,(1,.85,.3),1,12)
    elif b<30: txt(c,'WHO ESCAPES',540,170,110,ol=18); txt(c,'THE FROZEN LAKE?',540,300,118,(.5,.9,1),1,20)
    elif b<48: pop(c,'MADNESS',540,170,120,(b-30)*B,COL['madness']); pop(c,'NEVER STOPPED SWIMMING',540,300,84,(b-30.6)*B)
    elif b<54: pop(c,'THE RUSH WON.',540,170,120,(b-48)*B,COL['madness']); pop(c,'HARD WORK: 2ND BY ONE STEP',540,300,74,(b-52)*B,COL['work'])
    else: pop(c,'DID YOUR PICK',540,170,116,(b-54)*B); pop(c,'MAKE IT?',540,300,130,(b-54.5)*B,(1,.85,.3))
    if b>=56.5: pop(c,'FOLLOW FOR ROUND 2',540,1790,64,(b-56.5)*B,(1,1,1),12)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.35))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ims=[cv2.resize(draw(float(x)*B),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=6
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
