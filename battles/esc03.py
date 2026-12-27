# WHO ESCAPES FIRST? #2  POLAR BEAR CAVE  (stick-figure Short, 1080x1920, cut at 130 BPM for S0N6F0RMYD34TH - Original)
# ONE big cave (not stacked cells): a polar bear sleeps across the way to the exit.
# Money bribes it with cash (eats it, swats him into the wall), Talent backflips onto its belly (bounces into the icicles),
# Luck rolls a six, sprints, slips on the ice into the bear's sleepy hug. Hard Work only moves while the bear snores.
# At 99% in front of its nose: a drip, an eye opens, sniff... AH... CHOO! The sneeze blasts him out of the cave. Outside: a second bear wakes.
import v; from v import *
v.B=B=60/130; END=86
FLW=1330; FG=1405; SF=1.06
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
# --- Hard Work: steps only on the snore exhale (2nd half of every 4-beat breath)
def hw_prog(b):
    if b<2: return 0
    n=0.
    for k in range(13):
        a=4*k+2
        if b>=a+2: n+=1
        elif b>=a: n+=sm((b-a)/2)
    return n/13
def hw_x(b):
    if b<61: return 120+hw_prog(b)*680
    return 800
def hw_moving(b): return 2<=b<54 and (b%4)>=2
LV=dict(money=[(0,25),(3,72),(4,74),(5,0),(99,0)],talent=[(0,25),(8,30),(11,82),(12.2,0),(99,0)],
        luck=[(0,25),(16,26),(18,86),(21,90),(23,0),(99,0)])
lev=lambda n,b:I(b,LV[n]) if n!='work' else (3+96*hw_prog(b) if b<61 else 99 if b<63 else 100)
def breath(b): return .5-.5*math.cos(2*pi*(b%4)/4)   # 0 exhaled .. 1 inhaled
# ---------------- world
def cave(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.02,.03,.08); g.add_color_stop_rgb(.45,.06,.12,.22); g.add_color_stop_rgb(1,.02,.04,.09); c.set_source(g); c.rectangle(-2000,-2000,5000,6000); c.fill()
    # exit light (right)
    gl=C.RadialGradient(1040,FLW-150,20,1040,FLW-150,520); gl.add_color_stop_rgba(0,1,.97,.85,.85); gl.add_color_stop_rgba(1,1,.97,.85,0); c.set_source(gl); c.rectangle(-500,0,2500,H); c.fill()
    c.move_to(930,FLW); c.curve_to(930,FLW-380,1110,FLW-380,1110,FLW); c.close_path(); rgb(c,(1,.98,.9)); c.fill()
    # ice walls / ceiling with icicles
    c.move_to(-600,430); r=np.random.default_rng(3)
    for i in range(30): x=-600+i*80; c.line_to(x+40,500+r.uniform(-30,30)); c.line_to(x+80,440)
    c.line_to(1800,-400); c.line_to(-600,-400); c.close_path(); rgb(c,(.12,.2,.32)); c.fill_preserve(); rgb(c,(.55,.8,1),.5); c.set_line_width(5); c.stroke()
    for i in range(16):
        x=-40+i*75+r.uniform(-15,15); h=r.uniform(60,150)
        c.move_to(x-18,470); c.line_to(x,470+h); c.line_to(x+18,470); c.close_path(); rgb(c,(.75,.92,1),.85); c.fill()
    c.move_to(-600,560); c.curve_to(60,600,20,1100,90,FLW); c.line_to(-600,FLW); c.close_path(); rgb(c,(.1,.17,.28)); c.fill()
    # floor: ice
    g=C.LinearGradient(0,FLW,0,H); g.add_color_stop_rgb(0,.62,.82,.95); g.add_color_stop_rgb(.25,.3,.48,.66); g.add_color_stop_rgb(1,.05,.08,.14); c.set_source(g); c.rectangle(-600,FLW,2400,1200); c.fill()
    for i in range(7): c.move_to(-200+i*190,FLW+60+(i%3)*40); c.line_to(-60+i*190,FLW+50+(i%3)*40); rgb(c,(1,1,1),.4); c.set_line_width(5); c.stroke()
    # drifting snow specks in the exit light
    for i in range(40):
        x=(r.uniform(0,1300)+t*40*r.uniform(.5,1.5))%1300-100; y=(r.uniform(450,1500)+t*90*r.uniform(.5,1))%1100+430
        c.arc(x,y,r.uniform(2,5),0,2*pi); rgb(c,(1,1,1),.5); c.fill()
def bear(c,t,b,eye=0,mouth=0,squash=0,inhale=0,hug=0,swat=0,head=(0,0),sniff=0):
    br=breath(b); bx,by=470,FLW-150; INKc=INK; wh=(.95,.97,1)
    c.save()
    # back legs + body
    for x in(250,330): c.save(); c.translate(x,FLW-30); c.scale(1.3,.7); c.arc(0,0,60,0,2*pi); c.restore(); fs(c,mix(wh,(.6,.7,.85),.25),7)
    c.save(); c.translate(bx,by+squash*30); c.scale(1,(1+.06*br+.25*inhale)*(1-.25*squash)); c.arc(0,0,1,0,0); c.restore()
    c.save(); c.translate(bx,by+squash*30); c.scale(290,(150*(1+.06*br+.22*inhale))*(1-.28*squash)); c.arc(0,0,1,0,2*pi); c.restore(); fs(c,wh,8)
    c.save(); c.translate(bx-40,by+20); c.scale(170,70); c.arc(0,0,1,pi*1.1,pi*1.9); c.restore(); rgb(c,(.7,.8,.92)); c.set_line_width(5); c.stroke()
    # head
    hx,hy=740+head[0],FLW-175-inhale*55+head[1]; c.save(); c.translate(hx,hy); c.rotate(-.25*inhale+.08*sniff)
    for ex_ in(-55,40): c.arc(ex_,-80,30,0,2*pi); fs(c,wh,7); c.arc(ex_,-80,14,0,2*pi); rgb(c,(.75,.8,.9)); c.fill()
    c.arc(0,0,108,0,2*pi); fs(c,wh,8)
    c.save(); c.translate(85,25); c.scale(1.4,1); c.arc(0,0,48,0,2*pi); c.restore(); fs(c,(.98,.98,1),7)
    c.save(); c.translate(140+8*sniff*math.sin(t*40),5); c.scale(1.3,1); c.arc(0,0,20,0,2*pi); c.restore(); rgb(c,INKc); c.fill()
    if mouth>0: c.save(); c.translate(105,62); c.scale(1.3,1); c.arc(0,0,30*mouth,0,2*pi); c.restore(); fs(c,(.75,.15,.25),6)
    else: c.move_to(95,55); c.curve_to(110,68,125,68,135,52); rgb(c,INKc); c.set_line_width(6); c.stroke()
    c.set_line_cap(C.LINE_CAP_ROUND)
    for e in(-1,1):
        x=20+e*30
        if eye<=0: c.arc(x,-20,14,.15*pi,.85*pi); rgb(c,INKc); c.set_line_width(7); c.stroke()
        else:
            c.save(); c.translate(x,-22); c.scale(1,1.2); c.arc(0,0,10+12*eye,0,2*pi); c.restore(); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INKc); c.set_line_width(5); c.stroke()
            c.arc(x+5,-20,6+6*eye,0,2*pi); rgb(c,INKc); c.fill()
    if hug>0: c.arc(20,30,10,0,2*pi); rgb(c,(1,.5,.6),.6); c.fill(); c.arc(-30,30,10,0,2*pi); c.fill()
    c.restore()
    # front paw: resting / swat / hug
    if swat>0:
        a=lp(.1,-2.6,swat); px,py=600,FLW-120
        c.save(); c.translate(px,py); c.rotate(a); rr(c,-40,-40,330,80,40); fs(c,wh,7); c.arc(300,0,52,0,2*pi); fs(c,wh,7); c.restore()
    elif hug>0:
        for k,(x,y) in enumerate(((610,FLW-200),(640,FLW-60))): c.save(); c.translate(x,y); c.rotate(.5-k*.9); rr(c,-30,-38,250*hug+30,76,38); fs(c,wh,7); c.restore()
    else:
        c.save(); c.translate(690,FLW-25); c.scale(1.5,.75); c.arc(0,0,55,0,2*pi); c.restore(); fs(c,wh,7)
    c.restore()
    if eye<=0 and hug<=0 and (b%4)>=2 and b<54:   # ZZZ on the exhale
        u=((b%4)-2)/2
        for i in range(3):
            w=u-i*.2
            if 0<w<1: txt(c,'Z',hx+120+w*90+i*30,hy-120-w*170-i*20,40+i*14,(.8,.9,1),1-w,8)
    return hx,hy
def cash(c,x,y,a,s=1):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); rr(c,-32,-17,64,34,5); fs(c,(.45,.9,.55),4); txt(c,'$',0,12,28,INK); c.restore()
def dice(c,x,y,a,s=1,six=True):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); rr(c,-30,-30,60,60,12); fs(c,(1,1,1),5)
    for q in ([(-14,-15),(14,-15),(-14,0),(14,0),(-14,15),(14,15)] if six else [(0,0)]): c.arc(*q,5.5,0,2*pi); rgb(c,INK); c.fill()
    c.restore()
def tag(c,n,x,y,l,dead=False):
    """minimal: name + % over the head"""
    col=COL[n]; txt(c,f'{round(l)}%',x,y,62,col if not dead else (.6,.6,.65),1,12)
def failed(c,x,y,u,s='FAILED'):
    if u<0: return
    k=lp(2.6,1,out(u/.12)); c.save(); c.translate(x,y); c.rotate(-.15); c.scale(k,k); txt(c,s,0,20,74,(1,.2,.25),cl(u/.05),12); c.restore()
def splat_star(c,x,y,u):
    if 0<=u<.5:
        R=90*(.5+u*2); c.save(); c.translate(x,y)
        for i in range(14): a=i*pi/7; q=R*(1 if i%2==0 else .5); c.line_to(q*cos(a),q*sin(a))
        c.close_path(); rgb(c,(1,1,1),1-u/.5); c.fill(); c.restore()
# ---------------- inside scene
def inside(c,t,b):
    cave(c,t,b)
    # bear state
    eye=1 if 4<=b<7 else 0
    if 55<=b<61: eye=1
    mouth=0
    for k in(1,2,3): mouth=max(mouth,math.exp(-((b-k)/.18)**2)*1 if b<4 else 0)
    if 4<=b<5: mouth=.6
    sw_=0 if b<4.5 else sm((b-4.5)/.35) if b<5.2 else 1-sm((b-5.2)/.8) if b<6 else 0
    squash=math.exp(-((b-11)/.25)**2)
    hug=0 if b<22.6 else sm((b-22.6)/.5)
    inhale=0; head=(0,0); sniff=0
    if 57<=b<59: sniff=1; head=(lp(0,45,sm((b-57)/.6)),lp(0,40,sm((b-57)/.6)))
    if 59<=b<61: inhale=sm((b-59)/2); head=(45-30*inhale,40)
    if 61<=b<62: head=(lp(15,90,out((b-61)/.2)),40); mouth=1
    if b>=62: head=(lp(90,0,sm((b-62)/1.5)),lp(40,0,sm((b-62)/1.5)))
    if 53.6<=b<55: sniff=.4
    # characters behind the bear: Talent stuck in the ceiling
    tb=b-11
    if 8<=b:
        if b<10: x=lp(245,470,sm((b-8)/2)); fig(c,'talent',x,FG,run(t),1,SF,'happy')
        elif b<11: u=b-10; x=lp(470,500,u); y=lp(FG,FLW-300,sm(u))-260*math.sin(pi*u); fig(c,'talent',x,y,FLY,1,SF,'happy',rot=-2*pi*u)
    hx,hy=bear(c,t,b,eye,mouth,squash,inhale,hug,sw_,head,sniff)
    if b<8: fig(c,'talent',245,FG,bob(G,t+.2,5),1,SF,'angry'); tag(c,'talent',245,FG-360,lev('talent',b)) if b>=6 else None
    if b>=11:
        if b<12.2: u=(b-11)/1.2; x=lp(500,430,u); y=lp(FLW-300,560,out(u)); fig(c,'talent',x,y,UP,1,SF,'shock',rot=pi*sm(u))
        else:
            wig=.15*math.sin(t*9) if b<40 else .05*math.sin(t*4)
            fig(c,'talent',430,520,P(0,0,0,0,(30,60),(-30,60),(30+30*math.sin(t*8),0),(-30-30*math.sin(t*8+1),0)),1,SF,'hurt',rot=pi+wig)
            c.move_to(380,470); [c.line_to(x,y) for x,y in((400,560),(430,500),(460,575),(490,470))]; rgb(c,(.75,.92,1),.9); c.fill()
        if 12<=b<12.5: splat_star(c,430,520,(b-12)*B)
        if b<16 or 40<=b<44: tag(c,'talent',430,430,0,True) if b>=12.2 else None
    # Money
    if b<4.6:
        q=(b%1); p=keys([(0,WIND),(.2,STR),(.5,G),(1,WIND)],q) if b<3.6 else G; ex='happy' if b>1 else 'angry'
        if b>=4: ex='shock'; p=UP
        fig(c,'money',490,FG,p,1,SF,ex)
        for k in range(3):
            u=(b-k+.2)/.9
            if 0<=u<1: cash(c,lp(520,hx+100,u),lp(FG-280,hy+60,u)-150*math.sin(pi*u),u*9)
        tag(c,'money',470,FG-360,lev('money',b))
    else:
        u=(b-4.6)*B
        if u<.35: x=lp(490,110,out(u/.35)); y=lp(FG,900,out(u/.35)); fig(c,'money',x,y,FLY,-1,SF,'hurt',rot=-6*u)
        else:
            sl=min(1,(u-.35)/3)*120 if b<30 else 120
            fig(c,'money',110,900+sl,P(0,0,0,0,(40,-60),(-40,-60),(40,-40),(-40,-40)),1,SF,'dead' if b<20 else 'hurt',rot=-1.57)
            splat_star(c,110,900,u-.35)
            for k in range(3):
                w=(t*1.5+k/3)%1; c.save(); c.translate(170+40*math.cos(w*2*pi),760+15*math.sin(w*2*pi)); c.rotate(w*6); txt(c,'$',0,0,40,(.45,.9,.55),1,6); c.restore()
        failed(c,215,780,(b-5.8)*B) if b<14 else None
    # Luck
    if b<23:
        if b<16: fig(c,'luck',360,FG,bob(G,t,5),1,SF,'angry')
        elif b<18:
            u=(b-16)/2; fig(c,'luck',350,FG,keys([(0,G),(.15,STR),(.4,UP),(1,UP)],u),1,SF,'happy' if u>.9 else 'angry')
            dice(c,lp(400,450,u),FG-200-420*math.sin(pi*u),u*14,1.2,u>.85)
        elif b<21:
            x=lp(350,560,sm((b-18)/3)); fig(c,'luck',x,FG,run(t,3.2),1,SF,'happy')
        else:
            u=(b-21)/2; x=lp(560,640,out(u)); fig(c,'luck',x,FG-40*math.sin(pi*cl(u*2)),FLY,1,SF,'shock',rot=-1.4*sm(u*2))
        if 18<=b<21: dice(c,450,FG-20,0,1.0,True)
        if b>=14: tag(c,'luck',350 if b<18 else lp(350,560,sm((b-18)/3)) if b<21 else 600,FG-360,lev('luck',b))
    else:
        sq=.12*math.sin(t*10) if b<40 else .04*math.sin(t*5)
        fig(c,'luck',650,FLW-110,P(0,0,0,0,(40+20*math.sin(t*12),-50),(-40,-60),(30,0),(-30,0)),1,SF,'shock' if b<40 else 'tired',rot=-.5+sq)
        bear_arms_front(c,b)
        failed(c,640,FLW-420,(b-24.4)*B,'STUCK') if b<32 else None
    # Hard Work (front lane)
    if b<61:
        x=hw_x(b); mv=hw_moving(b)
        if 44<=b<46: p=P(4,0,.25,0,(40,-40),(-40,-30),(50,-40),(-30,0)); ex='shock'
        elif b>=52: p=P(0,6,.05,0,(30,40),(-30,40),(20,0),(-22,0)); ex='shock' if b>=55 else 'tired'
        elif mv: ph=(b%4-2)/2; p=keys([(0,G),(.5,P(10,-4,.2,0,(50,-10),(-30,20),(60,-40),(-30,0))),(1,G)],ph); ex='angry'
        else: p=P(0,4,.05,0,(20,50),(-20,50),(20,0),(-20,0)); ex='sleep' if b<52 else 'tired'
        shake_=6*math.sin(t*60) if 55<=b<61 else 0
        hat=not(36<=b<37.4)
        fig(c,'work',x+shake_,FG,p,1,SF,ex,hat=hat)
        if 36<=b<37.4:
            u=(b-36)/1.4; c.save(); c.translate(x+80*u,FG-300-200*math.sin(pi*u)); c.rotate(u*8); helmet(c,.9); c.restore()
        tag(c,'work',x,FG+105,lev('work',b))
        if 54<=b<61:
            for i in range(2):
                c.save(); c.translate(x+40+i*30,FG-300+((t*2+i*.5)%1)*60); c.move_to(0,-12); c.curve_to(9,0,8,9,0,9); c.curve_to(-8,9,-9,0,0,-12); rgb(c,(.6,.85,1)); c.fill(); c.restore()
    else:
        u=(b-61)*B; x=lp(800,1300,out(u/.6)); y=FG-40-240*math.sin(pi*cl(u/.6)); fig(c,'work',x,y,FLY,1,SF,'shock',rot=8*u)
    # falling icicle near the bear at beat 44
    if 43<=b<44.6:
        u=(b-43)/1.0; y=lp(470,FLW-60,cl(u)**2); c.move_to(300,y-120); c.line_to(318,y); c.line_to(336,y-120); c.close_path(); rgb(c,(.8,.95,1)); c.fill()
    if 44<=b<44.6: splat_star(c,318,FLW-40,(b-44)*B)
    # drip on the nose at 53
    if 52<=b<53.6:
        u=(b-52)/1.6; y=lp(480,hy+5,u*u); c.save(); c.translate(hx+140,y); c.move_to(0,-16); c.curve_to(12,0,10,12,0,12); c.curve_to(-10,12,-12,0,0,-16); rgb(c,(.6,.85,1)); c.fill(); c.restore()
    # SNEEZE blast
    if 61<=b<63:
        u=(b-61)*B; a=1-cl(u/.9); c.save(); c.translate(hx+150,hy+20)
        c.move_to(0,-20); c.line_to(900*out(u/.3),-260); c.line_to(900*out(u/.3),260); c.close_path(); rgb(c,(1,1,1),.75*a); c.fill()
        r=np.random.default_rng(5)
        for i in range(30): c.arc(r.uniform(0,1)*1100*out(u/.4),r.uniform(-220,220)*out(u/.4),r.uniform(8,22),0,2*pi); rgb(c,(.85,.95,1),a); c.fill()
        c.restore()
def bear_arms_front(c,b):
    hug=sm((b-22.6)/.5) if b>=22.6 else 0
    if hug<=0: return
    c.save(); c.translate(560,FLW-130); c.rotate(-.15); rr(c,-20,-34,180*hug+40,68,34); fs(c,(.95,.97,1),7); c.restore()
# ---------------- outside
def outside(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.55,.9); g.add_color_stop_rgb(.55,1,.75,.55); g.add_color_stop_rgb(.62,1,.9,.75); c.set_source(g); c.paint()
    c.arc(780,1050,140,0,2*pi); rgb(c,(1,.92,.6)); c.fill()
    c.move_to(-50,1150); c.curve_to(300,1050,700,1250,1150,1120); c.line_to(1150,H); c.line_to(-50,H); c.close_path(); rgb(c,(.9,.95,1)); c.fill()
    c.move_to(-50,1000); c.curve_to(200,1000,400,1250,1150,1600); c.line_to(1150,H); c.line_to(-50,H); c.close_path(); rgb(c,(.97,.99,1)); c.fill_preserve(); rgb(c,(.7,.8,.95)); c.set_line_width(5); c.stroke()
    # cave mouth top-left
    c.arc(60,980,170,pi,2*pi); rgb(c,(.05,.08,.15)); c.fill()
    u=(b-62.6)*B
    if u<1.6:
        k=cl(u/1.6); x=lp(120,760,k); y=1000+lp(0,520,k**1.3)-20
        fig(c,'work',x,y,FLY,1,1.0,'shock' if u<.8 else 'happy',rot=-1.4)
        for i in range(6): c.arc(x-60-i*40,y+20,14-i*2,0,2*pi); rgb(c,(1,1,1),.8); c.fill()
    else:
        w=u-1.6; p=bob(UP,t,10) if b<74 else bob(G,t,4)
        fig(c,'work',780,1500,p if w>.3 else keys([(0,SIT),(.3,G)],w),1,1.15,'happy' if b<74 else 'shock',hat=True)
    # cliffhanger: a second bear's eyes open in the snow behind
    if b>=73.5:
        w=(b-73.5)*B; c.save(); c.translate(330,1230)
        c.move_to(-160,30); c.curve_to(-140,-120,140,-120,160,30); c.close_path(); rgb(c,(.97,.99,1)); c.fill_preserve(); rgb(c,(.75,.85,.95)); c.set_line_width(4); c.stroke()
        for e in(-1,1):
            o=cl(w/.25); c.save(); c.translate(e*45,-30); c.scale(1,max(.08,o)); c.arc(0,0,20,0,2*pi); c.restore(); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke()
            if o>.5: c.arc(e*45+4,-28,9,0,2*pi); rgb(c,INK); c.fill()
            c.move_to(e*20,-62); c.line_to(e*70,-75); rgb(c,INK); c.set_line_width(7); c.stroke()
        c.restore()
def head_text(c,t,b):
    if b<28:
        txt(c,'WHO ESCAPES',540,190,112,(1,1,1),1,18); k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,335); c.scale(k,k); txt(c,'THE BEAR CAVE?',0,0,128,(.55,.85,1),1,22); c.restore()
    elif b<44: pop(c,'HE ONLY MOVES',540,210,120,(b-28)*B); pop(c,'WHEN IT SNORES',540,350,120,(b-28.6)*B,COL['work'])
    elif b<48: pop(c,'FREEZE!',540,280,190,(b-44)*B,(1,.3,.3))
    elif b<52: pop(c,'ALMOST...',540,280,180,(b-48)*B,COL['work'])
    elif b<55: pop(c,'99%...',540,280,200,(b-52)*B,COL['work'])
    elif b<57: pop(c,"DON'T.",540,210,150,(b-55)*B,(1,.3,.3)); pop(c,'MOVE.',540,360,150,(b-55.5)*B,(1,.3,.3))
    elif b<59: pop(c,'*SNIFF*',540,280,150,(b-57)*B,(1,1,1))
    elif b<61: pop(c,'AH...',540,220,150,(b-59)*B,(1,1,1)); pop(c,'AH...',540,370,170,(b-60)*B,(1,1,1))
    elif b<62.6: pop(c,'CHOO!!',540,300,230,(b-61)*B,(.55,.85,1),26)
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<62.6:
        z=1.08; fx,fy=545,830
        if 28<=b<61:
            k=sm((b-28)/3) if b<58 else 1-sm((b-58)/3)
            z=lp(1.08,1.4,k); fx=lp(545,min(760,max(430,hw_x(b)+60)),k); fy=lp(830,1110,k)
        sh=sum(a*math.exp(-(t-h*B)*12) for h,a in((5,26),(11,14),(12.2,18),(23,16),(44,20),(61,40)) if t>=h*B)
        c.save(); c.translate(540+sh*math.sin(t*90),960+sh*math.cos(t*80)); c.scale(z,z); c.translate(-fx,-fy); inside(c,t,b); c.restore()
        if 55<=b<57: rgb(c,(0,0,0),.35*sm((b-55)/.4)); c.paint()
        head_text(c,t,b)
        if 61<=b<61.3: rgb(c,(1,1,1),1-(b-61)/.3); c.paint()
    else:
        outside(c,t,b); u=(b-62.6)*B
        if u<.25: rgb(c,(1,1,1),1-u/.25); c.paint()
        if b<68: pop(c,'ESCAPED!',540,250,200,(b-64)*B,COL['work'])
        elif b<73.5: pop(c,'HE WAITED FOR',540,210,110,(b-68)*B); pop(c,'EVERY SNORE.',540,350,130,(b-68.6)*B,COL['work'])
        else: pop(c,'...WAIT.',540,270,190,(b-73.6)*B,(1,.3,.3))
        if b<73.5: tag(c,'work',780,1150 if u>1.6 else 2000,100)
        if b>=78: pop(c,'FOLLOW FOR ROUND 2',540,1580,72,(b-78)*B,(1,1,1),14)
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
