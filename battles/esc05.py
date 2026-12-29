# ESCAPE04: WHO ESCAPES THE PIT?  (stick-figure Short 1080x1920, 128 BPM grid for ELECTROSOULS - Best Part Slowed, sfx only)
# One deep stone pit seen in cross-section. A stone lid slides over the opening from frame 0 (the light shrinks the whole time).
# Talent wall-jumps to 85% and slips on moss. Money floats up with a bought balloon -> pops on a spike under the lid, lands on Talent.
# Madness stacks both of them, climbs, grabs the rim at 95% -> the lid closes on his fingers, he ends head-first in the floor.
# CURIOSITY (new, pink, little antenna) never climbs: she watches a leaf blow out from behind a rock at the floor.
# In the dark only that crack glows: she pushes the rock, a tunnel -> 100%. Outside... she steps into PIT 2 (cliffhanger).
import v; from v import *
v.COL.update(curiosity=(1,.42,.72)); v.NAME.update(curiosity='CURIOSITY'); v.B=B=60/128; END=68
FL=1360; RIM=270; LW=125; RW=955; CLOSE=32
_fig=v.fig
def fig2(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='curiosity':     # curly antenna with a ball
        c.save(); c.translate(hx,hy); c.scale(s,s); rgb(c,INK); c.set_line_width(6)
        c.move_to(4*d,-46); c.curve_to(10*d,-80,40*d,-78,30*d,-100); c.stroke(); c.arc(30*d,-104,11,0,2*pi); fs(c,(1,.85,.3),4); c.restore()
    return hx,hy
v.fig=fig=fig2
S1=S0*.85
def lidx(b): return lp(330,RW+10,min(1,max(0,b)/CLOSE)**1.15)
def dark(b): return .78*min(1,max(0,b)/CLOSE)**1.5 if b<CLOSE else .9
def tag(c,x,y,p,col):
    rr(c,x-90,y-42,180,60,16); rgb(c,INK,.78); c.fill(); txt(c,f'{round(p)}%',x,y+7,46,col)
def stamp(c,s,x,y,u,col=(1,.2,.2)):
    if u<0: return
    k=lp(2.2,1,out(u/.18)); c.save(); c.translate(x,y); c.rotate(-.18); c.scale(k,k)
    c.select_font_face(FONT); c.set_font_size(90); e=c.text_extents(s); rr(c,-e[2]/2-24,-80,e[2]+48,104,10); rgb(c,col,cl(u/.1)); c.set_line_width(10); c.stroke()
    txt(c,s,0,0,90,col,cl(u/.1)); c.restore()
def pit(c,t,b):
    # sky strip + rim ground
    g=C.LinearGradient(0,0,0,RIM); g.add_color_stop_rgb(0,.45,.70,.95); g.add_color_stop_rgb(1,.85,.92,1); c.set_source(g); c.rectangle(0,0,W,RIM); c.fill()
    rgb(c,(.30,.55,.22)); c.rectangle(0,RIM-30,LW,40); c.rectangle(RW,RIM-30,W-RW,40); c.fill()
    # pit interior
    g=C.LinearGradient(0,RIM,0,FL); g.add_color_stop_rgb(0,.33,.36,.38); g.add_color_stop_rgb(1,.17,.18,.21); c.set_source(g); c.rectangle(LW,RIM,RW-LW,FL-RIM); c.fill()
    r=np.random.default_rng(6)
    for i in range(60):   # bricks / stones
        x=r.uniform(LW,RW); y=r.uniform(RIM,FL); c.save(); c.translate(x,y); c.scale(r.uniform(40,90),r.uniform(16,30)); c.arc(0,0,1,0,2*pi); c.restore(); rgb(c,(0,0,0),.13); c.fill()
    for i in range(14):   # moss streaks on the right wall
        y=r.uniform(RIM+200,FL-300); rgb(c,(.25,.5,.2),.55); c.save(); c.translate(RW-14,y); c.scale(16,r.uniform(40,90)); c.arc(0,0,1,0,2*pi); c.restore(); c.fill()
    # side rock
    for x0,x1 in((0,LW),(RW,W)):
        rgb(c,(.12,.10,.10)); c.rectangle(x0,RIM+10,x1-x0,H); c.fill()
    rgb(c,(.12,.10,.10)); c.rectangle(0,FL,W,H-FL); c.fill(); rgb(c,(.40,.36,.33)); c.rectangle(LW,FL,RW-LW,10); c.fill()
    # light shaft from the opening
    lx=lidx(b)
    if lx<RW:
        c.move_to(lx,RIM); c.line_to(RW,RIM); c.line_to(RW+40,FL); c.line_to(lx-80,FL); c.close_path()
        g=C.LinearGradient(0,RIM,0,FL); g.add_color_stop_rgba(0,1,.95,.75,.32); g.add_color_stop_rgba(1,1,.95,.75,.10); c.set_source(g); c.fill()
def lid(c,b):
    lx=lidx(b); c.save(); rr(c,lx-900,RIM-95,900,80,14); fs(c,(.48,.45,.42),7)
    for k in range(5): c.arc(lx-120-k*170,RIM-55,10,0,2*pi); rgb(c,(.35,.32,.30)); c.fill()
    for k in range(6):   # spikes under the lid
        x=lx-60-k*120; c.move_to(x-22,RIM-16); c.line_to(x,RIM+40); c.line_to(x+22,RIM-16); c.close_path(); fs(c,(.55,.52,.5),5)
    c.restore()
def rock_(c,x,y,s=1):
    c.save(); c.translate(x,y); c.scale(s,s); c.move_to(-60,0)
    for a,q in((-50,-60),(-10,-78),(40,-66),(64,-20),(60,0)): c.line_to(a,q)
    c.close_path(); fs(c,(.45,.42,.40),6); c.restore()
RX=200      # rock against the left wall, the tunnel is behind it
def rockx(b): return RX if b<38.5 else RX-lp(0,120,cl((b-38.5)/.6))
def leaf(c,b,t,b0):
    u=(b-b0)*B
    if not 0<=u<2.5: return
    x=RX-40+260*u; y=FL-50-120*u+30*sin(u*7); c.save(); c.translate(x,y); c.rotate(u*5); c.scale(1,.55); c.arc(0,0,18,0,2*pi); rgb(c,(.45,.8,.3)); c.fill(); c.restore()
def wall_path(u):     # Talent's zig-zag wall jumps, u 0..1
    k=u*8; i=int(k); f=k-i
    xs=[RW-70 if j%2==0 else RW-250 for j in range(10)]; y=lp(FL,RIM+190,u)
    return lp(xs[i],xs[i+1],sm(f)),y-60*sin(pi*f)
def pct(b):
    t_=lp(15,85,cl(b/9)) if b<9 else lp(85,0,cl((b-9)/.5))
    m=5 if b<11 else (lp(5,80,cl((b-11)/7)) if b<18.5 else lp(80,0,cl((b-18.5)/.5)))
    md=lp(10,95,cl((b-23)/7)) if b<32 else lp(95,0,cl((b-32)/.4))
    cu=1 if b<38.5 else lp(1,100,cl((b-38.5)/1.5))
    return dict(talent=t_,money=m,madness=md,curiosity=cu)
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<43:
        sh=sum(k*math.exp(-(b-h)*5) for h,k in((9,10),(18.5,14),(20,22),(32,34),(33.4,28),(38.5,20)) if b>=h)+(4*abs(sin(b*pi)) if b<CLOSE else 0)
        c.save(); c.translate(sh*sin(t*91)*.5,sh*cos(t*77)*.5); c.translate(540,1420); c.scale(1.22,1.22); c.translate(-540,-FL)
        pit(c,t,b); pc=pct(b)
        # TALENT: wall jumps, slips at 9, falls; dazed on the floor; picked up by Madness at 21.5
        tx,ty=860,FL
        if b<9:
            tx,ty=wall_path(cl(.08+.92*b/9)); u=(b*8/9)%1; d=1 if int(b*8/9)%2==0 else -1
            fig(c,'talent',tx,ty,FLY if .15<u<.85 else CROUCH,-d,S1,'happy')
        elif b<10.3:
            u=(b-9)/1.3; tx,ty=lp(RW-250,860,u),lp(RIM+190,FL,u*u); fig(c,'talent',tx,ty,FLY,1,S1,'shock',rot=-5*u)
        elif b<21.5:
            fig(c,'talent',860,FL,SLEEP,-1,S1,'hurt' if b<18.6 or b>20.5 else 'dead')
        # MONEY: balloon float, pops at 18.5 on a spike, lands on Talent at 20
        if b<11: fig(c,'money',420,FL,bob(G,t),1,S1,'happy')
        elif b<18.5:
            u=cl((b-11)/7); my=lp(FL,RIM+560,sm(u)); mx=420+30*sin(b*1.3)
            br=lp(20,90,cl((b-11)/1.2)); c.move_to(mx+20,my-240); c.line_to(mx+20,my-240-max(0,br*1.2)); rgb(c,INK); c.set_line_width(4); c.stroke()
            c.save(); c.translate(mx+20,my-260-br*1.6); c.scale(1,1.15); c.arc(0,0,br,0,2*pi); fs(c,(.95,.25,.3),6); txt(c,'$',0,br*.35,br,(1,.85,.3)); c.restore()
            fig(c,'money',mx,my,UP,1,S1,'happy')
        elif b<20:
            u=(b-18.5)/1.5; mx,my=lp(440,860,u),lp(RIM+560,FL-60,u*u); fig(c,'money',mx,my,FLY,1,S1,'shock',rot=4*u)
            if b<19.2:
                for i in range(12): a=i*pi/6; q=(b-18.5)*400; c.arc(460+cos(a)*q,RIM+20+sin(a)*q,9,0,2*pi); rgb(c,(.95,.25,.3)); c.fill()
        elif b<21.5: fig(c,'money',860,FL-90,SLEEP,1,S1,'dead')
        # MADNESS: waits/cackles, stacks them (21.5-23), climbs, wall-jumps to the rim (23-30), hangs, lid slams at 32, falls head-first
        if b<21.5: fig(c,'madness',570,FL,bob(G,t,8),1,S1,'happy' if (b%2)<1 else 'angry')
        if 21.5<=b<43:
            stk=[('money',SIT,FL),('talent',SIT,FL-150)]
            for n,p,y in stk: fig(c,n,880,y,p,-1,S1,'dead' if b<34 else 'hurt')
        if 21.5<=b<23: u=(b-21.5)/1.5; fig(c,'madness',lp(570,820,u),FL,run(t,3),1,S1,'happy')
        elif 23<=b<30:
            u=cl((b-23)/7); mx=lp(880,RW-60,u)-(40*sin(u*9*pi) if u>.25 else 0); my=lp(FL-300,RIM+540,sm(u))
            fig(c,'madness',mx,my,FLY if (b*2)%1<.6 else CROUCH,-1,S1,'happy')
        elif 30<=b<32: fig(c,'madness',RW-40,RIM+540+4*sin(t*20),UP,-1,S1,'happy')
        elif 32<=b<33.4:
            u=(b-32)/1.4; fig(c,'madness',lp(RW-40,760,u),lp(RIM+540,FL+40,u*u),FLY,-1,S1,'shock',rot=lp(0,pi,u))
        elif b>=33.4:      # head-first in the floor, legs kicking
            c.save(); c.translate(760,FL-235); c.rotate(pi); fig(c,'madness',0,0,keys([(0,G),(.5,STR),(1,G)],(t*3)%1),1,S1,'dead'); c.restore()
            rgb(c,(.12,.10,.10)); c.rectangle(LW,FL+10,RW-LW,300); c.fill()
        # CURIOSITY: never climbs, studies the rock and the leaf
        cx=300
        if b<38.5:
            cyc=(b%8)/8
            p=keys([(0,G),(.3,CROUCH),(.55,CROUCH),(.7,DRAW),(1,G)],cyc) if b<34 else (PSH if b>=36 else CROUCH)
            if 36<=b<38.5: cx=300-30*abs(sin(pi*(b-36)))
            fig(c,'curiosity',cx,FL,p,-1,S1,'happy' if b<CLOSE else 'shock')
            for b0 in(2,12,24): leaf(c,b,t,b0)
            if b<CLOSE and (b%8)>4: txt(c,'?',cx+20,FL-330,80,COL['curiosity'],1,10)
        else:
            u=(b-38.5)*B; cx=lp(300,RX-40,cl(u*1.5))
            fig(c,'curiosity',cx,FL,run(t,3) if u<.7 else CROUCH,-1,S1,'happy')
        rock_(c,rockx(b),FL,1.0)
        lid(c,b)
        # darkness as the lid closes; after it closes only the crack behind the rock glows
        a=dark(b)
        if a>.02: rgb(c,(0,0,.02),a); c.rectangle(0,RIM-100,W,H); c.fill()
        if b>=CLOSE+1.5:
            k=cl((b-CLOSE-1.5)/1.5)*(1 if b<38.5 else 2.2)
            g=C.RadialGradient(LW,FL-40,5,LW,FL-40,300+300*(b>=38.5)); g.add_color_stop_rgba(0,1,.95,.7,.7*min(1,k)); g.add_color_stop_rgba(1,1,.9,.6,0); c.set_source(g); c.paint()
            c.move_to(LW,FL-70); c.line_to(LW+500*k,FL-10); c.line_to(LW,FL-10); c.close_path(); rgb(c,(1,.95,.75),.35*min(1,k)); c.fill()
            if b>=36: fig(c,'curiosity',cx,FL,PSH if b<38.5 else (run(t,3) if (b-38.5)*B<.7 else CROUCH),-1,S1,'angry' if b<38.5 else 'happy')
        # tags
        if b<10.3: tag(c,tx,ty-330,pc['talent'],COL['talent'])
        if 10<b<18.5: tag(c,420 if b<18.5 else 860,(FL if b<11 else lp(FL,RIM+560,sm(cl((b-11)/7))))-330 if b<18.5 else FL-330,pc['money'],COL['money'])
        if 22.5<b<33: tag(c,RW-120,(lp(FL-300,RIM+540,sm(cl((b-23)/7))) if b<30 else RIM+540)+120,pc['madness'],COL['madness'])
        if b<CLOSE or b>=36: tag(c,cx,FL-420,pc['curiosity'],COL['curiosity'])
        c.restore()
        if 9.3<b<12: stamp(c,'FAILED',700,880,(b-9.3)*B)
        if 18.8<b<22: stamp(c,'FAILED',520,760,(b-18.8)*B)
        if 32.2<b<35: stamp(c,'FAILED',620,900,(b-32.2)*B)
        if b<9: txt(c,'WHO ESCAPES',540,180,110,ol=18); txt(c,'THE PIT?',540,320,140,(1,.75,.2),1,22)
        elif b<11: lab(c,'MOSS.',(b-9)*B,300,170,COL['talent'])
        elif b<18.5: lab(c,'MONEY BOUGHT A BALLOON',(b-11)*B,300,96,COL['money'])
        elif b<21.5: lab(c,'POP.',(b-18.5)*B,300,190,(1,.35,.35))
        elif b<30: lab(c,'MADNESS USES THEM',(b-21.5)*B,300,110,COL['madness'])
        elif b<32: lab(c,'95%...',(b-30)*B,300,170,COL['madness'])
        elif b<34: lab(c,'LID CLOSED.',(b-32)*B,300,150)
        elif b<36: lab(c,'...LIGHT?',(b-34)*B,300,160,(1,.9,.6))
        elif b<38.5: lab(c,'CURIOSITY: 1%',(b-36)*B,300,140,COL['curiosity'])
        else: lab(c,'SHE LOOKED DOWN.',(b-38.5)*B,300,130,COL['curiosity'])
        if 34<=b<34.3: rgb(c,INK,.5); c.paint()
        if 38.5<=b<38.75: rgb(c,(1,1,1),.7*(1-(b-38.5)/.25)); c.paint()
    else:   # OUTSIDE
        u=(b-43)*B
        g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.62,.95); g.add_color_stop_rgb(.65,.80,.90,1); c.set_source(g); c.paint()
        c.arc(820,520,110,0,2*pi); rgb(c,(1,.95,.6)); c.fill()
        GY=1250; c.save(); c.translate(540,1420); c.scale(1.3,1.3); c.translate(-540,-GY)
        for i,(x,h) in enumerate(((150,160),(520,120),(900,190))): c.save(); c.translate(x,GY); c.scale(420,h); c.arc(0,0,1,pi,2*pi); c.restore(); rgb(c,(.42,.66,.32)); c.fill()
        rgb(c,(.30,.55,.22)); c.rectangle(0,GY,W,H); c.fill()
        # her exit hole on the left, the old pit's closed lid in the middle
        c.save(); c.translate(280,GY+10); c.scale(90,40); c.arc(0,0,1,0,2*pi); c.restore(); rgb(c,(.08,.06,.05)); c.fill()
        rr(c,380,GY-40,330,60,12); fs(c,(.48,.45,.42),6)
        P2=840          # PIT 2 opens under her at 55
        if b>=55: k=cl((b-55)/.5); c.save(); c.translate(P2,GY+20); c.scale(180*k+1,60*k+1); c.arc(0,0,1,0,2*pi); c.restore(); rgb(c,(.06,.05,.05)); c.fill()
        if b<44.5: q=(b-43)/1.5; fig(c,'curiosity',280,lp(GY+200,GY,out(q)),UP,1,S1,'happy')
        elif b<53: fig(c,'curiosity',lp(280,330,cl((b-44.5)/1)),GY,bob(UP if b<50 else G,t,10),1,S1,'happy')
        elif b<55: fig(c,'curiosity',lp(330,P2,sm((b-53)/2)),GY,run(t,2.6),1,S1,'happy')
        elif b<56.5: fig(c,'curiosity',P2,lp(GY,GY+500,((b-55)/1.5)**2),FLY,1,S1,'shock')
        # Madness still head-first under the lid: only his legs kick out of the ground
        if 44<b:
            c.save(); c.translate(545,GY-40); c.rotate(pi); c.scale(.5,.5)
            for e in(-1,1): line(c,[(e*20,0),(e*30+10*sin(t*12+e),70)],COL['madness'],19)
            c.restore()
        if b<55: tag(c,lp(280,330,cl((b-44.5)/1)) if b<53 else lp(330,P2,sm((b-53)/2)),GY-420,100,COL['curiosity'])
        c.restore()
        if b<48: lab(c,'CURIOSITY: 100%',u,300,150,COL['curiosity'])
        elif b<50.5: lab(c,'EVERYONE LOOKED UP.',(b-48)*B,300,110)
        elif b<55: lab(c,'SHE LOOKED DOWN.',(b-50.5)*B,300,130,COL['curiosity'])
        else:
            lab(c,'...PIT 2?',(b-56)*B,300,180,(1,.75,.2))
            if b>=59: pop(c,'FOLLOW FOR ROUND 2',540,820,72,(b-59)*B,(1,1,1),14)
        if u<.15: rgb(c,(1,1,1),.8*(1-u/.15)); c.paint()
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
