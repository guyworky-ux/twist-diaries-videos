# PATIENCE NEVER THREW A PUNCH  (trait arena Short, 1080x1920, 128 BPM, rooftop in a thunderstorm)
# New characters: PATIENCE (teal, sits with closed eyes the whole fight) and CONFIDENCE (royal blue, sunglasses, showboats).
# Madness and Confidence wipe out Money; Madness rushes Patience, she leans aside, he runs off the roof.
# Confidence pushes her to 3% with three swings she dodges, then charges full speed: she opens her eyes for the first time,
# ONE punch, Confidence flies off. Persistent bar counts Patience's punches: 0 ... 1. Ending: lightning shows a new challenger.
import v; from v import *
v.COL.update(patience=(.25,.85,.78),confidence=(.22,.45,1)); v.NAME.update(patience='PATIENCE',confidence='CONFIDENCE')
v.WHO=WHO=['confidence','money','madness','patience']; v.B=B=60/128; END=72
v.arena.__defaults__=(None,WHO); v.AX=AX=110; v.AW=AW=800
_fig=v.fig
def fig2(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='confidence' and ex!='dead':   # sunglasses
        c.save(); c.translate(hx+8*s*d,hy-4*s); c.scale(s*d,s); rgb(c,INK)
        for e in(-1,1): rr(c,e*19-15,-11,30,20,7); c.fill()
        c.rectangle(-6,-6,12,5); c.fill(); rgb(c,(1,1,1),.8); c.rectangle(-28,-8,6,4); c.fill(); c.restore()
    return hx,hy
v.fig=fig=fig2
def hits(b0,b1,pairs,a,bb,kinds='ppkpup',pw=.7):
    n=len(pairs); ev=[]
    for i,(x,y) in enumerate(pairs):
        u=(i+1)/n; q=[lp(p,q_,1-(1-u)**1.6) for p,q_ in zip(a,bb)]; ev.append((lp(b0,b1,i/max(1,n-1)),x,y,kinds[i%len(kinds)],tuple(q),pw+.5*(i==n-1)))
    return ev
MISS=.0001
P0=(26,24,26,24)
R1=(36,6,40,18); R1b=(40,0,42,18)
E1=hits(0,6,[('madness','money'),('confidence','money'),('money','madness'),('madness','money'),('confidence','money'),('madness','money')],P0,R1,'pkppku')
KO1=(7.5,'confidence','money','u',R1b,1.9)
D1=(10,'madness','patience','p',(40,0,46,14),MISS)                       # first swing at Patience: she leans, eyes closed
R2=(30,0,56,14)
E2=hits(13,18,[('confidence','madness'),('madness','confidence'),('madness','confidence'),('confidence','madness'),('madness','confidence')],(40,0,46,14),R2,'pkpkp')
RUSH=(21,23.4)        # Madness charges Patience; she leans away at 23, he runs off the roof
KO2b=(64,0,0,36)
D=[30,33,36]; DP=[(80,0,0,20),(90,0,0,10),(97,0,0,3)]
E3=[(k,'confidence','patience','pkp'[i],q,MISS) for i,(k,q) in enumerate(zip(D,DP))]
CH=(42.6,44.6)        # freeze + charge; punch lands at 44.6
KO3=(44.6,'patience','confidence','p',(0,0,0,100),2.6)
EV=E1+[KO1,D1]+E2+E3+[KO3]
PEV=[(e[0],e[4]) for e in EV]+[(RUSH[1],KO2b)]
GONE={'money':KO1[0],'madness':RUSH[1],'confidence':KO3[0]}
def pcs2(t):
    p=np.array(P0,float)
    for b0,q in sorted(PEV):
        if t>=b0*B: q=np.array(q,float); p=p+(q-p)*cl(back((t-b0*B)/.22),0,1.06)
    p=np.maximum(p,0); return p*100/p.sum()
def colx(pc):
    x=AX; X={}
    for n,p in zip(WHO,pc): w=AW*p/100; X[n]=cl(x+w/2,AX+85,AX+AW-85); x+=w
    return X
def sky(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.02,.03,.08); g.add_color_stop_rgb(.55,.07,.10,.20); g.add_color_stop_rgb(1,.01,.01,.03); c.set_source(g); c.paint()
    r=np.random.default_rng(5); x=0
    while x<W:   # skyline
        w=r.uniform(70,150); h=r.uniform(120,380); rgb(c,(.04,.05,.11)); c.rectangle(x,AT-h+60,w,h+200); c.fill()
        for i in range(int(w//28)):
            for j in range(int(h//40)):
                if r.random()<.25: rgb(c,(1,.85,.45),.35+.2*sin(t*2+i+j)); c.rectangle(x+8+i*28,AT-h+80+j*40,12,16); c.fill()
        x+=w+6
def flash(b):     # lightning brightness at beat b
    return max([math.exp(-(b-k)*6) for k in LT if b>=k]+[0])
LT=[0.2,7.5,23.4,36.2,44.6,58,64.5]
def bolt(c,x,b,b0,seed):
    u=b-b0
    if not 0<=u<.5: return
    r=np.random.default_rng(seed); px,py=x,0; c.move_to(px,py)
    while py<AT-40: px+=r.uniform(-60,60); py+=r.uniform(40,90); c.line_to(px,py)
    c.set_line_join(C.LINE_JOIN_MITER); rgb(c,(.7,.85,1),.5*(1-u*2)); c.set_line_width(22); c.stroke_preserve(); rgb(c,(1,1,1),1-u*2); c.set_line_width(6); c.stroke()
def rain(c,t,a=1):
    r=np.random.default_rng(9); c.set_line_width(3)
    for i in range(140):
        x0=r.uniform(-200,W); y0=r.uniform(0,H); sp=r.uniform(1800,2600); y=(y0+t*sp)%(H+200)-100; x=x0+(y+100)*.18
        rgb(c,(.7,.8,1),.22*a); c.move_to(x,y); c.line_to(x+10,y+48); c.stroke()
def bar(c,b):
    n=1 if b>=KO3[0] else 0
    rr(c,90,455,900,92,18); rgb(c,(1,1,1)); c.fill()
    s=f"PATIENCE'S PUNCHES: {n}"; z=60 if n==0 else 60*(1+.25*math.exp(-(b-KO3[0])*3))
    txt(c,s,540,527,z,COL['patience'] if n else INK)
def patience(c,x,b,t):
    """sits cross-legged, eyes closed; leans away from swings; stands for the one punch"""
    p=SIT.copy(); p[2]=0; p[3]=0; p[4:6]=(30,40); p[6:8]=(-26,42); dx=0; ex='sleep'
    p[1]+=4*sin(2*pi*t/(4*B))   # breathing
    for k,dd in ((D1[0],1),(23.0,1),(D[0],1),(D[1],-1),(D[2],1)):
        u=(b-k)*B
        if -.15<u<.45: e=sm((u+.15)/.15) if u<0 else 1-sm((u-.15)/.3); p[2]=-.55*e*dd; dx=40*e*dd*.4
    if b>=CH[1]-.35:
        u=(b-(CH[1]-.35))*B; ex='angry' if b<56 else 'happy'
        if b<CH[1]+2: p=keys([(0,SIT),(.12,CROUCH),(.33,STR),(.6,STR),(1.0,G)],u)
        else: p=bob(G,t)
    return fig(c,'patience',x+dx,FL,p,-1,S0*.9,ex)
def aura(c,x,b,t):
    k=.5+.5*sin(t*3); c.save(); c.translate(x,FL-150)
    for i in range(3): c.arc(0,0,150+i*26+10*k,0,2*pi); rgb(c,COL['patience'],.10-.03*i); c.set_line_width(10); c.stroke()
    c.restore()
XK={}
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<48:
        sky(c,t,b); bolt(c,[300,800,170,650,880,0,0][[i for i,k in enumerate(LT) if b>=k][-1] if b>=LT[0] else 0],b,max([k for k in LT if k<=b] or [-9]),int(b))
        rain(c,t); c.save()
        shake(c,t,[(e[0]*B,(30 if e[5]>1.15 else (0 if e[5]<.01 else 8))) for e in EV]+[(RUSH[1]*B,20)])
        pc=pcs2(t); X=colx(pc)
        skip=['patience']
        if RUSH[0]<=b: skip.append('madness')
        if CH[0]<=b: skip.append('confidence')
        sub=[e for e in EV if e is not KO3]
        # draw fighters via fight() but with our percentages: temporarily patch pcs
        v.pcs=lambda ev,tt,p0:pc
        exo={}
        if 25<b<29.5: exo['confidence']='happy'
        if b<KO1[0] and (b%2)<.6: exo['madness']='happy'
        Xf,_=fight(c,sub,t,P0,skip=tuple(skip),gone=GONE,exo=exo)
        if b>=KO1[0]:
            if 'money' not in XK: XK['money']=colx(pcs2(KO1[0]*B-.01))['money']
            flyout(c,'money',t-KO1[0]*B,XK['money'],-1); coins(c,XK['money'],FL-300,t-KO1[0]*B,22,4,-1)
        xp=X['patience']
        aura(c,xp,b,t)
        if RUSH[0]<=b<RUSH[1]+3:        # Madness charges, misses, runs off the roof edge
            x0=colx(pcs2(RUSH[0]*B))['madness']; u=(b-RUSH[0])/(RUSH[1]-RUSH[0])
            if b<RUSH[1]: fig(c,'madness',lp(x0,xp+40,u*u),FL,run(t,3.4),1,S0,'angry')
            else: flyout(c,'madness',t-RUSH[1]*B,xp+40,1,ex='shock')
        if CH[0]<=b<CH[1]+3:            # Confidence: freeze, then full-speed charge
            x0=colx(pcs2(CH[0]*B))['confidence']
            if b<43.2: fig(c,'confidence',x0,FL,CROUCH,1,S0,'angry')
            elif b<CH[1]: u=(b-43.2)/(CH[1]-43.2); fig(c,'confidence',lp(x0,xp-150,u*u),FL,run(t,3.6),1,S0,'angry')
            else: flyout(c,'confidence',t-CH[1]*B,xp-150,-1,ex='dead'); burst(c,xp-150,FL-260,t-CH[1]*B,COL['patience'],2.6,7)
        if 'xp' not in XK and b>=CH[1]: XK['xp']=xp
        patience(c,XK.get('xp',xp),b,t)
        c.restore()
        a=flash(b)
        if a>.02: rgb(c,(.85,.9,1),.45*a); c.paint()
        if b<KO1[0]:
            txt(c,'WHO GETS',540,190,110,ol=18); k=1+.06*math.exp(-(b%1)*5); c.save(); c.translate(540,370); c.scale(k,k); txt(c,'100%?',0,0,190,COL['patience'],1,24); c.restore()
        elif b<10: lab(c,'MONEY: OUT',(b-KO1[0])*B,320,170,COL['money'])
        elif b<13: lab(c,"SHE DIDN'T EVEN LOOK",(b-10)*B,320,120,COL['patience'])
        elif b<21: lab(c,'MADNESS: '+str(round(pcs2(t)[2]))+'%',(b-13)*B,320,150,COL['madness'])
        elif b<RUSH[1]: lab(c,'MADNESS RUSHES...',(b-21)*B,320,140,COL['madness'])
        elif b<27: lab(c,'MADNESS: OUT',(b-RUSH[1])*B,320,170,COL['madness'])
        elif b<30: lab(c,'"TOO EASY."',(b-27)*B,320,170,COL['confidence'])
        elif b<CH[0]:
            n=sum(1 for k in D if b>=k); lab(c,['','20%','10%','3%'][n],(b-D[n-1])*B,320,240,(1,1,1) if n<3 else (1,.3,.3))
        elif b<CH[1]-.4: pass
        elif b<CH[1]: lab(c,'NOW.',(b-(CH[1]-.4))*B,320,240,COL['patience'])
        else: lab(c,'CONFIDENCE: OUT',(b-CH[1])*B,320,150,COL['confidence'])
        bar(c,b)
        if 42.6<=b<43.2: rgb(c,INK,.4); c.paint()
        if CH[1]<=b<CH[1]+.25: rgb(c,(1,1,1),.8*(1-(b-CH[1])/.25)); c.paint()
    else:
        sky(c,t,b); rain(c,t,max(0,1-(b-48)/6)); v.arena(c,(0,0,0,100),t)
        fig(c,'patience',540,FL,bob(UP,t,10),1,S0*1.1,'happy',cr=b>48.6)
        if b<48.6: u=(b-48)/.6; c.save(); c.translate(548,lp(300,FL-430,u*u)); crown(c); c.restore()
        r=np.random.default_rng(2)
        for i in range(50):
            w=(b-48)*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[COL['patience'],(1,1,1),(1,.85,.1)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
        bar(c,b)
        if b<53: lab(c,'PATIENCE',(b-48)*B,200,120,COL['patience']); pop(c,'100%',540,370,200,(b-48.5)*B,(1,.85,.1))
        elif b<58: pop(c,'ONE PUNCH.',540,220,140,(b-53)*B); pop(c,'THE RIGHT ONE.',540,370,120,(b-54)*B,COL['patience'])
        else:
            a=sm((b-58)/1.2); rgb(c,INK,.7*a); c.paint(); bolt(c,820,b,58,3); bolt(c,760,b,64.5,8)
            f=flash(b)
            if f>.02: rgb(c,(.85,.9,1),.5*f); c.paint()
            # silhouette of a new challenger, only visible in the lightning
            k=max(f,.12 if b>58.5 else 0); c.save(); c.translate(860,FL); c.scale(1.6,1.6)
            rgb(c,(0,0,0),1); c.set_line_width(26); c.set_line_cap(C.LINE_CAP_ROUND)
            for a0,a1 in(((0,-100),(0,-190)),((0,-100),(-30,0)),((0,-100),(30,0)),((0,-180),(-50,-120)),((0,-180),(55,-125))): c.move_to(*a0); c.line_to(*a1); c.stroke()
            c.arc(0,-235,48,0,2*pi); c.fill()
            for e in(-1,1): c.arc(e*16,-238,7,0,2*pi); rgb(c,(1,.15,.15),min(1,.4+k)); c.fill()
            c.restore()
            if b>=59: pop(c,'WHO IS THAT?',540,300,150,(b-59)*B)
            if b>=66: pop(c,'FOLLOW FOR ROUND 2',540,1440,72,(b-66)*B,(1,1,1),14)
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
