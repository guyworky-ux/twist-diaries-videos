# WHO OUTRUNS MADNESS?  (stick-figure chase Short, 1080x1920, 128 BPM grid like Battle01 -> ELECTROSOULS)
# The picture NEVER stops: side-scrolling night chase. Money is too heavy (caught), Luck survives pit 1 by luck, falls in pit 2,
# Talent looks back laughing and runs into a pole (caught, dead). Hard Work keeps his pace, loses his helmet, jumps the canyon.
# Madness jumps short and falls. Hard Work keeps running at 100%... a hand grabs the canyon edge: "HE'S STILL COMING".
import v; from v import *
v.B=B=60/128; END=76
V=900.0; GY=1330; S=.78
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
XR=dict(money=[(0,560),(4,480),(9.6,330)],luck=[(0,400),(12,410),(20,420)],talent=[(0,820),(20,830),(30,820)],
        work=[(0,700),(34,700),(50,620),(56,620),(62,540),(80,540)],madness=[(0,250),(6,270),(9.6,320),(11,260),(30,280),(32,400),(34,290),(50,480),(54,480)])
SV=dict(money=[(0,25),(4,20),(9.6,8),(10,0)],luck=[(0,25),(10,33),(15,20),(16.4,45),(21.8,48),(22.4,0)],
        talent=[(0,25),(10,33),(22,52),(30,80),(31,80),(31.4,6),(32.2,0)],
        work=[(0,25),(10,33),(22,52),(32.2,58),(36,40),(46,14),(50,5),(54,8),(55.8,60),(57.5,100),(80,100)])
xr=lambda n,b:I(b,XR[n]); sv=lambda n,b:I(b,SV[n]) if n in SV else 0
def ox(tb,b,x0=540): return x0+V*(tb-b)*B        # screen x of a world object that passes x0 at beat tb
PITS=[(15,230),(22,230),(55,430)]                  # (beat it passes x=540, width)
POLE=31.0; HURD=40.0
CAUGHT=dict(money=10,talent=32.2)
def pit_t(n,tb,x0): return tb+(540-x0)/V/B         # beat when the pit centre is under runner at x0
def jump(b,tj,h=190,d=.55):
    u=(b-tj)*B/d+.5; return -h*4*u*(1-u) if 0<=u<=1 else 0
def world(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.04,.04,.12); g.add_color_stop_rgb(.7,.18,.08,.2); g.add_color_stop_rgb(1,.05,.03,.06); c.set_source(g); c.paint()
    r=np.random.default_rng(1)
    for i in range(60): c.arc(r.uniform(0,W),r.uniform(0,900),r.uniform(1.2,3),0,2*pi); rgb(c,(1,1,1),.5+.3*sin(t*2+i)); c.fill()
    c.arc(820,300,80,0,2*pi); rgb(c,(1,.4,.35)); c.fill()   # red moon
    for layer,(sp,col,hmin,hmax) in enumerate(((.15,(.10,.07,.18),250,520),(.4,(.07,.05,.12),180,420))):
        off=(V*sp*t)%1600; r=np.random.default_rng(10+layer)
        for k in range(-1,3):
            xs=0
            while xs<1600:
                w=r.uniform(90,180); h=r.uniform(hmin,hmax); X=xs+k*1600-off
                c.rectangle(X,GY-h-40,w-6,h+40); rgb(c,col); c.fill()
                for wy in range(int(GY-h),int(GY-60),48):
                    for wx in range(int(X+14),int(X+w-30),34):
                        if (wx*7+wy*3)%5==0: c.rectangle(wx,wy,12,18); rgb(c,(1,.8,.4),.35); c.fill()
                xs+=w
            r=np.random.default_rng(10+layer)
    # ground with pits
    c.rectangle(0,GY,W,H-GY); rgb(c,(.16,.12,.16)); c.fill()
    off=(V*t)%120
    for k in range(-1,11): c.rectangle(k*120-off,GY+10,60,10); rgb(c,(.3,.25,.3)); c.fill()
    c.rectangle(0,GY,W,8); rgb(c,(.45,.4,.45)); c.fill()
    for tb,w in PITS:
        x=ox(tb,b)
        if -w<x<W+w:
            c.rectangle(x-w/2,GY-2,w,H-GY+4); rgb(c,(.02,.01,.03)); c.fill()
            for e in(-1,1): c.rectangle(x+e*w/2-(10 if e>0 else 0),GY,10,H-GY); rgb(c,(.3,.22,.25)); c.fill()
    x=ox(POLE,b,820)
    if -50<x<W+50: c.rectangle(x-16,GY-520,32,520); fs(c,(.6,.62,.7),6); rr(c,x-70,GY-540,140,40,10); fs(c,(1,.75,.2),5)
    x=ox(HURD,b,620)
    if -80<x<W+80: c.rectangle(x-60,GY-110,120,16); fs(c,(.95,.35,.2),5); c.rectangle(x-56,GY-100,10,100); fs(c,(.8,.8,.85),4); c.rectangle(x+46,GY-100,10,100); fs(c,(.8,.8,.85),4)
def tag(c,n,x,y,b):
    s=sv(n,b)
    if s<=0 and n!='madness': return
    col=COL[n]; txt(c,NAME[n],x,y-270,32,col,1,8)
    if n!='madness': txt(c,f'{round(s)}%',x,y-222,46,mix((1,.3,.3),(.3,1,.45),cl(s/70)),1,10)
def runner(c,t,b,n):
    x=xr(n,b); y=GY; ex='angry'; sp=3.2; rot=0; p=None; hat=None
    for tb,w in PITS[:2]:
        tj=pit_t(n,tb,x)
        if n=='luck' and tb==22 and b>=tj-.3:      # falls into pit 2
            u=(b-tj+.3)*B; x=ox(tb,b); y=GY+1600*u*u; p=FLY; ex='hurt'; rot=u*5
        elif n=='luck' and tb==15 and tj-.3<b<tj+1.2:   # stumbles in pit 1, lucky bounce
            u=(b-tj+.3)*B; y=GY+lp(0,1,cl(u/.25))*120-cl((u-.25)/.2)*120+jump(b,tj+.9,320,.6); ex='shock' if u<.45 else 'happy'
        else: y+=jump(b,tj)
    if n=='work':
        y+=jump(b,pit_t(n,HURD,x)-0.0+(540-620)/V/B*0,170) if False else jump(b,HURD+(620-x)/V/B,170)
        y+=jump(b,55,330,1.05)
        if b>=55.8: ex='happy'
        elif b>44: ex='tired'
        sp=3.2 if b<44 else 2.6
        if 50<=b<55: sp=3.6; ex='angry'
    if n=='talent':
        if 27.5<b<30: ex='happy'; p=run(t,3.4)+P(0,0,-.25,-.4,(0,0),(0,0),(0,0),(0,0)) ; d=1
        if b>=POLE: u=(b-POLE)*B; x=ox(POLE,b,820)-40; y=GY; p=keys([(0,REC),(.3,SLEEP)],u); ex='hurt' if b<32.2 else 'dead'
    if n=='money':
        if b>=CAUGHT['money']: u=(b-10)*B; x=330-V*u*.6; y=GY-900*u+2200*u*u; p=FLY; ex='hurt'; rot=u*9
        else: ex='tired' if b>4 else 'angry'; sp=2.4
    if p is None: p=run(t,sp)
    if y>H+300 or x<-300: return
    fig(c,n,x,y,p,1,S,ex,rot=rot or 0,hat=False if (n=='work' and b>46) else None,thick=1.15 if n=='work' else 1)
    if n=='money' and b<10:   # heavy money bag
        c.save(); c.translate(x-70,y-150+6*sin(t*20)); c.arc(0,0,48,0,2*pi); fs(c,(.75,.6,.35),5); txt(c,'$',0,16,46,INK); c.restore()
    if not (n=='luck' and b>22) and not (n=='money' and b>10.5) and not (n=='talent' and b>32.5): tag(c,n,x,y,b)
def madness(c,t,b):
    x=xr('madness',b); y=GY; p=run(t,4.2); rot=0; ex='happy' if (b%2)<1 else 'angry'
    for tb,w in PITS[:2]: y+=jump(b,pit_t('madness',tb,x),220)
    y+=jump(b,HURD+(620-x)/V/B,170)
    if 9.4<b<10.6 or 31.6<b<32.8: p=P(20,0,.5,.2,(110,-40),(100,-10),(60,0),(-60,0))   # lunge / grab
    if 45.4<b<46.6: p=P(20,0,.45,.1,(140,-80),(60,10),(60,0),(-60,0))                    # grabs the helmet
    if b>=55.4:   # jumps the canyon short and falls
        tj=55.4; u=(b-tj)*B; x=lp(480,ox(55,b)-40,cl(u/.5)); y=GY-260*sin(pi*cl(u/.5))*(u<.5)+(1500*(u-.5)**2 if u>.5 else 0); p=FLY if u>.4 else UP; ex='shock'; rot=max(0,u-.4)*6
    if y<H+300: fig(c,'madness',x,y,p,1,S*1.05,ex,rot=rot)
    return x,y
def effects(c,t,b):
    # money thrown back at Madness (no effect)
    for k in(5,6,7):
        u=(b-k)*B
        if 0<=u<.6:
            r=np.random.default_rng(k)
            for i in range(8): X=lp(xr('money',k)-60,xr('madness',k)+40,u/.6)+r.uniform(-40,40); Y=GY-200-r.uniform(0,120)-200*sin(pi*u/.6); c.save(); c.translate(X,Y); c.rotate(u*10+i); rr(c,-26,-14,52,28,5); fs(c,(.45,.9,.55),4); c.restore()
    # blood: catches + Talent + money splat stay on the ground and scroll away
    for b0,x0,s in((10,330,1.5),(32.2,400,1.8)):
        if b>=b0: splat(c,x0-V*(b-b0)*B,GY+6,(b-b0)*B,s,int(b0))
    if b>=32.2: ghost(c,ox(POLE,b,820)-40,GY-300,(b-32.4)*B,1.0)
    burst(c,ox(POLE,b,820)-30,GY-200,(b-POLE)*B,(1,.85,.3),1.2,3)
    burst(c,330,GY-220,(b-10)*B,COL['madness'],1.2,4); burst(c,400,GY-150,(b-32.2)*B,COL['madness'],1.3,5)
    if 46<=b<50:   # helmet flies off
        u=(b-46)*B; c.save(); c.translate(xr('work',46)+u*-500,GY-330-700*u+1600*u*u); c.rotate(-u*9); c.scale(S,S); helmet(c); c.restore()
    if b>=58.6:
        c.save(); x=xr('work',b); c.translate(x+8,lp(200,GY-300,cl((b-58.6)/.5)**2)+jump(b,b-((b-58.6)%2),0)); c.scale(S,S); crown(c); c.restore()
    if b>=57.5: splat(c,ox(55,b),H-60,(b-57.8)*B,1.2,7)
    if b>=66:   # Madness climbs out of a hole at the left edge: spiral eyes
        u=(b-66)*B; c.rectangle(150,GY-2,170,H); rgb(c,(.02,.01,.03)); c.fill()
        fig(c,'madness',235,GY+230-lp(0,190,out(cl(u/.6))),UP,1,S*1.05,'happy')
        c.rectangle(150,GY+60,170,H); rgb(c,(.02,.01,.03)); c.fill()
HITS=[(0,10),(10,26),(16,10),(22.4,14),(31,30),(32.2,24),(46,16),(55,10),(57.5,20)]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    a=sum(k*math.exp(-(b-h)*B*12) for h,k in HITS if b>=h); c.save(); c.translate(a*sin(t*97),a*cos(t*83)+4*sin(t*2*pi/B))
    Z=1.45; c.translate(540,1490); c.scale(Z,Z); c.translate(-540,-GY)
    world(c,t,b); effects(c,t,b)
    for n in('luck','money','work','talent'): runner(c,t,b,n)
    madness(c,t,b); tag(c,'madness',xr('madness',b),GY,b) if b<55 else None
    c.restore()
    # speed lines
    r=np.random.default_rng(int(t*10))
    for i in range(10): y=r.uniform(500,1300); x=r.uniform(0,W); c.move_to(x,y); c.line_to(x-180,y); rgb(c,(1,1,1),.12); c.set_line_width(3); c.stroke()
    if b<34:
        txt(c,'WHO OUTRUNS',540,180,108,ol=18); k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,330); c.scale(k,k); txt(c,'MADNESS?',0,0,160,COL['madness'],1,22); c.restore()
        lbl=[(10,'MONEY: CAUGHT',COL['money']),(15.6,'LUCKY!',COL['luck']),(22.4,'LUCK RAN OUT',COL['luck']),(28,'"TOO SLOW!"',COL['talent']),(31,'BONK.',(1,1,1)),(32.2,'TALENT: CAUGHT',COL['talent'])]
        for b0,s,col in lbl:
            if b0<=b<b0+2.6: pop(c,s,540,470,96,(b-b0)*B,col,14)
    elif b<55.8:
        d=max(1,round((xr('work',b)-xr('madness',b))/40))
        pop(c,'ONLY HARD WORK LEFT' if b<38 else ('HE LOST HIS HELMET' if 46<=b<50 else ('ONE MORE STEP' if b>=50 else f'{d} METERS')),540,250,120 if b<38 or b>=46 else 170,(b-(34 if b<38 else 46 if 46<=b<50 else 50 if b>=50 else 38))*B,COL['work'] if b<38 or b>=50 else (1,1,1))
    elif b<62: pop(c,'HARD WORK',540,200,120,(b-55.8)*B); pop(c,'100%',540,380,220,(b-56.4)*B,(1,.85,.1))
    elif b<66: pop(c,'HE NEVER',540,200,140,(b-62)*B); pop(c,'STOPPED.',540,360,170,(b-62.6)*B,COL['work'])
    elif b<71: pop(c,"HE'S STILL",540,200,140,(b-66.4)*B,COL['madness']); pop(c,'COMING...',540,360,170,(b-67)*B,COL['madness'])
    else: pop(c,'WHO WOULD YOU BE?',540,260,120,(b-71)*B,COL['talent'])
    if b>=72: pop(c,'FOLLOW FOR ROUND 2',540,1540,72,(b-72)*B,(1,1,1),14)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.4))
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
