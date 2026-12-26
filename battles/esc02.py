# WHO ESCAPES FIRST? #1  PRISON  (stick-figure Short, 1080x1920, cut at 90 BPM for S0N6F0RMYD34TH - Ultra Slowed)
# 4 stacked cells: Money bribes the guard (double lock), Talent picks the lock (alarm), Luck gets a key from the sky (wrong key),
# Hard Work digs with a spoon. Day 99: the spoon breaks at 99%. Bare hands, ONE MORE punch -> through. Outside: "100 DAYS. ONE SPOON."
import v; from v import *
v.B=B=60/90; END=60
PH,PY,GAP=285,392,8; FLR=262; S=.69; ORD=['money','talent','madness','luck','work']; K=.8; CH=PH*K; ZZ=1.44
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
LV=dict(money=[(0,25),(2,34),(4,46),(6,58),(8,70),(10,82),(11.6,86),(12.2,6),(60,4)],
 talent=[(0,25),(3,33),(6,49),(9,64),(12,79),(15,92),(16.5,97),(17.2,0),(60,0)],
 luck=[(0,25),(5,12),(8,14),(12.4,90),(18,95),(21.6,96),(22.2,9),(60,7)],
 madness=[(0,25),(2,30),(4,38),(6,45),(8,52),(10,60),(12,66),(14,72),(16,79),(18,85),(20,90),(22,95),(23,100),(26,100),(26.6,0),(60,0)],
 work=[(0,25),(2,3),(6,5),(10,9),(14,14),(18,22),(22,31),(26,42),(28.4,99),(30.4,99),(31,99),(31.4,70),(33,78),(34,86),(35,93),(36,100),(60,100)])
lev=lambda n,b:I(b,LV[n])
DEF=[]
def bubble(c,*a,**k): DEF.append((a,k))
def bubble_(c,s,x,y,u,dur=1.6,z=40):
    if not 0<=u<dur: return
    c.save(); k=back(u/.16); c.translate(x,y); c.scale(k,k); c.select_font_face(FONT); c.set_font_size(z); w=c.text_extents(s)[2]+36
    rr(c,-w/2,-z*.85,w,z*1.45,16); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); txt(c,s,0,z*.32,z,INK); c.restore()
def hand(x,y,p,d): L=p[2]; return x+d*S*(p[0]+84*sin(L)+p[4]),y+S*(-100+p[1]-84*cos(L)+p[5])
def cell(c,n,t,b,alarm=0):
    k=COL[n]; g=C.LinearGradient(0,0,0,PH); g.add_color_stop_rgb(0,*mix(mix(k,(.5,.5,.55),.75),INK,.78)); g.add_color_stop_rgb(1,*mix(mix(k,(.5,.5,.55),.75),INK,.6)); c.set_source(g); c.paint()
    rgb(c,(0,0,0),.25); c.set_line_width(3)
    for j in range(5):
        y=j*55; c.move_to(0,y); c.line_to(W,y); c.stroke()
        for i in range(9): x=i*130+65*(j%2); c.move_to(x,y); c.line_to(x,y+55); c.stroke()
    rr(c,90,40,110,80,8); rgb(c,(.55,.7,.95)); c.fill()               # high window
    for i in range(4): c.rectangle(102+i*28,40,8,80); rgb(c,(.25,.27,.32)); c.fill()
    rgb(c,mix(k,INK,.55)); c.rectangle(0,FLR,W,PH); c.fill()
    rgb(c,(1,.1,.1),alarm*(.18+.18*sin(t*14))); c.paint()
def bars(c,op=0,t=0,col=(.62,.65,.72)):
    """cell door on the right: 7 bars; op 0..1 slides it open to the right"""
    x0=850+op*190
    for i in range(7): x=x0+i*30; c.rectangle(x-6,0,12,FLR); fs(c,col,4)
    c.rectangle(x0-10,96,200,14); fs(c,col,4); c.rectangle(x0-10,180,200,14); fs(c,col,4)
def lock(c,x,y,k=1,col=(1,.8,.2)):
    c.save(); c.translate(x,y); c.scale(k,k); c.arc(0,-22,16,pi,2*pi); rgb(c,INK); c.set_line_width(13); c.stroke_preserve(); rgb(c,(.75,.78,.85)); c.set_line_width(7); c.stroke()
    rr(c,-24,-24,48,40,8); fs(c,col,5); c.arc(0,-8,5,0,2*pi); rgb(c,INK); c.fill(); c.restore()
def tag(c,n,l):
    k=COL[n]; txt(c,NAME[n],24,52,44,k,1,10,0); rr(c,24,66,250,24,12); rgb(c,INK,.85); c.fill()
    q=cl(l/100); col=mix((1,.25,.25),(.3,1,.45),cl((l-20)/60))
    if q>.02: rr(c,27,69,244*q,18,9); rgb(c,col); c.fill()
    txt(c,f'{round(l)}%',288,92,36,col,1,8,0); txt(c,'ESCAPE CHANCE',24,116,22,(1,1,1),.8,0,0)
def cash(c,x,y,a,s=1):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); rr(c,-30,-16,60,32,5); fs(c,(.45,.9,.55),4); txt(c,'$',0,12,28,INK); c.restore()
def guard(c,u,take=1):
    """grey guard arm reaching in through the bars from the right"""
    x=lp(1120,930,sm(u)); c.set_line_cap(C.LINE_CAP_ROUND)
    for w,k in((40,INK),(28,(.35,.38,.5))): c.move_to(1150,150); c.line_to(x,150); rgb(c,k); c.set_line_width(w); c.stroke()
    c.arc(x,150,22,0,2*pi); fs(c,(.95,.8,.65),5)
def money(c,t,b,l):
    x=560
    if b<12: q=(b%2)/2; p=keys([(0,WIND),(.15,STR),(.4,G),(1,WIND)],q); ex='happy' if b>3 else 'angry'
    elif b<14: p=UP; ex='shock'
    else: p=bob(TIR,t); ex='sad'
    fig(c,'money',x,FLR,p,1,S,ex)
    for k in range(0,12,2):
        u=(b-k-.3)*1.4
        if 0<=u<1: cash(c,lp(x+70,930,u),lp(150,150,u)-70*sin(pi*u),u*9)
    if b<12.4: guard(c,cl((b%2)/.5) if b%2<1.2 else 1-cl((b%2-1.2)/.5))
    bars(c); lock(c,945,150)
    if b>=12: u=(b-12)*B; lock(c,lp(945,1005,1),lp(-80,215,cl(u/.25)**2),1.2,(.95,.25,.25)); burst(c,1005,215,u,(.95,.25,.25),.9,2)
    bubble(c,'TAKE MY MONEY!',x+40,48,(b-1)*B,2.2); bubble(c,'EASY. I PAY.',x+40,48,(b-6)*B,2.0); bubble(c,'DOUBLE LOCK?!',x+40,48,(b-12.4)*B,2.4)
def talent(c,t,b,l):
    if b<17: x=890; q=sin(t*9); p=P(16,30,.55,-.2,(80+6*q,-30),(70,-20+4*q),(30,0),(-50,0)); ex='happy' if b<15 else 'shock'
    elif b<18.5: x=890+(b-17)*40; p=keys(RE,(b-17)*B); ex='hurt'
    else: x=700; p=bob(SIT,t,3); ex='sad'
    op=.35*sm((b-15.4)/1.2)*(1-sm((b-16.9)/.3))
    bars(c,op); fig(c,'talent',x-op*60,FLR,p,1,S,ex)
    if b<17: c.save(); c.translate(948,150); c.rotate(.5+.3*sin(t*20)); rgb(c,(.85,.88,.95)); c.set_line_width(6); c.move_to(0,0); c.line_to(-40,10); c.stroke(); c.restore()
    if 17<b<23:   # alarm light + slam
        u=(b-17)*B; burst(c,960,140,u,(1,.2,.2),1.1,4)
    bubble(c,'TOO EASY.',560,50,(b-2)*B,2.0); bubble(c,'CLICK... CLICK...',560,50,(b-8)*B,2.0,36); bubble(c,'ALARM!!',560,50,(b-17)*B,2.0); bubble(c,'SO CLOSE...',560,50,(b-19.5)*B,2.2)

def madness(c,t,b,l):
    x=200
    q=(b%2)/2
    if b<23:
        p=keys([(0,P(-10,4,-.35,.2,(40,-30),(-30,-20),(30,0),(-30,0))),(.35,P(10,10,.6,.3,(60,40),(40,50),(40,0),(-40,0))),(.5,P(10,10,.6,.3,(60,40),(40,50),(40,0),(-40,0))),(1,P(-10,4,-.35,.2,(40,-30),(-30,-20),(30,0),(-30,0)))],q)
        fig(c,'madness',x,FLR,p,-1,S,'angry' if q<.6 else 'happy')
        n=int(b/2)   # cracks + blood on the wall, growing
        for k in range(min(n,11)):
            r=np.random.default_rng(k); a=r.uniform(-1.3,1.3); L=r.uniform(40,110)*(1+k*.12)
            c.move_to(18,112); c.line_to(18+abs(cos(a))*L*.5,112+sin(a)*L); rgb(c,INK); c.set_line_width(5); c.stroke()
        for k in range(min(n,11)):
            r=np.random.default_rng(50+k); c.arc(20+r.uniform(0,40),100+r.uniform(-30,40),r.uniform(6,13),0,2*pi); rgb(c,(.75,.03,.08)); c.fill()
            c.rectangle(18+r.uniform(0,40),110+r.uniform(-10,30),5,r.uniform(20,60)); c.fill()
        u=(b%2-.7)*B
        if 0<=u<.3: burst(c,30,112,u,(.85,.05,.1),.6,int(b))
    else:
        c.save(); c.translate(30,130); c.scale(.6,1); c.arc(0,0,120,0,2*pi); c.restore(); rgb(c,(.12,.14,.3)); c.fill()
        r=np.random.default_rng(3)
        for i in range(10):
            u=(b-23)*B; c.save(); c.translate(30-u*r.uniform(300,700),130+r.uniform(-80,80)+500*u*u); c.rotate(u*r.uniform(5,12)); c.rectangle(-22,-12,44,24); fs(c,(.55,.4,.35),4); c.restore()
        if b<23.4: fig(c,'madness',lp(200,-150,(b-23)/.4),FLR-60,FLY,-1,S,'happy',rot=.0001)
    bars(c); lock(c,945,150)
    bubble(c,'HAHAHA!',600,50,(b-1)*B,1.8); bubble(c,'BANG! BANG! BANG!',600,50,(b-7)*B,2.0,36); bubble(c,'LET ME OUUUT!',600,50,(b-14)*B,2.2)
def dice(c,x,y,a,s=1):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); rr(c,-24,-24,48,48,9); fs(c,(1,1,1),5)
    for q in((-11,-11),(11,11),(0,0)): c.arc(*q,5,0,2*pi); rgb(c,INK); c.fill()
    c.restore()
def key(c,x,y,a,s=1,broken=0):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); c.arc(-26,0,16,0,2*pi); rgb(c,INK); c.set_line_width(14); c.stroke_preserve(); rgb(c,(1,.82,.2)); c.set_line_width(7); c.stroke()
    L=46 if not broken else 18; c.rectangle(-10,-5,L,10); fs(c,(1,.82,.2),4)
    if not broken: c.rectangle(24,4,8,12); fs(c,(1,.82,.2),3)
    c.restore()
def luck(c,t,b,l):
    x=520 if b<14 else lp(520,840,sm((b-14)/2))
    if b<8: p=bob(BLK,t); ex='shock'
    elif b<12.4: p=keys([(0,THR if 'THR' in globals() else WIND),(.3,G)],(b-8)*B); ex='happy'
    elif b<16: p=bob(UP,t,10); ex='happy'
    elif b<22: q=sin(t*10); p=P(10,10,.3,0,(70,-46+6*q),(60,-40),(30,0),(-40,0)); ex='angry'
    else: p=bob(STAND,t); ex='shock' if b<24 else 'sad'
    bars(c); lock(c,945,150); fig(c,'luck',x,FLR,p,1,S,ex,roll=(1-out((b-8)/2))*14 if 8<b<10 else 0)
    if 8<=b<12:
        u=(b-8)/4; dice(c,lp(x+60,760,u),FLR-30-140*abs(sin(pi*u*3))*(1-u),u*20); dice(c,lp(x+80,820,u),FLR-30-110*abs(sin(pi*u*3+1))*(1-u),u*17)
    if b>=12: dice(c,760,FLR-30,0); dice(c,820,FLR-30,.3)
    if 10.4<b<16: u=cl((b-10.4)/2); key(c,145,lp(130,FLR-120,u*u),u*8,1.2)
    elif 16<=b<22: key(c,935,150,0,1.1)
    elif b>=22: u=(b-22)*B; key(c,935,150,0,1.1,1); key(c,lp(960,1000,cl(u)),lp(150,FLR,cl(u/.5)**2),u*9,1.1,1)
    if 10.4<b<13: burst(c,145,90,(b-10.4)*B,(1,.85,.3),.8,6)
    bubble(c,'ROLL THE DICE!',x+20,48,(b-3)*B,2.0); bubble(c,'A KEY?! LUCKY!',x+20,48,(b-12.6)*B,2.2); bubble(c,'WRONG KEY...',x-60,48,(b-22.3)*B,2.4)
def spoon(c,x,y,a,s=1,broken=0):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s)
    c.rectangle(0,-5,62 if not broken else 26,10); fs(c,(.85,.88,.95),4)
    if not broken: c.save(); c.translate(80,0); c.scale(1.5,1); c.arc(0,0,14,0,2*pi); c.restore(); fs(c,(.85,.88,.95),4)
    c.restore()
DIG=P(4,52,.85,-.3,(70,60),(40,66),(44,0),(-40,0)); DIG2=P(4,46,.75,-.2,(66,20),(36,56),(44,0),(-40,0))
def hole(c,x,w,dep=1):
    c.save(); c.translate(x,FLR+8); c.scale(1,.26*dep); c.arc(0,0,w,0,2*pi); c.restore(); rgb(c,INK); c.fill()
def work(c,t,b,l,zoom=False):
    x=430; bars(c); lock(c,945,150)
    w=lp(30,120,cl(l/90))
    if b<31.4: hole(c,x+90,w)
    if b<2: p=bob(STAND,t); ex='shock'
    elif b<31:
        q=(b%1); p=keys([(0,DIG2),(.35,DIG),(.6,DIG2),(1,DIG2)],q); ex='angry' if b<27 else 'tired'
    elif b<32.5: p=keys([(0,UP),(.3,STAND)],(b-31)*B); ex='shock'
    elif b<36: q=(b%1); p=keys([(0,UPW),(.25,P(-6,52,.75,-.2,(110,64),(30,40),(44,0),(-40,0))),(.55,UPW),(1,UPW)],q); ex='angry'
    else: p=UP; ex='happy'
    if b<36: fig(c,'work',x,FLR,p,1,S,ex,thick=1.15)
    hx,hy=hand(x,FLR,p,1)
    if 2<=b<31: spoon(c,hx,hy,1.0+.4*sin(pi*(b%1)))
    elif 31<=b<33: spoon(c,hx,hy,-.6,1,1); u=(b-31)*B; spoon(c,lp(hx+60,700,cl(u)),lp(hy,FLR-10,cl(u/.4)**2),u*12+1,1,1) if u<1.6 else None
    for k in range(3,31):
        u=(b-k-.35)*B
        if 0<=u<.4:
            for i in range(6): j=(i-2.5); c.arc(x+90+j*14+120*u*j/2.5,FLR-10-200*u+600*u*u,8,0,2*pi); rgb(c,(.6,.45,.3)); c.fill()
    for k in(33,34,35):
        u=(b-k-.25)*B
        if 0<=u<.5: burst(c,x+95,FLR,u,COL['work'],1.0+.3*(k-33),k)
        if b>k+.25:   # cracks grow
            r=np.random.default_rng(k)
            for i in range(5): a=r.uniform(-pi,0); c.move_to(x+95,FLR+2); c.line_to(x+95+cos(a)*90*(k-32),FLR+2+abs(sin(a))*8); rgb(c,INK); c.set_line_width(6); c.stroke()
    if b<20: bubble(c,'ONE SPOONFUL AT A TIME.',620,50,(b-2.5)*B,3.0,34)
    if 33<=b<36: bubble(c,['ONE','ONE MORE','ONE MORE!'][int(b-33)],680,60,(b%1)*B,.6,52)
DAY=lambda b:int(cl(I(b,[(0,1),(26,61),(28,99)]),1,99))
def scene_cells(c,t,b):
    a=(sum(k*math.exp(-(b-h)*B*12) for h,k in HITS if b>=h)); c.save(); c.translate(a*sin(t*97),a*cos(t*83))
    z=1+ZZ*sm((b-26.6)/1.4); cy=PY+4*(CH+GAP)+CH/2; c.translate(540*(1-z),cy*(1-z)+(1000-cy)*(z-1)/ZZ); c.scale(z,z)
    for i,n in enumerate(ORD):
        l=lev(n,b); c.save(); c.translate(108,PY+i*(CH+GAP)); c.scale(K,K); c.rectangle(0,0,W,PH); c.clip(); al=1 if (n=='talent' and 17<b<22) else 0
        cell(c,n,t,b,al); DEF.clear(); FN[n](c,t,b,l); [bubble_(c,*a_,**k_) for a_,k_ in DEF]; tag(c,n,l)
        if n=='work': txt(c,f'DAY {DAY(b)}',1040,250,54 if b<27 else 64,(1,1,1),1,10,1)
        fail={'money':12.2,'talent':17.2,'luck':22.2}.get(n)
        if fail and b>fail:
            rgb(c,INK,.45*sm((b-fail-1.4)/1.5)); c.paint(); c.save(); c.translate(720,150); c.rotate(-.12); pop(c,'FAILED',0,0,100,(b-fail)*B,(1,.25,.25),14); c.restore()
        c.restore(); c.rectangle(108,PY+i*(CH+GAP),W*K,CH); rgb(c,(1,1,1) if not (fail and b>fail) else (.8,.2,.2)); c.set_line_width(7); c.stroke()
    c.restore()
    if z>1.01:
        g=C.LinearGradient(0,0,0,730); q_=(z-1)/ZZ; [g.add_color_stop_rgba(o,*INK,k*q_) for o,k in((0,.97),(.88,.95),(1,0))]; c.rectangle(0,0,W,730); c.set_source(g); c.fill()
        l=lev('work',b); x0,y0=140,1340; q_=sm((q_-.6)/.4); txt(c,'HARD WORK: ESCAPE CHANCE',540,y0-20,46,(1,1,1),q_,10); rr(c,x0,y0,800,56,28); rgb(c,INK,q_); c.fill()
        col=mix((1,.25,.25),(.3,1,.45),cl((l-20)/60)); rr(c,x0+6,y0+6,788*cl(l/100),44,22); rgb(c,col,q_); c.fill(); txt(c,f'{round(l)}%',540,y0+150,110,col,q_,14)
        g=C.LinearGradient(0,1480,0,H); [g.add_color_stop_rgba(o,*INK,k*q_) for o,k in((0,0),(.25,.92),(1,.96))]; c.rectangle(0,1480,W,H-1480); c.set_source(g); c.fill()
def wall(c,t,b):
    g=C.LinearGradient(0,0,0,1300); g.add_color_stop_rgb(0,.98,.6,.32); g.add_color_stop_rgb(1,1,.85,.55); c.set_source(g); c.paint()
    c.save(); c.translate(860,420); c.rotate(t*.2)
    for i in range(16): a=i*pi/8; c.move_to(0,0); c.arc(0,0,1400,a,a+.12); c.close_path(); rgb(c,(1,1,.9),.18); c.fill()
    c.restore(); c.arc(860,420,95,0,2*pi); rgb(c,(1,.95,.6)); c.fill()
    rgb(c,(.45,.45,.52)); c.rectangle(0,620,620,700); c.fill(); rgb(c,(.32,.32,.4)); c.set_line_width(4)
    for j in range(10):
        y=620+j*70; c.move_to(0,y); c.line_to(620,y); c.stroke()
        for i in range(6): x=i*120+60*(j%2); c.move_to(x,y); c.line_to(x,y+70); c.stroke()
    rgb(c,(.55,.55,.62)); c.rectangle(0,596,640,30); c.fill()
    # 3 windows with the other three behind bars
    for k,(n,wy) in enumerate((('money',700),('talent',880),('luck',1060))):
        rr(c,150,wy,300,140,14); rgb(c,(.12,.12,.18)); c.fill()
        c.save(); rr(c,150,wy,300,140,14); c.clip(); fig(c,n,300,wy+250,bob(UP if b<52 else STAND,t+k*.2,6),1,.62,'shock' if b<52 else 'sad'); c.restore()
        for i in range(6): c.rectangle(170+i*52,wy,10,140); fs(c,(.62,.65,.72),3)
    g=C.LinearGradient(0,1300,0,H); g.add_color_stop_rgb(0,.45,.62,.3); g.add_color_stop_rgb(.3,.18,.3,.14); c.set_source(g); c.rectangle(0,1300,W,H); c.fill()
def scene_out(c,t,b):
    wall(c,t,b); x=800
    splat(c,560,1318,5,1.3,4); fig(c,'madness',560,1330,P(0,0,-1.45,0,(60,-10),(-50,10),(40,0),(-40,0)),1,.6,'dead',rot=-1.45)
    c.save(); c.translate(x,1312); c.scale(1,.25); c.arc(0,0,110,0,2*pi); c.restore(); rgb(c,INK); c.fill()
    u=(b-37)*B
    if u<.6: fig(c,'work',x,lp(1560,1312,out(u/.6)),UP,1,1.0,'angry',thick=1.15)
    else: fig(c,'work',x,1312,bob(UP if b<44 else P(0,0,0,0,(54,-90),(-20,70),(28,0),(-28,0)),t,10),-1 if b>=44 else 1,1.0,'happy',thick=1.15,cr=b>42.6)
    if b>=44:   # broken spoon raised high
        hx,hy=x-1.0*(54),1312-1.0*(100+84-(-90))+0; spoon(c,x-62,1312-262,-1.6,1.3,1)
    if 42<b<42.6: u2=(b-42)/.6; c.save(); c.translate(x+4,lp(400,1312-292,u2*u2)); crown(c); c.restore()
    dust(c,x,1312,u-.6); burst(c,x,1230,u-.55,COL['work'],1.6,9)
    r=np.random.default_rng(2)
    for i in range(50):
        w=(b-38)*B
        if w<0: break
        c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,.85,.1),(1,.4,.15),(1,1,1)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()

def scene_fall(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.06,.07,.2); g.add_color_stop_rgb(1,.2,.16,.3); c.set_source(g); c.paint()
    r=np.random.default_rng(8)
    for i in range(50): c.arc(r.uniform(0,W),r.uniform(0,900),r.uniform(1.5,3.5),0,2*pi); rgb(c,(1,1,1),.6); c.fill()
    c.arc(880,260,70,0,2*pi); rgb(c,(1,.97,.85)); c.fill()
    rgb(c,(.3,.3,.38)); c.rectangle(380,380,420,1160); c.fill(); rgb(c,(.22,.22,.3)); c.set_line_width(4)
    for j in range(17):
        y=380+j*68; c.move_to(380,y); c.line_to(800,y); c.stroke()
    for j in range(5):   # barred windows, one per floor shown
        rr(c,520,470+j*210,140,90,8); rgb(c,(.95,.85,.4),.85); c.fill()
        for i in range(4): c.rectangle(535+i*34,470+j*210,8,90); rgb(c,(.2,.2,.25)); c.fill()
    c.save(); c.translate(380,560); c.scale(.5,1); c.arc(0,0,90,0,2*pi); c.restore(); rgb(c,(.06,.07,.2)); c.fill()   # the hole he made
    rgb(c,(.15,.22,.12)); c.rectangle(0,1540,W,H); c.fill()
    txt(c,'FLOOR 10',590,450,40,(1,1,1),.8,8)
    u=(b-23.4)*B; fy=lp(560,1530,cl(u/1.55)**2); fx=lp(360,250,cl(u/1.55))
    if u<1.55: fig(c,'madness',fx,fy,FLY,-1,1.0,'happy' if u<.9 else 'shock',rot=u*9)
    else:
        splat(c,250,1545,u-1.55,2.2,4); fig(c,'madness',250,1560,P(0,0,-1.45,0,(60,-10),(-50,10),(40,0),(-40,0)),1,1.0,'dead',rot=-1.45); ghost(c,250,1380,u-1.8,1.2)
    for i in range(9):
        q=u*r.uniform(.8,1.1); c.save(); c.translate(360-q*r.uniform(80,250),lp(560,1530,cl(q/1.5)**2)); c.rotate(q*7+i); c.rectangle(-20,-11,40,22); fs(c,(.55,.4,.35),4); c.restore()
    if u<1.55: pop(c,'FIRST OUT!',540,250,190,u-.05,COL['madness'])
    else: pop(c,'WRONG WAY.',540,250,200,u-1.6,(1,1,1))
FN=dict(money=money,talent=talent,madness=madness,luck=luck,work=work)
HITS=[(0,14),(23,30),(12.2,18),(17.2,22),(22.2,18),(31.2,20),(33.25,10),(34.25,16),(35.25,22),(36,40)]+[(k+.35,2.5) for k in range(3,26)]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if 23.4<=b<26.6: scene_fall(c,t,b)
    elif b<36.6:
        bg(c,t,(.08,.08,.16) if b<26 else (.04,.04,.08)); scene_cells(c,t,b)
        if 23.4<=b<26.6: pass
        elif b<26.6:
            txt(c,'WHO ESCAPES',540,180,112,ol=18); k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,330); c.scale(k,k); txt(c,'THE PRISON?',0,0,150,(1,.55,.15),1,22); c.restore()
        elif b<31: pop(c,'DAY 99.',540,250,190,(b-27.2)*B); pop(c,'99%...',540,420,150,(b-28.5)*B,COL['work'])
        elif b<33: pop(c,'THE SPOON BROKE.',540,280,140,(b-31.2)*B,(1,.3,.3))
        elif b<36: pop(c,'BARE HANDS.',540,280,170,(b-33)*B,COL['work'])
        if b>=35.9: u=(b-35.9)*B; rgb(c,(1,1,1),cl(u/.2)); c.paint()
    else:
        scene_out(c,t,b); u=(b-36.6)*B
        if u<.25: rgb(c,(1,1,1),1-u/.25); c.paint()
        if b<41: pop(c,'ESCAPED!',540,250,200,(b-37.3)*B,COL['work'])
        elif b<46: pop(c,'HARD WORK',540,190,120,(b-41)*B); pop(c,'100%',540,370,220,(b-41.5)*B,(1,.85,.1))
        elif b<51: pop(c,'100 DAYS.',540,200,150,(b-46)*B); pop(c,'ONE SPOON.',540,370,150,(b-47.5)*B,COL['work'])
        elif b<55: pop(c,'MADNESS WAS FAST.',540,220,120,(b-51)*B); pop(c,'HE WAS FIRST.',540,380,120,(b-52.5)*B,COL['work'])
        else: pop(c,'WHO ESCAPES NEXT?',540,250,130,(b-55)*B,COL['talent'])
        if b>=55.5: pop(c,'FOLLOW FOR ROUND 2',540,1560,72,(b-55.5)*B,(1,1,1),14)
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
