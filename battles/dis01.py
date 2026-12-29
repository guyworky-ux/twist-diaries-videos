# DISCIPLINE NEVER JUMPED  (trait arena Short, 1080x1920, 128 BPM, cracked stone ring over a lava lake inside a volcano)
# NEW character: DISCIPLINE (steel grey, red headband) throws the SAME small jab every time; the bar counts it.
# Madness smashes Money through the floor, then stomps and cracks the ring with big jumps, then his mega jump lands on his own crack.
# Talent backflip-kicks Discipline to 3%, then jumps for the finisher: the whole cracked floor collapses.
# Only the tile Discipline never jumped on still stands. Ending: the lava rises and the volcano opens its eyes.
import v; from v import *
v.COL.update(discipline=(.70,.76,.86)); v.NAME.update(discipline='DISCIPLINE')
v.WHO=WHO=['money','discipline','madness','talent']; v.B=B=60/128; END=72
v.arena.__defaults__=(None,WHO); v.AX=AX=110; v.AW=AW=800
_fig=v.fig
BAND=(.85,.12,.15)
def fig2(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='discipline':   # red headband with two tails behind the head
        c.save(); c.translate(hx,hy); c.scale(s,s); rgb(c,BAND)
        c.rectangle(-50,-30,100,15); c.fill()
        t=x*.01+y*.003
        for i,(a,l) in enumerate(((-.25,70),(.15,62))):
            c.move_to(-d*44,-24); c.curve_to(-d*(60+l*.5),-28+a*30+6*sin(t+i),-d*(50+l),-10+a*60,-d*(48+l),-2+a*70)
            c.set_line_width(12); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
        c.restore()
    return hx,hy
v.fig=fig=fig2
P0=(25,25,25,25)
JAB=[1,3,5,9,12,15.5,27,30,33,36,38]          # the same move, every time
E1=[(0,'madness','money','p',(19,25,30,26),.8),(1,'discipline','money','p',(16,28,30,26),.45),(2,'talent','money','k',(10,28,33,29),.8),
    (3,'discipline','madness','p',(10,30,31,29),.45),(4,'money','discipline','p',(14,26,31,29),.7),(5,'discipline','money','p',(10,29,32,29),.45),
    (5.8,'madness','money','k',(5,29,36,30),.9)]
KO1=(7.5,'madness','money','u',(0,30,38,32),1.9)
E2=[(9,'discipline','madness','p',(0,32,36,32),.45),(11,'talent','madness','k',(0,28,38,34),.9),(12,'discipline','madness','p',(0,30,36,34),.45),
    (14.5,'talent','madness','k',(0,24,42,34),.9),(15.5,'discipline','madness','p',(0,26,40,34),.45)]
JUMP=[(10,(0,28,44,28)),(13.5,(0,24,46,30)),(17,(0,20,50,30))]   # Madness stomp landings
MEGA=(19,22.5)          # leaps off the top, comes down at 22.5 on his own crack
KO2=(0,35,0,65)
K3=[26,29,32,35]; K3P=[(0,20,0,80),(0,12,0,88),(0,6,0,94),(0,3,0,97)]
E3=[(k,'talent','discipline','k',q,1.0) for k,q in zip(K3,K3P)]
J3P={27:(0,21,0,79),30:(0,13,0,87),33:(0,7,0,93),36:(0,4,0,96),38:(0,4,0,96)}
E3+= [(k,'discipline','talent','p',q,.45) for k,q in J3P.items()]
E3.sort()
FRZ=(40,41.5); FIN=44   # freeze, Talent's finishing leap, landing + collapse at 44
END3=(0,100,0,0)
EV=E1+[KO1]+E2+E3
PEV=[(e[0],e[4]) for e in EV]+JUMP+[(MEGA[1]+1.6,KO2),(FIN,END3)]
def pcs2(t):
    p=np.array(P0,float)
    for b0,q in sorted(PEV,key=lambda z:z[0]):
        if t>=b0*B: q=np.array(q,float); p=p+(q-p)*cl(back((t-b0*B)/.22),0,1.06)
    p=np.maximum(p,0); return p*100/p.sum()
def colx(pc):
    x=AX; X={}
    for n,p in zip(WHO,pc): w=AW*p/100; X[n]=cl(x+w/2,AX+85,AX+AW-85); x+=w
    return X
XC={}
def xat(n,b):            # fighter x at beat b (cached)
    k=(n,b)
    if k not in XC: XC[k]=colx(pcs2(b*B-.001))[n]
    return XC[k]
# ---------- world
def sky(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.06,.01,.02); g.add_color_stop_rgb(.45,.22,.04,.03); g.add_color_stop_rgb(.7,.45,.10,.03); g.add_color_stop_rgb(1,.12,.02,.01); c.set_source(g); c.paint()
    # inner crater walls (dark rock silhouettes) left and right
    for sd in(-1,1):
        c.move_to(540+sd*600,0); r=np.random.default_rng(3+sd)
        for i in range(14): y=i*110; c.line_to(540+sd*(560-120*sin(i*.7)-r.uniform(0,60)-i*6),y)
        c.line_to(540+sd*700,H); c.line_to(540+sd*700,0); c.close_path(); rgb(c,(.05,.02,.03)); c.fill()
    # glow from below
    g=C.RadialGradient(540,1500,50,540,1500,1100); g.add_color_stop_rgba(0,1,.45,.05,.55); g.add_color_stop_rgba(1,1,.3,0,0); c.set_source(g); c.paint()
def embers(c,t,k=1):
    r=np.random.default_rng(7)
    for i in range(int(70*k)):
        x0=r.uniform(0,W); sp=r.uniform(120,320); y=H-((r.uniform(0,H)+t*sp)%(H+100)); x=x0+30*sin(t*1.5+i)
        a=.5+.5*sin(t*4+i); c.arc(x,y,r.uniform(2,5),0,2*pi); rgb(c,(1,.6+.3*a,.2),.35+.4*a); c.fill()
def lava(c,t,top=AB,b=0):
    g=C.LinearGradient(0,top,0,H); g.add_color_stop_rgb(0,1,.62,.12); g.add_color_stop_rgb(.25,.95,.30,.04); g.add_color_stop_rgb(1,.45,.06,.02); c.set_source(g)
    c.move_to(0,top)
    for x in range(0,W+40,40): c.line_to(x,top+8*sin(x*.02+t*2.2)+5*sin(x*.05-t*3))
    c.line_to(W,H); c.line_to(0,H); c.close_path(); c.fill()
    r=np.random.default_rng(4)
    for i in range(16):
        x=r.uniform(0,W); y=top+r.uniform(30,H-top); ph=(t*r.uniform(.3,.7)+r.random())%1
        c.save(); c.translate(x+20*sin(t+i),y); c.scale(1,.45); c.arc(0,0,20+50*ph,0,2*pi); rgb(c,(1,.85,.35),.35*(1-ph)); c.fill(); c.restore()
CR=[(KO1[0],None,'money',1.3)]+[(k,None,'madness',1.0+.15*i) for i,(k,_) in enumerate(JUMP)]+[(k,None,'talent',.7) for k in K3]
def crx(k,n):
    return xat(n,k)
def cracks(c,b):
    for i,(k,_,n,s) in enumerate(CR):
        u=(b-k)*B
        if u<0: continue
        x=crx(k,n); g=min(1,u/.15); r=np.random.default_rng(i+20)
        for j in range(5):
            a=r.uniform(-1,1); px,py=x,FL+6; c.move_to(px,py)
            for q in range(4): px+=(a*55+r.uniform(-25,25))*s*g; py+=r.uniform(10,30)*g; c.line_to(px,min(py,AB-4))
            rgb(c,(1,.5,.1),.85); c.set_line_width(9); c.stroke_preserve(); rgb(c,INK); c.set_line_width(4); c.stroke()
def hole(c,x,u,w=120):
    if u<0: return
    k=min(1,u/.12); r=np.random.default_rng(int(x))
    c.move_to(x-w*k,FL+2)
    for i in range(9): c.line_to(x-w*k+i*w*k/4,FL+2+r.uniform(-14,10)) if i<=8 else None
    c.line_to(x+w*k,AB); c.line_to(x-w*k,AB); c.close_path()
    g=C.LinearGradient(0,FL,0,AB); g.add_color_stop_rgb(0,.08,.02,.02); g.add_color_stop_rgb(1,1,.5,.1); c.set_source(g); c.fill()
def falldown(c,who,u,x,ex='shock',d=1):
    if not 0<=u<1.3: return
    y=FL-160*u+2300*u*u
    if y<AB+120: fig(c,who,x,y,FLY,d,S0,ex,rot=2.5*u*d)
def splash(c,x,u):
    if not 0<=u<.8: return
    r=np.random.default_rng(int(x)+5)
    for i in range(18):
        a=r.uniform(-pi,0); v_=r.uniform(300,800); c.arc(x+cos(a)*v_*u,AB+30+sin(a)*v_*u+1400*u*u,r.uniform(8,16)*(1-u/.8)+.5,0,2*pi); rgb(c,(1,.55+.3*(i%2),.1)); c.fill()
def tfall(n,b):          # beat at which a fighter's fall starts
    return {'money':KO1[0],'madness':MEGA[1],'talent':FIN}[n]
def collapse(c,b,t,xd):
    u=(b-FIN)*B
    if u<0: return
    # floor band gone except the pillar under Discipline
    g=C.LinearGradient(0,FL,0,AB); g.add_color_stop_rgb(0,.10,.02,.02); g.add_color_stop_rgb(1,1,.48,.08); c.set_source(g)
    c.rectangle(AX,FL-6,xd-95-AX,AB-FL+10); c.rectangle(xd+95,FL-6,AX+AW-xd-95,AB-FL+10); c.fill()
    rgb(c,(.30,.27,.30)); c.move_to(xd-95,FL-6); c.line_to(xd+95,FL-6); c.line_to(xd+80,AB+40); c.line_to(xd-82,AB+40); c.close_path(); c.fill_preserve(); rgb(c,INK); c.set_line_width(6); c.stroke()
    r=np.random.default_rng(9)
    for i in range(22):                # falling chunks
        x0=AX+r.uniform(0,AW)
        if abs(x0-xd)<100: continue
        w=r.uniform(40,90); y=FL+10+r.uniform(0,60)+r.uniform(900,1500)*u*u; c.save(); c.translate(x0,y); c.rotate(u*r.uniform(-6,6)); rr(c,-w/2,-w/3,w,w*.66,8); rgb(c,(.32,.28,.30)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); c.restore()
def bar(c,b):
    n=sum(1 for k in JAB if b>=k)+(1 if b>=51 else 0)
    rr(c,90,455,900,92,18); rgb(c,(1,1,1)); c.fill()
    last=max([k for k in JAB+[51] if b>=k] or [-9]); z=58*(1+.18*math.exp(-(b-last)*4))
    txt(c,f'DISCIPLINE: SAME MOVE x{n}',540,527,z,mix(COL['discipline'],INK,.45) if n else INK)
def jumpy(b):            # Madness stomp jump height (0 on the ground)
    for k,_ in JUMP:
        u=(b-(k-1.2))/1.2
        if 0<=u<1: return 330*sin(pi*u),u
    return 0,None
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<48:
        sky(c,t,b); lava(c,t); embers(c,t); c.save()
        shk=[(e[0]*B,(30 if e[5]>1.15 else 7)) for e in EV]+[(k*B,22) for k,_ in JUMP]+[(MEGA[1]*B,34),(FIN*B,44)]
        shake(c,t,shk)
        pc=pcs2(t); X=colx(pc)
        skip=[]
        jh,ju=jumpy(b)
        if ju is not None or MEGA[0]<=b: skip.append('madness')
        if 21.6<=b<23.4: skip.append('discipline')
        if FRZ[0]<=b: skip.append('talent')
        v.pcs=lambda ev,tt,p0:pc
        exo={}
        if b<KO1[0] and (b%2)<.6: exo['madness']='happy'
        if 28<b<39 and (b%3)<1: exo['talent']='happy'
        Xf,_=fight(c,EV,t,P0,skip=tuple(skip),gone={'money':KO1[0]},exo=exo)
        cracks(c,b)
        # Money falls through the floor
        if b>=KO1[0]:
            xm=xat('money',KO1[0]); hole(c,xm,(b-KO1[0])*B); falldown(c,'money',(b-KO1[0])*B,xm,'shock'); splash(c,xm,(b-KO1[0])*B-.85); coins(c,xm,FL-200,(b-KO1[0])*B,14,4,1)
        # Madness stomps
        if ju is not None:
            p=CROUCH if ju<.15 or ju>.85 else FLY; fig(c,'madness',X['madness'],FL-jh,p,-1,S0,'happy')
        for k,_ in JUMP:
            dust(c,xat('madness',k),FL,(b-k)*B)
        xmg=xat('madness',JUMP[-1][0])
        if MEGA[0]<=b<MEGA[1]:
            u=(b-MEGA[0])/(MEGA[1]-MEGA[0]); x0=xat('madness',MEGA[0])
            if u<.35: y=FL-sin(pi/2*u/.35)*1600; p=FLY
            elif u<.6: y=-300; p=FLY
            else: q=(u-.6)/.4; y=lp(-300,FL,q*q); p=FLY
            fig(c,'madness',lp(x0,xmg,sm(u)),y,p,-1,S0*1.15,'angry')
        if b>=MEGA[1]:
            hole(c,xmg,(b-MEGA[1])*B,140); falldown(c,'madness',(b-MEGA[1])*B,xmg,'shock',-1); splash(c,xmg,(b-MEGA[1])*B-.85)
            ghost(c,xmg,AB-40,(b-MEGA[1])*B-.9,1.2)
        # Discipline leans away from the mega landing, then stands still again
        if 21.6<=b<23.4:
            u=(b-21.6)/1.8; p=G.copy(); e=sin(pi*u); p[2]=-.5*e; xd=X['discipline']-30*e
            fig(c,'discipline',xd,FL,p,1,S0,'angry')
        # Talent: freeze, then the finishing leap
        xd=X['discipline']
        if FRZ[0]<=b<FIN:
            xt=xat('talent',FRZ[0])
            if b<FRZ[1]: fig(c,'talent',xt,FL,CROUCH,-1,S0,'happy')
            else:
                u=(b-FRZ[1])/(FIN-FRZ[1])
                y=FL-sin(pi*u)*1250 if u<.8 else lp(FL-sin(pi*.8)*1250,FL,((u-.8)/.2)**2)
                fig(c,'talent',lp(xt,xd+190,sm(u)),y,FLY if .1<u<.95 else CROUCH,-1,S0,'happy',rot=-2*pi*sm(cl((u-.1)/.6)))
        if b>=FIN:
            collapse(c,b,t,xd); xt2=xd+190
            falldown(c,'talent',(b-FIN)*B,xt2,'shock',-1); splash(c,xt2,(b-FIN)*B-.85)
        c.restore()
        if FRZ[0]<=b<FRZ[1]: rgb(c,INK,.45); c.paint()
        if FIN<=b<FIN+.3: rgb(c,(1,.8,.5),.8*(1-(b-FIN)/.3)); c.paint()
        # labels
        if b<KO1[0]:
            txt(c,'WHO GETS',540,190,110,ol=18); k=1+.06*math.exp(-(b%1)*5); c.save(); c.translate(540,370); c.scale(k,k); txt(c,'100%?',0,0,190,(1,.55,.15),1,24); c.restore()
        elif b<9.5: lab(c,'MONEY: OUT',(b-KO1[0])*B,320,170,COL['money'])
        elif b<MEGA[0]: lab(c,'MADNESS: '+str(round(pcs2(t)[2]))+'%',(b-9.5)*B,320,150,COL['madness'])
        elif b<MEGA[1]: lab(c,'MADNESS GOES BIG...',(b-MEGA[0])*B,320,130,COL['madness'])
        elif b<25: lab(c,'HE HIT HIS OWN CRACK',(b-MEGA[1])*B,320,110,COL['madness'])
        elif b<K3[-1]: lab(c,'TALENT: '+str(round(pcs2(t)[3]))+'%',(b-25)*B,320,150,COL['talent'])
        elif b<FRZ[0]: lab(c,'DISCIPLINE: 3%',(b-K3[-1])*B,320,150,(1,.3,.3))
        elif b<FIN: lab(c,'ONE LAST JUMP',(b-FRZ[0])*B,320,150,COL['talent'])
        else: lab(c,'THE FLOOR BROKE.',(b-FIN)*B,270,130,(1,.55,.15))
        bar(c,b)
        if b>=FIN+1.2: pop(c,"HE DIDN'T.",540,395,105,(b-FIN-1.2)*B,COL['discipline'])
    else:
        sky(c,t,b); top=AB if b<58 else lp(AB,FL+30,sm((b-58)/5)); lava(c,t,top); embers(c,t,1.3); v.arena(c,(0,100,0,0),t)
        collapse(c,FIN+9,t,540)
        if b>=58: lava(c,t,top)
        ex='happy' if b<58 else 'angry'
        if 50.5<=b<52: p=keys(PUN,(b-51)*B)
        else: p=bob(UP if b<56 else G,t,8)
        fig(c,'discipline',540,FL,p,1,S0*1.05,ex,cr=b>48.6)
        if b<48.6: u=(b-48)/.6; c.save(); c.translate(548,lp(300,FL-430,u*u)); crown(c); c.restore()
        if b<58:
            r=np.random.default_rng(2)
            for i in range(50):
                w=(b-48)*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[COL['discipline'],(1,1,1),(1,.55,.15)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
        bar(c,b)
        if b<53: lab(c,'DISCIPLINE',(b-48)*B,200,120,COL['discipline']); pop(c,'100%',540,370,200,(b-48.5)*B,(1,.85,.1))
        elif b<58: pop(c,'HE NEVER JUMPED.',540,240,120,(b-53)*B); pop(c,'SAME MOVE. EVERY DAY.',540,380,90,(b-54)*B,COL['discipline'])
        else:
            a=sm((b-58)/1.5); rgb(c,INK,.45*a); c.paint()
            if b>=60:                 # the volcano opens its eyes in the lava
                k=sm((b-60)/1.2)
                for ex_ in(-1,1):
                    c.save(); c.translate(540+ex_*300,top+80); c.scale(1.5,max(.05,k)*.8)
                    g=C.RadialGradient(0,0,10,0,0,150); g.add_color_stop_rgba(0,1,1,.7,1); g.add_color_stop_rgba(.5,1,.7,.1,.9); g.add_color_stop_rgba(1,1,.3,0,0); c.set_source(g); c.arc(0,0,150,0,2*pi); c.fill()
                    rgb(c,INK); c.arc(-ex_*10,0,28,0,2*pi); c.fill(); c.restore()
            if b>=61: pop(c,'THE VOLCANO WOKE UP',540,300,110,(b-61)*B,(1,.55,.15))
            if b>=66: pop(c,'FOLLOW FOR ROUND 2',540,790,72,(b-66)*B,(1,1,1),14)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.4))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ims=[cv2.resize(draw(float(x)*B),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=6
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    elif sys.argv[1]=='big': cv2.imwrite(sys.argv[2],draw(float(sys.argv[3])*B))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
