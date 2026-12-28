# ESCAPE03: WHO ESCAPES THE GIANT DRILL?  (stick-figure Short 1080x1920, 90 BPM grid for S0N6F0RMYD34TH - Fatal Slowed, sfx only)
# One big mine-shaft scene, warm orange rock. A giant drill bores down from the top the whole time.
# Money climbs a cash stack -> a falling rock blows it apart. Luck picks door 2 of 3 -> rocks. Hard Work digs a side tunnel to 92%
# -> steel plate, pickaxe snaps. FEAR (new character, shaking in the middle at 1%) never moves: the drill stops a hand above his head,
# reverses, and Fear grabs it in panic -> it carries him out. Surface: Fear comes back with a rope for Hard Work. Cliffhanger: a 2nd drill.
import v; from v import *
v.COL.update(fear=(.80,.74,.98)); v.NAME.update(fear='FEAR'); v.B=B=60/90; END=60
FL=1360; DX=560
def cash(c,x,y,n,u=0):
    for i in range(n):
        c.save(); c.translate(x+6*sin(i*1.7),y-i*34); rr(c,-70,-30,140,30,5); fs(c,(.35,.75,.4),4); txt(c,'$',0,-6,26,(.1,.35,.15)); c.restore()
def rock(c,x,y,s=1,seed=0):
    r=np.random.default_rng(seed); c.save(); c.translate(x,y); c.scale(s,s)
    for i in range(8): a=i*pi/4; q=r.uniform(26,40); c.line_to(q*cos(a),q*sin(a))
    c.close_path(); fs(c,(.45,.3,.22),5); c.restore()
def walls(c,t,b):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.20,.09,.04); g.add_color_stop_rgb(.6,.36,.17,.07); g.add_color_stop_rgb(1,.12,.05,.02); c.set_source(g); c.paint()
    r=np.random.default_rng(4)
    for i in range(70):   # rock texture
        x=r.uniform(0,W); y=r.uniform(0,H); c.save(); c.translate(x,y); c.scale(r.uniform(40,110),r.uniform(18,40)); c.arc(0,0,1,0,2*pi); c.restore(); rgb(c,(0,0,0),.12); c.fill()
    for x0,s in((0,1),(W,-1)):   # side walls
        c.move_to(x0,0)
        for k in range(11): c.line_to(x0+s*(60+30*sin(k*1.9)),k*H/10)
        c.line_to(x0,H); c.close_path(); rgb(c,(.10,.05,.03)); c.fill()
    rgb(c,(.16,.08,.04)); c.rectangle(0,FL,W,H-FL); c.fill(); rgb(c,(.5,.28,.14)); c.rectangle(0,FL,W,10); c.fill()
    # hanging lamps
    for x in(240,840):
        sw_=10*sin(t*2+x); c.move_to(x,0); c.line_to(x+sw_,260); rgb(c,INK); c.set_line_width(4); c.stroke()
        gg=C.RadialGradient(x+sw_,280,5,x+sw_,280,320); gg.add_color_stop_rgba(0,1,.8,.4,.35); gg.add_color_stop_rgba(1,1,.6,.2,0); c.set_source(gg); c.arc(x+sw_,280,320,0,2*pi); c.fill()
        c.arc(x+sw_,276,16,0,2*pi); rgb(c,(1,.9,.6)); c.fill()
def tipy(b):
    if b<40: return lp(560,FL-330,sm(b/40)**.8)
    if b<41.2: return FL-330
    return FL-330-(b-41.2)**2*95
def drill(c,b,t,x=DX,y=None,s=1):
    y=tipy(b) if y is None else y; c.save(); c.translate(x+(3*sin(t*80) if b<41.2 else 0),y); c.scale(s,s)
    rgb(c,(.35,.36,.4)); c.rectangle(-90,-2400,180,2400-430); c.fill(); rgb(c,(.2,.2,.24)); c.rectangle(-90,-2400,22,2400-430); c.fill()
    rgb(c,(.95,.55,.1));
    for k in range(-30,0): c.rectangle(-90,-430+k*90+(t*400)%90,180,14); c.fill()
    c.move_to(-230,-430); c.line_to(230,-430); c.line_to(0,0); c.close_path(); g=C.LinearGradient(-230,0,230,0); g.add_color_stop_rgb(0,.38,.4,.45); g.add_color_stop_rgb(.45,.85,.87,.92); g.add_color_stop_rgb(1,.3,.32,.36); c.set_source(g); c.fill_preserve(); rgb(c,INK); c.set_line_width(8); c.stroke()
    ph=(t*(3 if b<41.2 else -2))%1
    for k in range(7):
        q=(k+ph)/7; yy=-430*(1-q); w=230*(1-q)
        c.move_to(-w,yy); c.line_to(w,yy-40*(1-q)); rgb(c,INK,.85); c.set_line_width(7); c.stroke()
    rgb(c,(.2,.2,.24)); rr(c,-250,-470,500,46,12); fs(c,(.25,.26,.3),6)
    c.restore()
def tag(c,x,y,p,col,u=1):
    rr(c,x-95,y-44,190,64,16); rgb(c,INK,.75); c.fill(); txt(c,f'{round(p)}%',x,y+8,48,col)
def stamp(c,s,x,y,u,col=(1,.2,.2)):
    if u<0: return
    k=lp(2.2,1,out(u/.18)); c.save(); c.translate(x,y); c.rotate(-.18); c.scale(k,k)
    c.select_font_face(FONT); c.set_font_size(90); e=c.text_extents(s); rr(c,-e[2]/2-24,-80,e[2]+48,104,10); rgb(c,col,cl(u/.1)); c.set_line_width(10); c.stroke()
    txt(c,s,0,0,90,col,cl(u/.1)); c.restore()
def dust_rain(c,t,b,k=1):
    r=np.random.default_rng(int(t*8))
    for i in range(int(18*k)): c.arc(r.uniform(150,950),r.uniform(0,FL),r.uniform(2,6),0,2*pi); rgb(c,(.9,.7,.5),.5); c.fill()
def doors(c,b):
    for i,x in enumerate((300,450,600)):
        o=(i==1 and b>=12)
        rr(c,x-55,FL-230,110,230,10); fs(c,(.12,.07,.04) if o else (.45,.27,.13),6)
        if not o: txt(c,str(i+1),x,FL-140,60,(1,.85,.5))
        else:
            u=b-12
            for k in range(5): rock(c,x+lp(0,(k-2)*70,cl(u*2)),FL-200+k*30+lp(0,150,cl(u*1.5)),1.1,k)
def pct(b):
    m=lp(35,0,cl((b-7)/.6)) if b>=7 else 35+3*sin(b)
    l=30 if b<12 else lp(30,0,cl((b-12)/.6))
    w=lp(30,92,cl((b-18)/11)) if b<29.5 else lp(92,8,cl((b-29.5)/.6))
    f=1 if b<41.5 else lp(1,100,cl((b-41.5)/2.5))
    return dict(money=m,luck=l,work=w,fear=f)
def fear(c,x,b,t,p=None,ex='shock',s=S0*.9,d=1):
    j=6*sin(t*70)
    p=p if p is not None else CROUCH.copy()
    fig(c,'fear',x+j,FL,p,d,s,ex)
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<46:
        c.save(); sh=(14 if b<41.2 else 4)+(30*math.exp(-(b-7)*5) if b>=7 else 0)+(26*math.exp(-(b-29.5)*5) if b>=29.5 else 0)+(36*math.exp(-(b-40)*6) if b>=40 else 0)
        c.translate(sh*sin(t*91)*.4,sh*cos(t*77)*.4); c.translate(480,1150); c.scale(1.2,1.2); c.translate(-480,-1150)
        walls(c,t,b); doors(c,b)
        # Hard Work's tunnel in the right wall
        dep=cl((b-18)/11)*200 if b>=18 else 0
        if dep>0: c.save(); c.translate(920,FL-120); c.scale(1,.75); c.arc(0,0,120+dep*.0,0,2*pi); c.restore(); rgb(c,(.06,.03,.02)); c.fill()
        if b>=27: rr(c,860,FL-210,140,180,8); fs(c,(.6,.62,.68),6); txt(c,'STEEL',930,FL-110,40,INK)
        pc=pct(b)
        # MONEY: climbs his cash stack at the left, rock blows it apart at b7
        if b<7:
            n=int(4+b*1.4); cash(c,200,FL-4,n); y=FL-4-n*34
            fig(c,'money',200,y,keys([(0,G),(.5,UP),(1,G)],(t*1.5)%1),1,S0*.85,'happy')
            rock(c,lp(560,210,cl((b-5.5)/1.5)),lp(tipy(b)-100,y-120,cl((b-5.5)/1.5)),1.5,3) if b>5.5 else None
        else:
            u=(b-7)*B
            if u<1.2:
                r=np.random.default_rng(1)
                for i in range(20): c.save(); c.translate(200+r.uniform(-400,400)*u,FL-500+r.uniform(-600,100)*u+900*u*u); c.rotate(u*8+i); rr(c,-50,-20,100,24,4); fs(c,(.35,.75,.4),3); c.restore()
            fig(c,'money',lp(200,160,cl(u*3)),FL,keys([(0,FLY),(.4,SLEEP)],u),1,S0*.85,'hurt' if u<.5 else 'dead',rot=-1.2*cl(u*3) if u<.4 else 0)
        # LUCK: rolls a dice, opens door 2
        if b<12: lx=lp(380,450,cl((b-9)/2)); fig(c,'luck',lx,FL,keys([(0,G),(.5,DRAW),(1,G)],(t*1.2)%1) if b<10 else run(t,2),1 if b>9 else -1,S0*.85,'happy' if b<9 else 'angry')
        else:
            u=(b-12)*B; fig(c,'luck',lp(450,380,cl(u*2)),FL,keys([(0,REC),(.4,SLEEP)],u),1,S0*.85,'hurt' if u<.6 else 'dead',rot=0)
        if 7.5<b<9.5:
            u=(b-7.5)/2; c.save(); c.translate(lp(380,450,u),FL-420-300*sin(pi*u)); c.rotate(u*12); rr(c,-30,-30,60,60,12); fs(c,COL['luck'],5); c.arc(0,0,7,0,2*pi); rgb(c,(1,1,1)); c.fill(); c.restore()
        # HARD WORK: digs the right wall
        wx=800
        if b<18: fig(c,'work',wx,FL,bob(G,t),-1,S0*.85,'angry')
        elif b<29.5:
            u=(t*2.2)%1; p=keys([(0,UPW),(.35,UPC),(.5,PSH),(1,UPW)],u); fig(c,'work',wx+min(70,dep*.35),FL,p,1,S0*.85,'angry')
            hx=wx+min(70,dep*.35)+60; c.save(); c.translate(hx+40,FL-250+60*sin(u*2*pi)); c.rotate(-.8+1.4*sm(u)); rgb(c,(.45,.3,.15)); c.rectangle(-6,0,12,120); c.fill(); rgb(c,(.7,.72,.78)); c.move_to(-60,0); c.curve_to(-20,-30,20,-30,60,0); c.set_line_width(14); c.stroke(); c.restore()
        else:
            u=(b-29.5)*B; fig(c,'work',lp(870,780,cl(u*3)),FL,keys([(0,REC),(.4,SIT)],u),-1,S0*.85,'hurt' if u<1 else 'sad')
            if u<1.5:
                for k,(dx,dy) in enumerate(((1,-1),(-1,-1.3))): c.save(); c.translate(860+dx*300*u,FL-260+dy*500*u+1200*u*u); c.rotate(u*14*dx); rgb(c,(.45,.3,.15) if k else (.7,.72,.78)); c.rectangle(-6,-50,12,60 if k else 30); c.fill(); c.restore()
        # FEAR in the middle under the drill
        if b<41.5:
            ex='shock' if b<38 else 'hurt'
            fear(c,DX,b,t,ex=ex)
        drill(c,b,t)
        if b>=41.5:
            y=tipy(b); u=(b-41.5)*B
            fig(c,'fear',DX+6*sin(t*70),max(y+250,FL-60) if u<.25 else y+250,UP,1,S0*.9,'shock')
        if b<40: dust_rain(c,t,b)
        if b>=40 and b<41.2:
            for k in range(14): a=k*pi/7; uu=(b-40)*B; c.arc(DX+cos(a)*400*uu,FL-330+sin(a)*120*uu-100*uu,20*(1-uu)+1,0,2*pi); rgb(c,(1,.8,.5),.6); c.fill()
        # tags
        for n,x,y0 in(('money',200 if b<7 else 160,(FL-4-int(4+min(b,7)*1.4)*34-300) if b<7 else FL-330),('luck',420,FL-330),('work',820,FL-360),('fear',DX,FL-300)):
            if n=='fear' and b>=41.5: continue
            if (n=='money' and b>9.5) or (n=='luck' and b>14.5) : continue
            tag(c,x,y0,pc[n],COL[n])
        if b>=41.5 and b<46: tag(c,DX-230,tipy(b)+150,pc['fear'],COL['fear'])
        c.restore()
        stamp(c,'FAILED',230,FL-560,(b-7.3)*B) if 7.3<b<9.5 else None
        stamp(c,'FAILED',460,FL-560,(b-12.4)*B) if 12.4<b<14.5 else None
        stamp(c,'STEEL...',700,FL-620,(b-29.6)*B) if 29.6<b<33 else None
        if b<7: txt(c,'WHO ESCAPES',540,210,110,ol=18); txt(c,'THE DRILL?',540,350,130,(1,.6,.15),1,22)
        elif b<9.5: lab(c,'MONEY: 0%',(b-7)*B,300,150,COL['money'])
        elif b<12: lab(c,'LUCK PICKS A DOOR...',(b-9.5)*B,300,120,COL['luck'])
        elif b<16: lab(c,'DOOR 2.',(b-12)*B,300,170,COL['luck'])
        elif b<18: lab(c,'2 LEFT',(b-16)*B,300,170)
        elif b<29.5: lab(c,'HARD WORK DIGS',(b-18)*B,300,130,COL['work']); pop(c,f'{round(pc["work"])}%',540,450,110,1,COL['work'])
        elif b<34: lab(c,'92%... STEEL.',(b-29.5)*B,300,140,(1,.35,.3))
        elif b<38: lab(c,'ONLY FEAR LEFT',(b-34)*B,300,130,COL['fear']); pop(c,'1%',540,460,120,(b-35)*B,COL['fear'])
        elif b<40: pass
        elif b<41.5: lab(c,'IT STOPPED.',(b-40)*B,300,160)
        else: lab(c,'FEAR HELD ON.',(b-41.5)*B,300,150,COL['fear'])
        if 38<=b<40: rgb(c,INK,.45*sm((b-38)/.3)); c.paint()
        if 40<=b<40.25: rgb(c,(1,1,1),.7*(1-(b-40)/.25)); c.paint()
    else:   # SURFACE
        u=(b-46)*B
        g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.95,.45,.25); g.add_color_stop_rgb(.6,1,.75,.45); g.add_color_stop_rgb(1,.3,.2,.1); c.set_source(g); c.paint()
        c.arc(540,900,160,0,2*pi); rgb(c,(1,.95,.7),.9); c.fill()
        GY=1150; rgb(c,(.25,.45,.18)); c.rectangle(0,GY,W,H); c.fill(); rgb(c,(.12,.06,.03)); c.save(); c.translate(540,GY+30); c.scale(330,60); c.arc(0,0,1,0,2*pi); c.restore(); c.fill()
        dy=-max(0,1-u*1.6)*500
        if b<49: drill(c,99,t,540,GY-600-u*700+dy*0,1)
        fx=lp(540,330,sm(u*1.5))
        if u<.6: fig(c,'fear',fx,lp(GY-150,GY,u/.6),FLY,1,S0*.9,'shock')
        elif b<49: fear(c,fx,b,t,p=keys([(0,CROUCH),(.5,G)],u-.6),ex='shock' if b<49 else 'sad')
        else:
            # Fear lowers a rope into the hole; Hard Work's helmet comes up
            fig(c,'fear',360+4*sin(t*50),GY,PSH,1,S0*.9,'angry')
            rgb(c,(.85,.7,.4)); c.set_line_width(10); c.move_to(470,GY-140); c.line_to(520,GY+60); c.stroke()
            if b>=51: k=cl((b-51)/2); fig(c,'work',560,GY+170-k*170,UP,-1,S0*.9,'happy' if b>=53 else 'tired')
            c.save(); rgb(c,(.12,.06,.03)); c.translate(540,GY+30); c.scale(330,60); c.arc(0,0,1,0,pi); c.restore(); c.fill()
        tag(c,fx if b<49 else 360,GY-420,100,COL['fear'])
        if b<49: lab(c,'FEAR: 100%',u,300,170,COL['fear'])
        elif b<53: lab(c,'...HE CAME BACK.',(b-49)*B,300,140,COL['fear'])
        else:
            lab(c,'SCARED. NOT SELFISH.',(b-53)*B,300,110,COL['fear'])
            # cliffhanger: ground cracks, a second drill tip
            k=cl((b-55)/2); c.save(); c.translate(860,GY+20-k*160); c.scale(.55,.55); c.rotate(pi); drill(c,10,t,0,0,1); c.restore()
            if b>=56.5: pop(c,'FOLLOW FOR ROUND 2',540,1440,72,(b-56.5)*B,(1,1,1),14)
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
