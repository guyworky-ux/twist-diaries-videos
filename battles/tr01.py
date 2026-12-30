# SHE NEVER STOOD UP  (trait arena Short, 1080x1920, 128 BPM, fight on the roof of a speeding train at golden hour)
# NEW character: LAZINESS (tan, striped nightcap, pillow) lies flat asleep the whole video; the bar counts how long.
# Low steel gantries sweep over the roof: beam 1 takes Money (too busy with his cash bag), Confidence limbos under it.
# Beam 2 catches Luck mid-air in his flying kick. Confidence kicks sleeping Laziness to 3%... then the TUNNEL comes,
# lower than any limbo. Only the one lying flat is still on the roof. Ending: the bridge ahead is out (round 2).
import v; from v import *
v.COL.update(laziness=(.86,.66,.46),confidence=(.22,.45,1)); v.NAME.update(laziness='LAZINESS',confidence='CONFIDENCE')
v.WHO=WHO=['laziness','money','luck','confidence']; v.B=B=60/128; END=72
v.AX=AX=110; v.AW=AW=800
_fig=v.fig
CAP=(.25,.35,.85)
def fig2(c,who,x,y,p,d=1,s=S0,ex='angry',**k):
    hx,hy=_fig(c,who,x,y,p,d,s,ex,**k)
    if who=='confidence' and ex!='dead':   # sunglasses
        c.save(); c.translate(hx+8*s*d,hy-4*s); c.scale(s*d,s); rgb(c,INK)
        for e in(-1,1): rr(c,e*19-15,-11,30,20,7); c.fill()
        c.rectangle(-6,-6,12,5); c.fill(); rgb(c,(1,1,1),.8); c.rectangle(-28,-8,6,4); c.fill(); c.restore()
    return hx,hy
v.fig=fig=fig2
def arena2(c,pc,t,flash=None,who=None):
    who=WHO; c.save(); rr(c,AX,AT,AW,FL-AT,34); c.clip(); x=AX; xs=[]
    for n,p in zip(who,pc):
        w=AW*p/100; k=COL[n]
        if w>.5:
            g=C.LinearGradient(0,AT,0,FL); g.add_color_stop_rgba(0,*mix(k,INK,.7),.62); g.add_color_stop_rgba(1,*mix(k,INK,.35),.42)
            c.rectangle(x,AT,w+1,FL-AT); c.set_source(g); c.fill()
            z=min(120,w*.36)
            if z>17: txt(c,f'{round(p)}%',x+w/2,AT+42+z,z,mix(k,(1,1,1),.35),1,10)
            z=min(50,w*.18)
            if z>15: txt(c,NAME[n],x+w/2,AT+42+min(120,w*.36)+20+z,z,(1,1,1),1,8)
        xs.append((x,x+w)); x+=w
    for a,b in xs[1:]:
        if AX+3<a<AX+AW-3: c.rectangle(a-4,AT,8,FL-AT); rgb(c,(1,1,1),.8); c.fill()
    c.restore(); rr(c,AX,AT,AW,FL-AT,34); rgb(c,(1,1,1),.9); c.set_line_width(8); c.stroke(); return xs
v.arena=arena2
P0=(14,30,28,28)
E1=[(0,'luck','money','p',(14,26,30,30),.8),(1,'confidence','luck','p',(14,27,26,33),.7),(2,'money','confidence','p',(14,30,27,29),.8),
    (3,'luck','laziness','k',(10,30,30,30),.9),(4.5,'confidence','money','k',(10,25,30,35),.9),(5.5,'luck','money','p',(10,21,33,36),.9)]
KO1=7.5                              # beam 1 hits Money
E2=[(9.5,'luck','confidence','p',(10,0,46,44),.8),(10.5,'confidence','luck','k',(10,0,42,48),.9),(12,'confidence','laziness','k',(6,0,44,50),.9),
    (13.5,'luck','confidence','k',(6,0,49,45),.9),(15,'confidence','luck','p',(6,0,44,50),.8),(16.5,'luck','confidence','p',(6,0,47,47),.9)]
LEAP=(18.6,20.4); KO2=20.4           # Luck's flying kick, beam 2 catches him in the air
K3=[25,28,31,34]; K3P=[(4,0,0,96),(3,0,0,97),(3,0,0,97),(3,0,0,97)]
E3=[(k,'confidence','laziness','kpkp'[i],(14-3*i,0,0,86+3*i) if i<3 else (3,0,0,97),1.0) for i,k in enumerate(K3)]
FRZ=(39,40.5); KO3=43                # freeze, Confidence limbos, the tunnel hits him at 43
DARK=(43,46.5)
EV=E1+E2+E3
PEV=[(e[0],e[4]) for e in EV]+[(KO1+.3,(10,0,40,50)),(KO2+.3,(6,0,0,94)),(KO3+.3,(100,0,0,0))]
def pcs2(t):
    p=np.array(P0,float)
    for b0,q in sorted(PEV,key=lambda z:z[0]):
        if t>=b0*B: q=np.array(q,float); p=p+(q-p)*cl(back((t-b0*B)/.22),0,1.06)
    p=np.maximum(p,0); return p*100/p.sum()
def colx(pc):
    x=AX; X={}
    for n,p in zip(WHO,pc): w=AW*p/100; X[n]=cl(x+w/2,AX+95,AX+AW-85); x+=w
    return X
XC={}
def xat(n,b):
    k=(n,round(b,3))
    if k not in XC: XC[k]=colx(pcs2(b*B-.001))[n]
    return XC[k]
# ---------- world (the train moves right, so the world streams to the left)
SPD=1500    # px/s of the near scenery
def sky(c,t,b):
    g=C.LinearGradient(0,0,0,1400); g.add_color_stop_rgb(0,.22,.12,.38); g.add_color_stop_rgb(.45,.95,.45,.30); g.add_color_stop_rgb(.8,1,.78,.42); c.set_source(g); c.paint()
    c.arc(760,960,150,0,2*pi); rgb(c,(1,.93,.7),.9); c.fill()
    g=C.RadialGradient(760,960,100,760,960,600); g.add_color_stop_rgba(0,1,.85,.5,.5); g.add_color_stop_rgba(1,1,.6,.3,0); c.set_source(g); c.paint()
    for layer,(col,sp,hgt,base,seed) in enumerate((((.55,.25,.38),60,260,1080,1),((.40,.16,.30),180,200,1170,2),((.25,.10,.20),520,130,1240,3))):
        r=np.random.default_rng(seed); pts=r.uniform(.3,1,40); off=(t*sp)%300
        c.move_to(-300-off,1500)
        for i in range(12):
            x=-300-off+i*150; h=hgt*pts[(i+int(t*sp//300)*2)%40]
            if layer==0: c.line_to(x+20,base-h); c.line_to(x+130,base-h)   # mesas
            else: c.line_to(x+75,base-h)
        c.line_to(W+300,1500); c.close_path(); rgb(c,col); c.fill()
def poles(c,t):
    off=(t*SPD*1.4)%700
    for i in range(4):
        x=W+200-off-i*700+700
        rgb(c,(.16,.07,.12)); c.rectangle(x,500,26,1100); c.fill(); c.rectangle(x-70,560,166,16); c.fill()
    for y in(568,600): c.move_to(0,y); c.line_to(W,y+30); rgb(c,(.16,.07,.12),.6); c.set_line_width(3); c.stroke()
def train(c,t,b):
    # roof band, car body with windows, gap to the next car, wheels, rails, sleepers streaming
    rgb(c,(.55,.12,.12)); c.rectangle(0,FL,W,40); c.fill(); rgb(c,(.75,.2,.18)); c.rectangle(0,FL,W,10); c.fill()
    rgb(c,(.42,.08,.10)); c.rectangle(0,FL+40,W,400); c.fill()
    for i in range(6):
        x=40+i*180; rr(c,x,FL+90,120,110,14); rgb(c,(1,.82,.5)); c.fill_preserve(); rgb(c,INK); c.set_line_width(6); c.stroke()
    rgb(c,(.95,.75,.2)); c.rectangle(0,FL+250,W,14); c.fill()
    for x in(160,330,750,920):
        a=t*30; c.save(); c.translate(x,FL+470); c.rotate(a); c.arc(0,0,62,0,2*pi); rgb(c,(.12,.12,.14)); c.fill(); rgb(c,(.6,.6,.62)); c.set_line_width(8)
        c.move_to(-50,0); c.line_to(50,0); c.move_to(0,-50); c.line_to(0,50); c.stroke(); c.restore()
    rgb(c,(.30,.20,.16)); c.rectangle(0,FL+532,W,200); c.fill()
    off=(t*SPD*2)%120
    for i in range(11): x=W-off-i*120+120; rgb(c,(.18,.11,.08)); c.rectangle(x,FL+540,60,40); c.fill()
    rgb(c,(.75,.75,.8)); c.rectangle(0,FL+528,W,14); c.fill()
    # speed lines
    r=np.random.default_rng(5)
    for i in range(14):
        y=r.uniform(450,FL-20); L=r.uniform(120,320); x=W-((t*2600+r.uniform(0,2000))%(W+600))
        rgb(c,(1,1,1),.18); c.set_line_width(4); c.move_to(x,y); c.line_to(x+L,y); c.stroke()
# ---------- gantries: a steel beam on two posts, sweeping right->left at GS px/s
GS=2600
def bx(b,hit_b,hit_x): return hit_x+(hit_b-b)*B*GS
BEAMS=[]   # (hit beat, hit x, beam y top, beam y bottom)
def beam(c,x,ytop,ybot,label=None):
    if x<-250 or x>W+250: return
    rgb(c,(.20,.20,.24)); c.rectangle(x-28,ytop-500,56,ybot-ytop+500); c.fill()
    g=C.LinearGradient(0,ytop,0,ybot); g.add_color_stop_rgb(0,.55,.55,.6); g.add_color_stop_rgb(1,.25,.25,.3); c.set_source(g)
    c.rectangle(x-60,ytop,120,ybot-ytop); c.fill_preserve(); rgb(c,INK); c.set_line_width(6); c.stroke()
    for k in range(int((ybot-ytop)//40)):
        y=ytop+k*40+8; rgb(c,(1,.8,.1) if k%2==0 else INK); c.move_to(x-60,y); c.line_to(x+60,y+28); c.line_to(x+60,y+40); c.line_to(x-60,y+12); c.close_path(); c.fill()
def tunnel(c,x):
    # portal: rock face with a very low arch; everything right of x is inside (dark)
    if x>W+50: return
    c.save(); c.rectangle(x,0,W-x+10,H); c.clip()
    rgb(c,(.05,.03,.05)); c.paint()
    c.restore()
    if x>-300:
        rgb(c,(.30,.18,.16)); c.rectangle(x-90,0,180,FL-110); c.fill()
        r=np.random.default_rng(8)
        for i in range(18): y=i*65; rr(c,x-90+r.uniform(-10,10),y,180,60,10); rgb(c,(.38+r.uniform(0,.08),.24,.2)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke()
        rgb(c,(.95,.75,.2)); c.rectangle(x-90,FL-150,180,40); c.fill(); txt(c,'LOW',x,FL-117,34,INK)
def bar(c,b):
    s=min(b,DARK[1]+40)*B
    rr(c,90,435,900,80,18); rgb(c,(1,1,1)); c.fill()
    txt(c,f'LAZINESS ASLEEP FOR {s:4.1f}s',540,500,54,mix(COL['laziness'],INK,.5))
def zzz(c,x,y,t):
    for i in range(3):
        u=(t*.9+i/3)%1; txt(c,'Z',x+40*u+20*i,y-140*u,30+30*u,(1,1,1),1-u,6)
LIMBO=P(-14,66,-1.18,.35,(36,-30),(-46,-6),(78,0),(-6,0))
LOW=P(-20,96,-1.42,.4,(30,-36),(-50,-8),(92,0),(-2,0))
def lazyx(b):
    x=330
    for k,dx in((3,30),(12,30),(25,40),(28,30),(31,25),(34,15)):
        x-=dx*cl(out((b-k)*B/.35))
    return x
def lazy(c,x,t,ex='sleep',crown_=False):
    s=S0; br=4*sin(t*2.4)
    hx,hy=x+122*s,FL-48*s
    rr(c,hx-30*s,FL-36*s,96*s,36*s,14); fs(c,(.95,.95,1),5)                     # pillow
    _fig(c,'laziness',x,FL+72*s,P(0,0,0,0,(40,-4+br),(-22,12),(36,0),(-36,0)),1,s,ex,rot=pi/2)
    capon(c,hx,hy,s*.9,pi/2)
    if crown_: c.save(); c.translate(hx-8*s,hy-40*s); c.rotate(.2); crown(c); c.restore()
    return hx,hy
def capon(c,hx,hy,s=S0,ang=0):
    c.save(); c.translate(hx,hy); c.rotate(ang); c.scale(s,s)
    c.move_to(-46,-14); c.curve_to(-30,-70,30,-90,80,-60); c.line_to(46,-14); c.close_path(); rgb(c,CAP); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke()
    for k in range(3): c.move_to(-30+k*24,-22-k*14); c.line_to(-10+k*24,-30-k*14); rgb(c,(1,1,1)); c.set_line_width(8); c.stroke()
    c.arc(84,-58,13,0,2*pi); fs(c,(1,1,1),4); c.restore()
def carend(c):
    rgb(c,(.12,.08,.10)); c.rectangle(0,FL,34,500); c.fill(); rgb(c,(.3,.3,.32)); c.rectangle(0,FL+300,40,24); c.fill()
B1=dict(hb=KO1,y0=FL-340,y1=FL-205)          # beam 1 (chest high)
B2=dict(hb=KO2,y0=FL-640,y1=FL-345)          # beam 2 (head high and up)
def bxat(bm,b):
    hx=xat('money',KO1) if bm is B1 else xat('luck',LEAP[0])+120
    return hx+(bm['hb']-b)*B*GS
def passb(bm,x):
    hx=bxat(bm,bm['hb']); return bm['hb']-(x-hx)/(B*GS)
def tunx(b):
    return xat('confidence',34)+(KO3-b)*B*GS*.8
def mountain(c,b):            # the tunnel mountain grows on the horizon from beat 34
    if b<33 or b>=KO3+1: return
    k=sm((b-33)/9); x=W+380-k*520; s=.4+1.2*k
    c.save(); c.translate(x,1290); c.scale(s,s)
    c.move_to(-500,0); c.curve_to(-380,-520,-80,-760,120,-760); c.curve_to(360,-760,520,-400,700,0); c.close_path(); rgb(c,(.20,.09,.14)); c.fill()
    c.restore()
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<48:
        sky(c,t,b); mountain(c,b); poles(c,t); c.save()
        shk=[(e[0]*B,(30 if e[5]>1.15 else 8)) for e in EV]+[(KO1*B,30),(KO2*B,30),(KO3*B,44)]
        shake(c,t,shk)
        pc=pcs2(t)
        skip=['laziness']
        if KO1-1.2<=b: skip.append('money')
        pl=passb(B1,xat('luck',KO1)); pc1=passb(B1,xat('confidence',KO1)); pc2=passb(B2,xat('confidence',KO2))
        if pl-1.1<=b<pl+.9 or LEAP[0]<=b: skip.append('luck')
        lim=[(pc1-1,pc1+1),(pc2-1,pc2+1)]
        if any(a<=b<z for a,z in lim) or b>=FRZ[0]: skip.append('confidence')
        v.pcs=lambda ev,tt,p0:pc
        exo={}
        if 28<b<38 and (b%3)<1.4: exo['confidence']='happy'
        Xf,_=fight(c,EV,t,P0,skip=tuple(skip),gone={'money':KO1,'luck':KO2,'confidence':KO3})
        train(c,t,b); carend(c)
        xl=lazyx(b); hx,hy=lazy(c,xl,t,'hurt' if any(0<=(b-e[0])*B<.25 for e in EV if e[2]=='laziness') else 'sleep')
        if b<DARK[0]: zzz(c,hx+30,hy-70,t)
        # Money counts his cash, back to the beam
        xm=xat('money',KO1)
        if KO1-1.2<=b<KO1:
            fig(c,'money',xm,FL,bob(HEAD,t,4),1,S0,'happy')
            r=np.random.default_rng(1)
            for i in range(5): c.save(); c.translate(xm+30+i*14,FL-505-i*6); c.rotate(-.5+i*.25); rr(c,-30,-16,60,32,4); fs(c,(.6,.95,.6),3); c.restore()
        if b>=KO1:
            u=(b-KO1)*B; flyout(c,'money',u,xm,-1,'shock'); coins(c,xm,FL-300,u,16,2,-1)
        # Luck: jumps beam 1, then the flying kick into beam 2
        xlk=xat('luck',KO1)
        if pl-1.1<=b<pl+.9:
            u=(b-(pl-1.1))/2; y=FL-sin(pi*u)*430; fig(c,'luck',xlk,y,FLY if .1<u<.9 else CROUCH,-1,S0,'happy')
        if LEAP[0]<=b<KO2:
            u=(b-LEAP[0])/(KO2-LEAP[0]); x0=xat('luck',LEAP[0]); y=FL-out(u)*470
            fig(c,'luck',x0+u*170,y,CROUCH if u<.15 else KK,1,S0,'angry')
        if b>=KO2:
            u=(b-KO2)*B; x0=xat('luck',LEAP[0])+170
            if u<1: fig(c,'luck',x0-1500*u,FL-470-500*u+1300*u*u,FLY,1,S0,'shock',rot=9*u)
            burst(c,x0+40,FL-560,u,(1,1,1),1.6,3)
        # Confidence limbos
        for a,z in lim:
            if a<=b<z:
                u=(b-a)/(z-a); p=G+(LIMBO-G)*sin(pi*u); fig(c,'confidence',xat('confidence',a),FL,p,-1,S0,'happy')
        # beams
        for bm in(B1,B2):
            beam(c,bxat(bm,b),bm['y0'],bm['y1'])
        if b>=KO1-.4: burst(c,xm+30,FL-270,(b-KO1)*B,(1,1,1),1.7,5)
        # final: freeze, limbo, tunnel
        xc=xat('confidence',34)
        if FRZ[0]<=b<KO3:
            if b<FRZ[1]: fig(c,'confidence',xc,FL,bob(UP,t,6),-1,S0,'happy')
            else:
                u=(b-FRZ[1])/(KO3-FRZ[1]); p=G+(LIMBO-G)*sm(u/.5); fig(c,'confidence',xc,FL,p,-1,S0,'happy')
        if b>=KO3-2: tunnel(c,tunx(b))
        if b>=KO3:
            u=(b-KO3)*B
            if u<1: fig(c,'confidence',xc-1600*u,FL-200-500*u+1300*u*u,FLY,-1,S0,'shock',rot=8*u)
            burst(c,xc+20,FL-170,u,(1,1,1),2,7)
        if b>=DARK[0]+.5 and b<DARK[1]:                # inside: lights streak, Laziness snores in the dark
            for i in range(4):
                x=W-((t*2200+i*400)%(W+400)); rgb(c,(1,.85,.4),.85); rr(c,x,700,110,26,12); c.fill()
            lazy(c,xl,t,'sleep'); zzz(c,lazyx(b)+122*S0+30,FL-118,t)
        c.restore()
        if FRZ[0]<=b<FRZ[1]: rgb(c,INK,.45); c.paint()
        if DARK[1]<=b<DARK[1]+.5: rgb(c,(1,.95,.8),.9*(1-(b-DARK[1])/.5)); c.paint()
        # labels
        if b<KO1: 
            txt(c,'WHO GETS',540,190,110,ol=18); k=1+.06*math.exp(-(b%1)*5); c.save(); c.translate(540,360); c.scale(k,k); txt(c,'100%?',0,0,180,(1,.6,.3),1,24); c.restore()
        elif b<11: lab(c,'MONEY: OUT',(b-KO1)*B,310,160,COL['money'])
        elif b<LEAP[0]: lab(c,'LUCK: '+str(round(pc[2]))+'%',(b-11)*B,310,150,COL['luck'])
        elif b<KO2: lab(c,'LUCK GOES FOR IT...',(b-LEAP[0])*B,310,120,COL['luck'])
        elif b<24: lab(c,'WRONG TIME TO JUMP',(b-KO2)*B,310,110,COL['luck'])
        elif b<35: lab(c,'CONFIDENCE: '+str(round(pc[3]))+'%',(b-24)*B,310,120,COL['confidence'])
        elif b<FRZ[0]: lab(c,'LAZINESS: 3%',(b-35)*B,310,150,(1,.35,.3))
        elif b<KO3: lab(c,'TUNNEL.',(b-FRZ[0])*B,310,170,(1,.6,.3))
        elif b<DARK[1]: lab(c,'...',(b-KO3)*B,310,170,(1,1,1))
        else: lab(c,'WHO IS STILL ON?',(b-DARK[1])*B,310,120,(1,1,1))
        bar(c,b)
    else:
        sky(c,t,b); poles(c,t)
        bridge=b>=58
        if bridge:             # the bridge ahead is out: broken truss on the right
            k=sm((b-58)/4); x=W+100-k*560; c.save(); c.translate(x,1230); c.scale(1.5,1.5)
            rgb(c,(.10,.04,.07)); c.set_line_width(16)
            for i in range(5): c.move_to(i*90,0); c.line_to(i*90+45,-120); c.line_to(i*90+90,0); c.stroke()
            c.move_to(0,0); c.line_to(420,0); c.stroke(); c.move_to(420,0); c.line_to(470,90); c.stroke(); c.restore()
        arena2(c,(100,0,0,0),t); train(c,t,b); carend(c)
        ex='happy' if b<60 else 'shock'
        hx,hy=lazy(c,lazyx(b),t,'sleep' if b<60 else 'shock',crown_=b>=48.6)
        if b<48.6: u=(b-48)/.6; c.save(); c.translate(hx,lp(300,hy-90,u*u)); crown(c); c.restore()
        if b<60: zzz(c,hx+30,hy-70,t)
        if b<58:
            r=np.random.default_rng(2)
            for i in range(50):
                w=(b-48)*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[COL['laziness'],(1,1,1),CAP][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
        bar(c,b)
        if b<53: lab(c,'LAZINESS',(b-48)*B,190,120,COL['laziness']); pop(c,'100%',540,350,190,(b-48.5)*B,(1,.85,.1))
        elif b<58: pop(c,'SHE NEVER STOOD UP.',540,220,110,(b-53)*B); pop(c,'SOMETIMES YOU JUST LIE LOW.',540,355,80,(b-54)*B,COL['laziness'])
        else:
            a=sm((b-58)/1.5); rgb(c,INK,.35*a); c.paint()
            if b>=60: pop(c,'...THE BRIDGE IS OUT',540,300,105,(b-60)*B,(1,.55,.3))
            if b>=66: pop(c,'FOLLOW FOR ROUND 2',540,780,72,(b-66)*B,(1,1,1),14)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.35))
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
