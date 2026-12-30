# ESCAPE05: WHO ESCAPES THE FROZEN LAKE?  (stick-figure Short 1080x1920, 130 BPM grid for "Murder In My Mind" - Kordhell (BPM not confirmed online), sfx only)
# Night, aurora, side view of a frozen lake with the dark water visible UNDER the ice. The shore + cabin are on the right.
# Madness jumps on the ice for fun at frame 0 (cracks spread). Money runs with his gold sack -> breaks through, sinks holding the gold.
# Confidence skates to 85%, backflip celebration -> lands through the ice. Hard Work bridges both holes with a plank, 95%... the thin edge breaks.
# The whole lake breaks into floes; Madness (2%) takes a run-up and RUNS ON THE WATER, too fast to sink -> 100%.
# This time the rush worked. Then the camera pulls back: the "shore" is a tiny island in the middle of a huge lake (round 2).
import v; from v import *
v.COL.update(confidence=(.22,.45,1)); v.NAME.update(confidence='CONFIDENCE'); v.B=B=60/130; END=66
IY=1250; SH=800; GOAL=850; S1=S0*.86
_fig=v.fig
def fig2(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='confidence' and ex not in('dead','shock'):
        c.save(); c.translate(hx+8*s*d,hy-4*s); c.scale(s*d,s); rgb(c,INK)
        for e in(-1,1): rr(c,e*19-15,-11,30,20,7); c.fill()
        c.rectangle(-6,-6,12,5); c.fill(); c.restore()
    return hx,hy
v.fig=fig=fig2
HOLES=[(560,95,5.5),(690,90,15.6),(770,55,26.5)]     # (x, half width, beat it opens)
BREAK=29.5                                          # the whole lake breaks into floes
RUN=(33.5,38)                                       # Madness runs on the water
PICK={'money':1,'confidence':2,'work':3,'madness':4}
def tag(c,x,y,p,col,n=None):
    x=max(x,262)
    rr(c,x-90,y-42,180,60,16); rgb(c,INK,.78); c.fill(); txt(c,f'{round(p)}%',x+(14 if n else 0),y+7,46,col)
    if n: c.arc(x-92,y-12,30,0,2*pi); rgb(c,col); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); txt(c,str(n),x-92,y+4,40,INK)
def picks(c,b):
    """opening hook: WHO DO YOU PICK? + 4 numbered chips (comment your number)"""
    names=[('money','MONEY'),('confidence','CONFIDENCE'),('work','HARD WORK'),('madness','MADNESS')]
    for i,(k,nm) in enumerate(names):
        u=(b-.25-i*.5)*B
        if u<0: continue
        x=290+500*(i%2); y=470+100*(i//2); s=lp(1.4,1,back(cl(u/.2)))
        c.save(); c.translate(x,y); c.scale(s,s); rr(c,-225,-40,450,80,40); rgb(c,INK,.85); c.fill_preserve(); rgb(c,COL[k]); c.set_line_width(6); c.stroke()
        c.arc(-185,0,30,0,2*pi); rgb(c,COL[k]); c.fill(); txt(c,str(i+1),-185,15,44,INK); txt(c,nm,25,17,48,COL[k]); c.restore()
def stamp(c,s,x,y,u,col=(1,.2,.2)):
    if u<0: return
    k=lp(2.2,1,out(u/.18)); c.save(); c.translate(x,y); c.rotate(-.18); c.scale(k,k)
    c.select_font_face(FONT); c.set_font_size(90); e=c.text_extents(s); rr(c,-e[2]/2-24,-80,e[2]+48,104,10); rgb(c,col,cl(u/.1)); c.set_line_width(10); c.stroke()
    txt(c,s,0,0,90,col,cl(u/.1)); c.restore()
def sky(c,t):
    g=C.LinearGradient(0,0,0,IY); g.add_color_stop_rgb(0,.02,.03,.10); g.add_color_stop_rgb(1,.10,.16,.32); c.set_source(g); c.paint()
    r=np.random.default_rng(1)
    for i in range(70): c.arc(r.uniform(-2000,3000),r.uniform(0,900),r.uniform(1.5,3.5),0,2*pi); rgb(c,(1,1,1),.4+.4*sin(t*2+i)); c.fill()
    for k,(col,y0) in enumerate((((.3,1,.6),380),((.4,.7,1),470))):      # aurora ribbons
        c.move_to(-2000,y0)
        for x in range(-2000,3100,60): c.line_to(x,y0+60*sin(x*.006+t*.8+k)+30*sin(x*.017-t*1.3))
        c.line_to(3100,y0-170);
        for x in range(3100,-2001,-60): c.line_to(x,y0-170+50*sin(x*.005+t*.6+k*2))
        c.close_path(); g=C.LinearGradient(0,y0-170,0,y0+60); g.add_color_stop_rgba(0,*col,0); g.add_color_stop_rgba(1,*col,.28); c.set_source(g); c.fill()
    c.arc(860,640,60,0,2*pi); rgb(c,(.95,.97,1)); c.fill()
def water(c,t):
    g=C.LinearGradient(0,IY,0,H+600); g.add_color_stop_rgb(0,.05,.22,.32); g.add_color_stop_rgb(1,.0,.03,.08); c.set_source(g); c.rectangle(-3000,IY,7000,H+1500); c.fill()
    r=np.random.default_rng(3)
    for i in range(30):   # drifting particles
        x=(r.uniform(-1500,2500)+t*20)%4000-1500; y=r.uniform(IY+80,H+500); c.arc(x,y,r.uniform(2,4),0,2*pi); rgb(c,(.6,.9,1),.25); c.fill()
def floe_dy(x,b):        # after the break every slab bobs and tilts a little
    if b<BREAK: return 0,0
    k=cl((b-BREAK)/1.5); return 10*k*sin(x*.03+b*2.2),.08*k*sin(x*.05+b*1.7)
def ice(c,b,t):
    # ice from far left to the shore, minus the open holes; after BREAK: separate floes with gaps
    segs=[(-3000,SH)]
    for hx,hw,hb in HOLES:
        if b>=hb:
            k=cl((b-hb)/.25); w=hw*k; out_=[]
            for a,z in segs:
                if z<=hx-w or a>=hx+w: out_.append((a,z))
                else:
                    if a<hx-w: out_.append((a,hx-w))
                    if z>hx+w: out_.append((hx+w,z))
            segs=out_
    if b>=BREAK:
        k=cl((b-BREAK)/1.2); out_=[]
        for a,z in segs:
            x=a
            while x<z:
                e=min(z,x+(150 if x>200 else 600)); out_.append((x+14*k,e-14*k)); x=e
        segs=out_
    for a,z in segs:
        dy,rot=floe_dy((a+z)/2,b); c.save(); c.translate((a+z)/2,IY+dy); c.rotate(rot)
        w=z-a; rr(c,-w/2,-8,w,52,8); g=C.LinearGradient(0,-8,0,44); g.add_color_stop_rgb(0,.90,.97,1); g.add_color_stop_rgb(1,.55,.75,.9); c.set_source(g); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke()
        rgb(c,(1,1,1),.8); c.rectangle(-w/2+6,-6,w-12,6); c.fill(); c.restore()
    # chunks floating in the holes
    for i,(hx,hw,hb) in enumerate(HOLES):
        if b>=hb:
            for j in range(3): x=hx-hw*.6+j*hw*.6; y=IY+12+6*sin(t*3+j+i); c.save(); c.translate(x,y); c.rotate(.3*sin(t*2+j)); rr(c,-20,-10,40,22,5); fs(c,(.8,.92,1),4); c.restore()
    return segs
def cracks(c,b):
    r=np.random.default_rng(11)
    cr=[(520,0),(520,1),(520,2)]+[(hx,hb-2.5) for hx,hw,hb in HOLES]+[(300,24),(150,26),(620,22)]
    for i,(x,b0) in enumerate(cr):
        u=cl((b-b0)/2)
        if u<=0 or b>=BREAK: continue
        c.move_to(x,IY-6); px,py=x,IY-6
        for q in range(6): px+=r.uniform(-40,40)*u; py+=r.uniform(4,9)*u; c.line_to(px,py)
        rgb(c,(.2,.4,.6),.9); c.set_line_width(4); c.stroke()
def shore(c,t,b):
    c.move_to(SH-30,IY+44); c.curve_to(SH,IY-40,SH+60,IY-60,SH+140,IY-70); c.line_to(SH+500,IY-90); c.curve_to(SH+560,IY-60,SH+600,IY,SH+640,IY+44); c.close_path()
    rgb(c,(.92,.95,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(6); c.stroke()
    rgb(c,(.35,.35,.4)); c.move_to(SH+20,IY+44); c.line_to(SH+620,IY+44); c.line_to(SH+560,IY+300); c.line_to(SH+80,IY+300); c.close_path(); c.fill()
    # cabin
    x0=SH+180; y0=IY-80
    rgb(c,(.45,.25,.15)); c.rectangle(x0,y0-200,240,200); c.fill(); rgb(c,INK); c.set_line_width(6); c.rectangle(x0,y0-200,240,200); c.stroke()
    c.move_to(x0-30,y0-195); c.line_to(x0+120,y0-320); c.line_to(x0+270,y0-195); c.close_path(); fs(c,(.95,.97,1),6)
    rr(c,x0+30,y0-150,70,60,6); rgb(c,(1,.8,.35),.8+.2*sin(t*6)); c.fill(); rr(c,x0+140,y0-120,60,120,6); fs(c,(.3,.17,.1),5)
    for i in range(4):     # chimney smoke
        u=(t*.4+i/4)%1; c.arc(x0+200+30*sin(u*6),y0-330-u*300,18+30*u,0,2*pi); rgb(c,(.8,.85,.95),.4*(1-u)); c.fill()
    # pine trees
    for xt in(SH+460,SH+90):
        c.move_to(xt,IY-320); c.line_to(xt-60,IY-80); c.line_to(xt+60,IY-80); c.close_path(); fs(c,(.10,.30,.25),5)
def splash(c,x,y,u,n=16,s=1):
    if not 0<=u<.9: return
    r=np.random.default_rng(int(x))
    for i in range(n):
        a=r.uniform(-pi*.95,-pi*.05); v_=r.uniform(300,800)*s; c.arc(x+cos(a)*v_*u,y+sin(a)*v_*u+1500*u*u,r.uniform(6,14)*(1-u/.9)+.5,0,2*pi); rgb(c,(.7,.95,1)); c.fill()
def bubbles(c,x,y,b,b0):
    r=np.random.default_rng(int(x)+3)
    for i in range(8):
        u=((b-b0)*B*.6+i/8)%1; c.arc(x+20*sin(u*8+i),y-u*260,4+6*(1-u),0,2*pi); rgb(c,(.8,.95,1),.6*(1-u)); c.set_line_width(3); c.stroke()
def sink(c,who,x,b,b0,ex='shock',extra=None,d=1):
    u=(b-b0)*B
    if u<0: return
    y=IY-20+600*min(u,.35)/.35*.5 if u<.35 else IY+280+min(400,(u-.35)*220)
    fig(c,who,x,y,FLY if u<.4 else UP,d,S1,ex,rot=.3*sin(u*3))
    if extra: extra(x,y)
    if u>.3: bubbles(c,x+20,y-260,b,b0)
def goldsack(c,x,y):
    c.save(); c.translate(x,y); c.arc(0,0,48,0,2*pi); fs(c,(.95,.75,.2),6); txt(c,'$',0,18,56,INK); c.move_to(-14,-44); c.line_to(0,-66); c.line_to(14,-44); rgb(c,(.7,.5,.1)); c.set_line_width(8); c.stroke(); c.restore()
def plank(c,x,y,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); rr(c,-110,-12,220,24,6); fs(c,(.75,.5,.28),5); c.restore()
def mad_x(b):
    if b<RUN[0]: return 520
    u=cl((b-RUN[0])/(RUN[1]-RUN[0])); return lp(520,GOAL,u**1.3)
def pct(b):
    pr=lambda x,x0:cl((x-x0)/(GOAL-x0))*100
    m=pr(lp(380,560,cl((b-1)/4.5)),380)*.55+5 if b<5.5 else lp(48,0,cl((b-5.5)/.4))
    cf=lp(8,85,cl((b-6)/7)) if b<15.6 else lp(85,0,cl((b-15.6)/.4))
    hw=lp(3,95,cl((b-2)/24)) if b<26.5 else lp(95,0,cl((b-26.5)/.4))
    md=2 if b<RUN[0] else lp(2,100,cl((b-RUN[0])/(RUN[1]-RUN[0]))**1.3)
    return dict(money=m,confidence=cf,work=hw,madness=md)
def world(c,t,b):
    sky(c,t); water(c,t); shore(c,t,b); segs=ice(c,b,t); cracks(c,b); pc=pct(b)
    # MONEY: runs with the gold sack, breaks through at 5.5, sinks holding it
    if b<1: fig(c,'money',420,IY,bob(G,t),1,S1,'happy'); goldsack(c,460,IY-300)
    elif b<5.5:
        x=lp(420,560,cl((b-1)/4.5)); fig(c,'money',x,IY,run(t,1.6),1,S1,'angry'); goldsack(c,x+30,IY-300+8*sin(t*10))
    else:
        sink(c,'money',560,b,5.5,'shock',lambda x,y:goldsack(c,x+30,y-300)); splash(c,560,IY,(b-5.5)*B)
    # CONFIDENCE: poses, then skates (6-13), backflip (13-15.6), through the ice
    if b<6: fig(c,'confidence',310,IY,bob(UP if (b%2)<1 else G,t),1,S1,'happy')
    elif b<13:
        u=cl((b-6)/7); x=lp(310,690,sm(u)); p=keys([(0,P(0,0,.3,0,(60,-10),(-60,-20),(40,0),(-60,-10))),(.5,P(0,0,.3,0,(70,-40),(-50,0),(50,0),(-70,-30))),(1,P(0,0,.3,0,(60,-10),(-60,-20),(40,0),(-60,-10)))],(b*.5)%1)
        fig(c,'confidence',x,IY,p,1,S1,'happy')
        r=np.random.default_rng(4)
        for i in range(5): xx=x-60-i*50; rgb(c,(1,1,1),.5-.1*i); c.arc(xx,IY-4,6,0,2*pi); c.fill()
    elif b<15.6:
        u=(b-13)/2.6; y=IY-sin(pi*u)*380; fig(c,'confidence',690,y,FLY if .1<u<.9 else CROUCH,1,S1,'happy',rot=-2*pi*sm(cl((u-.1)/.8)))
    else:
        sink(c,'confidence',690,b,15.6,'shock'); splash(c,690,IY,(b-15.6)*B)
    # HARD WORK: walks with a plank, bridges the money hole (11-14) and the confidence hole (19-22), 95% at the thin edge, breaks at 26.5
    hx=hwx(b)
    if b<26.5:
        on_pl=(14<=b<17 and 465<hx<655) or (22<=b<26.5 and 600<hx<780)
        lay=(11<=b<14) or (19.5<=b<22)
        p=CROUCH if lay else (run(t,.9) if hwmoving(b) else bob(G,t))
        fig(c,'work',hx,IY,p,1,S1,'angry')
        if b<11: plank(c,hx+30,IY-230,-.15)
        elif b<14: u=(b-11)/3; plank(c,lp(hx+30,560,sm(u)),lp(IY-230,IY-12,sm(u)),lp(-.15,0,sm(u)))
        elif b<19.5: plank(c,hx+30,IY-230,-.15) if b>=17 else None
        elif b<22: u=(b-19.5)/2.5; plank(c,lp(hx+30,690,sm(u)),lp(IY-230,IY-12,sm(u)),lp(-.15,0,sm(u)))
    if 14<=b<BREAK: plank(c,560,IY-12)
    if b>=22 and b<BREAK: plank(c,690,IY-12)
    if b>=26.5:      # hangs on the edge of the hole, does not sink
        u=(b-26.5)*B; y=IY+lp(-20,170,cl(u/.3)); fig(c,'work',770,y,UP,1,S1,'hurt' if u>.4 else 'shock'); splash(c,770,IY,u)
    # MADNESS: jumps on the ice for fun (cracks), cackles, wobbling floe, then RUNS ON THE WATER
    mx=mad_x(b)
    if b<RUN[0]:
        if b<3 or 7<b<9: jh=abs(sin(pi*b*2))*120; fig(c,'madness',520,IY-jh-floe_dy(520,b)[0],FLY if jh>30 else CROUCH,-1,S1,'happy')
        elif b>=31.8: fig(c,'madness',520,IY+floe_dy(520,b)[0],CROUCH,1,S1,'angry')
        else: fig(c,'madness',520,IY+floe_dy(520,b)[0],bob(G,t,10),1 if b>BREAK else -1,S1,'happy' if (b%2)<1 else ('shock' if b>BREAK else 'angry'))
    elif b<RUN[1]+.4:
        fig(c,'madness',mx,IY+6,run(t,6),1,S1*1.05,'angry')
        r=np.random.default_rng(int(b*6))
        for k in range(14):       # step splashes behind him
            bb=RUN[0]+k*.33
            if bb<=b: splash(c,mad_x(bb),IY+20,(b-bb)*B,8,.6)
        rgb(c,(1,1,1),.5); c.set_line_width(5)
        for k in range(5): y=IY-80-k*45; c.move_to(mx-90,y); c.line_to(mx-260-40*k,y); c.stroke()
    else:
        fig(c,'madness',GOAL+lp(0,20,cl((b-RUN[1])*.5)),IY-70,bob(UP,t,8) if b<46 else bob(G,t,5),1,S1,'happy')
    return pc,hx,mx
def hwmoving(b): return (2<=b<11) or (14<=b<19.5) or (22<=b<26.5)
def hwx(b):
    if b<2: return 200
    if b<11: return lp(200,440,(b-2)/9)
    if b<14: return 440
    if b<19.5: return lp(440,590,(b-14)/5.5)
    if b<22: return 590
    return lp(590,770,cl((b-22)/4.5))
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    sh=sum(k*math.exp(-(b-h)*5) for h,k in((0,6),(1,6),(2,6),(5.5,20),(15.6,22),(26.5,20),(BREAK,34),(RUN[1],14)) if b>=h)
    zm=1 if b<48 else lp(1,.32,sm((b-48)/5))
    c.save(); c.translate(sh*sin(t*91)*.5,sh*cos(t*77)*.5); c.translate(540,1290); c.scale(1.2*zm,1.2*zm); c.translate(-lp(580,540,1-zm) if zm<1 else -580,-IY)
    pc,hx,mx=world(c,t,b)
    if b>=48:     # far shores appear when the camera pulls back: lake everywhere
        for xx in(-2400,3300): rgb(c,(.85,.9,1)); c.rectangle(xx,IY-60,600,104); c.fill()
    if b<48:
        if b<5.5: tag(c,lp(420,560,cl((b-1)/4.5)) if b>=1 else 420,IY-470,pc['money'],COL['money'],PICK['money'])
        if b<15.6: tag(c,lp(310,690,sm(cl((b-6)/7))) if b>=6 else 310,IY-400 if b<13 else IY-470,pc['confidence'],COL['confidence'],PICK['confidence'])
        if b<26.5: tag(c,hx,IY-470,pc['work'],COL['work'],PICK['work'])
        tag(c,min(mx,GOAL),IY-(400 if b<RUN[1] else 470),pc['madness'],COL['madness'],PICK['madness'])
    c.restore()
    if 5.8<b<8.5: stamp(c,'FAILED',560,900,(b-5.8)*B)
    if 15.9<b<18.5: stamp(c,'FAILED',640,900,(b-15.9)*B)
    if 26.8<b<29.5: stamp(c,'FAILED',700,900,(b-26.8)*B)
    if RUN[0]-1.5<=b<RUN[0]: rgb(c,INK,.4); c.paint()
    if BREAK<=b<BREAK+.25: rgb(c,(1,1,1),.6*(1-(b-BREAK)/.25)); c.paint()
    if b<3.2: k=1+.06*math.exp(-(b%1)*5); c.save(); c.translate(540,250); c.scale(k,k); txt(c,'WHO DO YOU PICK?',0,0,120,(1,1,1),1,18); c.restore(); txt(c,'COMMENT YOUR NUMBER',540,360,64,(1,.85,.3),1,12); picks(c,b)
    elif b<5.5: txt(c,'WHO ESCAPES',540,180,110,ol=18); txt(c,'THE FROZEN LAKE?',540,320,118,(.5,.9,1),1,20); picks(c,b)
    elif b<9: lab(c,'GOLD SINKS.',(b-5.5)*B,300,160,COL['money'])
    elif b<13: lab(c,'CONFIDENCE: '+str(round(pc['confidence']))+'%',(b-9)*B,300,120,COL['confidence'])
    elif b<15.6: lab(c,'VICTORY FLIP...',(b-13)*B,300,140,COL['confidence'])
    elif b<19: lab(c,'...ON THIN ICE.',(b-15.6)*B,300,140,(1,.35,.35))
    elif b<24: lab(c,'HARD WORK BROUGHT A PLANK',(b-19)*B,300,96,COL['work'])
    elif b<26.5: lab(c,'95%...',(b-24)*B,300,170,COL['work'])
    elif b<BREAK: lab(c,'THE EDGE WAS THIN',(b-26.5)*B,300,120,(1,.35,.35))
    elif b<RUN[0]-1.5: lab(c,'THE LAKE IS BREAKING',(b-BREAK)*B,300,110,(.5,.9,1))
    elif b<RUN[0]: lab(c,'MADNESS: 2%',(b-RUN[0]+1.5)*B,300,150,COL['madness'])
    elif b<RUN[1]: lab(c,'RUN.',(b-RUN[0])*B,300,200,COL['madness'])
    elif b<42: lab(c,'MADNESS: 100%',(b-RUN[1])*B,300,150,COL['madness'])
    elif b<48: pop(c,'TOO FAST TO SINK.',540,230,120,(b-42)*B); pop(c,'THIS TIME THE RUSH WORKED.',540,360,80,(b-43)*B,COL['madness'])
    else:
        if b<54: pop(c,'...IT WAS AN ISLAND.',540,300,110,(b-50)*B,(.5,.9,1))
        else: pop(c,'DID YOUR PICK',540,240,120,(b-54)*B); pop(c,'MAKE IT?',540,380,150,(b-54.5)*B,(1,.85,.3))
        if b>=58: pop(c,'FOLLOW FOR ROUND 2',540,800,72,(b-58)*B,(1,1,1),14)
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
