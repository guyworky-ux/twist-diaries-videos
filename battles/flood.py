import v; from v import *
v.B=B=60/129; END=90
PH,PY,GAP=285,392,8; FLR=262; S=.69; ORD=['money','luck','talent','work']; X0=dict(money=500,luck=470,talent=430,work=430)
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
LV=dict(money=[(0,0),(8,16),(13,30),(24,33),(25,48),(40,92),(44,100),(74,100),(76.5,0)],
 luck=[(0,0),(8,16),(24,48),(38,84),(46,98),(49,100),(72,100),(74.5,0)],
 talent=[(0,0),(8,16),(24,46),(40,74),(52,95),(55,100),(70,100),(72.5,0)],
 work=[(0,0),(8,16),(24,36),(40,52),(52,84),(57,97),(60,99),(64,99),(67,0),(70.3,0),(71.3,20),(73.3,14),(75,14),(77.5,0)])
def level(n,b):
    l=I(b,LV[n])
    if n=='work' and 10<b<50: l-=4*max(0,sin(pi*((b%2)-1.0)))*(b%2>1)
    return max(0,l)
def fy(sf,dep=112,t=0): return max(212,min(FLR,sf+dep+5*sin(t*4)))
DEF=[]
def bubble(c,*a,**k): DEF.append((a,k))
def bubble_(c,s,x,y,u,dur=1.6,z=40):
    if not 0<=u<dur: return
    c.save(); k=back(u/.16); c.translate(x,y); c.scale(k,k); c.select_font_face(FONT); c.set_font_size(z); w=c.text_extents(s)[2]+36
    rr(c,-w/2,-z*.85,w,z*1.45,16); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); txt(c,s,0,z*.32,z,INK); c.restore()
def hand(x,y,p,d,o): L=p[2]; return x+d*S*(p[0]+84*sin(L)+o[0]),y+S*(-100+p[1]-84*cos(L)+o[1])
def room(c,n,t,b):
    k=COL[n]; g=C.LinearGradient(0,0,0,PH); g.add_color_stop_rgb(0,*mix(k,INK,.86)); g.add_color_stop_rgb(1,*mix(k,INK,.6)); c.set_source(g); c.paint()
    rgb(c,mix(k,INK,.74)); c.set_line_width(4)
    for i in range(9): c.move_to(i*140,0); c.line_to(i*140,FLR); c.stroke()
    c.move_to(0,130); c.line_to(W,130); c.stroke()
    for i in range(9):
        for y in(18,112,148,244): c.arc(i*140+14,y,4,0,2*pi); c.fill()
    rgb(c,mix(k,INK,.35)); c.rectangle(0,FLR,W,PH); c.fill()
def pipe(c,sf,t,flow,n):
    x=835
    if flow>0:
        w=52*flow+5*sin(t*31); g=C.LinearGradient(x-w/2,0,x+w/2,0); g.add_color_stop_rgba(0,.35,.7,1,.95); g.add_color_stop_rgba(.5,.85,.95,1,.95); g.add_color_stop_rgba(1,.35,.7,1,.95)
        c.rectangle(x-w/2,46,w,max(0,sf-46)); c.set_source(g); c.fill()
        for i in range(7): a=(t*3+i*.37)%1; c.arc(x+(i-3)*22*(.5+a),sf-26*sin(pi*a),8*(1-a)+2,0,2*pi); rgb(c,(.9,.97,1),.9); c.fill()
    rr(c,x-46,-12,92,46,8); fs(c,(.55,.6,.68)); rr(c,x-56,28,112,24,8); fs(c,(.68,.73,.8))
def water(c,sf,t,n,b,A=1,top=1):
    if sf>=FLR-1: return
    pts=[(x,sf+4*sin(x*.014+t*5)+3*sin(x*.031-t*7)) for x in range(-10,W+20,18)] if sf>4 else [(-10,-9),(W+10,-9)]
    c.move_to(-10,PH); [c.line_to(*p) for p in pts]; c.line_to(W+10,PH); c.close_path()
    g=C.LinearGradient(0,sf,0,PH); g.add_color_stop_rgba(0,.25,.66,1,.50*A); g.add_color_stop_rgba(1,.05,.25,.75,.66*A); c.set_source(g); c.fill()
    if not top: return
    if sf>4: c.move_to(*pts[0]); [c.line_to(*p) for p in pts]; rgb(c,(.88,.97,1)); c.set_line_width(6); c.stroke()
    r=np.random.default_rng(len(n))
    for i in range(12):
        x=r.uniform(20,W-20); a=(t*r.uniform(.25,.6)+r.random())%1; y=PH-a*(PH-sf)
        c.new_sub_path(); c.arc(x,y,r.uniform(3,8),0,2*pi); rgb(c,(1,1,1),.45); c.set_line_width(2.5); c.stroke()
def tag(c,n,l,b):
    k=COL[n]; txt(c,NAME[n],24,52,44,k,1,10,0); rr(c,24,66,250,24,12); rgb(c,INK,.85); c.fill()
    q=cl(l/100); col=mix((.3,.7,1),(1,.2,.2),cl((l-60)/40)); 
    if q>.02: rr(c,27,69,244*q,18,9); rgb(c,col); c.fill()
    txt(c,f'{round(l)}%',288,92,36,col if l>60 else (1,1,1),1,8,0)
def trapped(c,n,t,x,hat=False,l=100):
    y=(222 if l>80 else min(FLR,222+(80-l)*.8))+7*sin(t*2.3+len(n)); hx,hy=fig(c,n,x,y,FLY+P(0,0,.25,.3,(-10,14*sin(t*5)),(-10,-14*sin(t*5)),(-30,20),(0,0))-G*0,1,S,'hurt',rot=.0001,hat=hat)
    if l<80: return
    c.new_sub_path(); c.arc(hx,hy,58+2*sin(t*6),0,2*pi); rgb(c,(1,1,1),.20); c.fill_preserve(); rgb(c,(1,1,1),.9); c.set_line_width(4); c.stroke()
def swim(c,n,x,y,t,d,ex,sp=2.4): fig(c,n,x,y,run(t,sp),d,S,ex,rot=1.25,hat=False)
def cash(c,x,y,a,s=1):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); rr(c,-30,-16,60,32,5); fs(c,(.45,.9,.55),4); txt(c,'$',0,12,28,INK); c.restore()
def soaked(c,n,t,b,b0,hit,x):   # free again: stand up, look up, punch the ceiling at `hit`
    p=keys([(0,CROUCH),(.3,STAND)],(b-b0)*B); ex='shock'
    if hit and b>hit-1: p=keys(UPP,(b-hit)*B); ex='angry' if b<hit+1 else 'happy'
    elif b>b0+1.4: ex='happy'; p=bob(UP,t,10)
    if b>79: p=bob(UP,t+len(n)*.1,12); ex='happy'
    y=FLR-(34*sin(pi*cl((b-hit)*B/.4)) if hit else 0); fig(c,n,x,y,p,1,S,ex,hat=b>80.5)
    if 80<b<80.5: 
        u=(b-80)*2; c.save(); c.translate(x,lp(-60,FLR-178,u*u)); c.scale(S,S); helmet(c); c.restore()
    for i in range(4): a=(t*1.6+i*.25)%1; c.arc(x-40+i*26,FLR-170+160*a,5*(1-a)+1,0,2*pi); rgb(c,(.7,.9,1)); c.fill()
def money(c,t,b,l,sf):
    x=X0['money']
    if b>=76: return soaked(c,'money',t,b,76,0,x)
    if b>=44: return trapped(c,'money',t,x,l=l)
    y=fy(sf,112,t) if l>42 else FLR
    if b<8: p=bob(STAND if b<2 else BLK,t); ex='shock'
    elif b<14: u=(b-8)%1; p=keys([(0,WIND),(.12,STR),(.3,G)],u*B); ex='angry'
    elif b<24: p=bob(P(0,0,-.12,-.1,(16,30),(-46,-40)),t); ex='happy'
    elif b<30: p=UP; ex='shock'
    else: p=UP+P(0,0,0,0,(0,20*sin(t*14)),(0,-20*sin(t*14)),(0,0),(0,0))-P(0,0,0,0,(0,0),(0,0),(0,0),(0,0)); ex='tired'
    fig(c,'money',x,y,p,1,S,ex)
    for k in range(8,14):
        u=(b-k)
        if 0<=u<1: cash(c,lp(x+70,835,u),lp(150,52,u)-60*sin(pi*u),u*9)
    if 9<b<24:
        for i in range(min(6,int(b-8))): cash(c,835+(i-2.5)*14+(2*sin(t*40) if b>21 else 0),56+(i%3)*9,(i-2.5)*.4)
    if 24<=b<30:
        r=np.random.default_rng(4)
        for i in range(16): u=(b-24)*B; cash(c,835+r.uniform(-900,250)*u,60+r.uniform(-100,300)*u+350*u*u,u*8+i,.9)
    burst(c,835,60,(b-24)*B,COL['money'],1,3)
    bubble(c,'TAKE MY MONEY!',x+20,48,(b-8.5)*B,2.0); bubble(c,'SOLVED.',x+30,48,(b-15)*B,2.6); bubble(c,"I'M BROKE!",x+10,44,(b-31)*B,2.4)
def ring(c,x,y,sc=1):
    c.save(); c.translate(x,y); c.scale(sc,sc); c.save(); c.scale(1,.36); c.arc(0,0,74,0,2*pi); c.restore(); rgb(c,INK); c.set_line_width(38); c.stroke_preserve(); rgb(c,(1,.55,.75)); c.set_line_width(28); c.stroke()
    c.arc(84,-34,24,0,2*pi); fs(c,(1,.55,.75),5); c.arc(92,-40,4,0,2*pi); rgb(c,INK); c.fill(); c.move_to(104,-36); c.line_to(128,-28); c.line_to(104,-22); c.close_path(); fs(c,(1,.75,.2),4); c.restore()
def luck(c,t,b,l,sf):
    x=X0['luck']+30*sin(t*.9)*(b>12)
    if b>=74: return soaked(c,'luck',t,b,74,75.4,X0['luck'])
    if b>=49: return trapped(c,'luck',t,x,l=l)
    if b<11.5:
        roll=(1-out((b-8)/2.2))*18 if b>8 else 0; fig(c,'luck',x,FLR,bob(BLK,t),1,S,'shock' if b<10 else 'happy',roll=roll)
    elif b<38: fig(c,'luck',x,max(190,min(FLR,sf+66+5*sin(t*4))),bob(UP if b<16 or 26<b<29 else P(-4,20,-.3,0,(40,-6),(-44,-8),(60,-14),(50,0)),t),1,S,'happy')
    else: y=fy(sf,118,t); q=sin(t*16); fig(c,'luck',x,y,UP+P(0,0,0,0,(8*q,22*q),(8*q,-22*q),(0,0),(0,0)),1,S,'shock')
    if 10.6<b<38: ring(c,x,lp(-60,max(190,min(FLR,sf+66+5*sin(t*4)))-72,cl((b-10.6)*1.2)**2))
    burst(c,x,sf,(b-38)*B,(1,.55,.75),1.1,5)
    bubble(c,'LUCKY!',x+170,60,(b-12)*B,2.2); bubble(c,'POP!',x+150,58,(b-38)*B,1.2); bubble(c,'BAD ROLL!',x+170,50,(b-41)*B,2.2)
def talent(c,t,b,l,sf):
    if b>=72: return soaked(c,'talent',t,b,72,73.4,X0['talent'])
    if b>=55: return trapped(c,'talent',t,X0['talent'],l=l)
    if b<10: 
        p=bob(P(0,0,-.1,0,(26,8),(-20,8),(18,0),(-18,0)),t) if b>3 else STAND; fig(c,'talent',X0['talent'],FLR,p,1,S,'happy' if b>3 else 'shock')
    elif b<40:
        w=(b-10)/4; q=w%2; x=lp(330,720,sm(q)) if q<1 else lp(720,330,sm(q-1)); d=1 if q<1 else -1; swim(c,'talent',x,max(150,min(FLR+30,sf+84)),t,d,'happy' if b<33 else 'tired',3 if b<33 else 1.6)
    else: q=sin(t*(9 if b<50 else 4)); fig(c,'talent',X0['talent']+10*sin(t),fy(sf,122,t),P(0,0,.1,.2,(60,-20+18*q),(-50,-20-18*q),(30,0),(-30,-10)),1,S,'tired')
    bubble(c,'EASY.',640,56,(b-4)*B,2.0); bubble(c,'SHOW OFF TIME',620,48,(b-15)*B,2.2,36); bubble(c,'SO... TIRED...',650,52,(b-41)*B,2.6,36)
SCO=P(2,40,.7,-.2,(46,66),(30,70),(44,0),(-40,0)); THR=P(-14,4,-.3,.25,(-66,-58),(-70,-40),(40,0),(-36,0)); LIFT=P(0,16,.15,0,(56,14),(40,20),(38,0),(-38,0))
def work(c,t,b,l,sf):
    x=X0['work']
    # window (left wall)
    rr(c,-14,100,64,70,10); rgb(c,(.75,.9,1)); c.fill_preserve(); rgb(c,(.6,.65,.72)); c.set_line_width(10); c.stroke()
    # drain
    dx=560; c.save(); c.translate(dx,FLR+4); c.scale(1,.28); c.arc(0,0,58,0,2*pi); c.restore(); rgb(c,INK); c.fill()
    if b<64: c.save(); c.translate(dx,FLR-2+(-4*max(0,sin(2*pi*b)) if 61<b else 0)); c.scale(1,.32); c.arc(0,0,46,0,2*pi); c.restore(); fs(c,(.85,.2,.2),6); c.new_sub_path(); c.arc(dx,FLR-24,14,0,2*pi); rgb(c,(.8,.85,.9)); c.set_line_width(6); c.stroke()
    if b<8.5: fig(c,'work',x,FLR,bob(STAND if b<6 else LIFT,t),1,S,'shock' if b<6 else 'angry')
    elif b<53:
        q=(b%2)/2; p=keys([(0,LIFT),(.18,SCO),(.42,LIFT),(.55,THR),(.8,THR),(1,LIFT)],q); y=fy(sf,126,t) if l>46 else FLR
        fig(c,'work',x,y,p,1,S,'angry' if b<44 else 'tired',hat=False,thick=1.15); h=hand(x,y,p,1,p[4:6]); c.save(); c.translate(h[0],h[1]); c.scale(S,S); c.rotate(pi-(1.7*sm((q-.42)/.13)*(1-sm((q-.8)/.2)))); helmet(c); c.restore()
        u=(q-.52)*2*B
        if 0<=u<.42:
            k=u/.42
            for i in range(8): j=(i-3.5)*7; c.arc(lp(x-40,16,k)+j*.8,lp(h[1] if u<.05 else 60,134,k)-46*sin(pi*k)+abs(j)*.5,13*(1-k*.4)-abs(j)*.2,0,2*pi); rgb(c,(.55,.85,1)); c.fill()
    elif b<60: 
        q=sin(t*11); fig(c,'work',x,fy(sf,122,t),UP+P(0,0,0,0,(8*q,20*q),(8*q,-20*q),(0,0),(0,0)) if b<57 else TIR,1,S,'shock' if b<57 else 'angry',hat=False,thick=1.15)
        c.save(); c.translate(x+(b-53)*46+30,max(24,sf-4)); c.rotate(.3*sin(t*3)); c.scale(S,S); helmet(c); c.restore()
    elif b<64:
        u=sm((b-60)/.8); tug=max(0,sin(2*pi*b))*(b>61); fig(c,'work',lp(x,dx-30,u),lp(218,FLR-6,u)-10*tug,P(-20-10*tug,34-16*tug,.95,-.3,(52,62),(40,66),(40,0),(-44,0)),1,S,'angry',hat=False,rot=.0001,thick=1.2+.1*tug)
    elif b<78 or True:
        if b<67: p=keys([(0,SCO),(.12,UP),(9,UP)],(b-64)*B); ex='happy'; xx=dx-70
        elif b<69: p=STAND; ex='happy'; xx=dx-70
        else: p=keys(UPP,(b-70)*B) if b<72 else STAND; ex='angry' if b<70.8 else 'happy'; xx=dx-70
        if b>76: p=bob(UP,t,12)
        y=FLR-(36*sin(pi*cl((b-70)*B/.4))); fig(c,'work',xx,y,p,1,S,ex,hat=b>66.5,thick=1.2)
        if 65.5<b<66.5: u=b-65.5; c.save(); c.translate(lp(900,xx+4,u),lp(210,FLR-178,u)-90*sin(pi*u)); c.rotate(-6*u); c.scale(S,S); helmet(c); c.restore()
        if l>.5:
            for i in range(5): a=t*9+i*1.25; c.save(); c.translate(dx,max(sf,FLR-90)+8); c.scale(1,.3); c.arc(0,0,90-14*i,a,a+2.2); c.restore(); rgb(c,(1,1,1),.8); c.set_line_width(6); c.stroke()
        burst(c,dx,FLR-20,(b-64)*B,COL['work'],1.9,8)
    bubble(c,'ONE HELMET AT A TIME',640,44,(b-9)*B,3.0,36); bubble(c,'KEEP GOING.',640,48,(b-26)*B,2.6,36); bubble(c,'MY HELMET!',650,60,(b-53.5)*B,1.6)
FN=dict(money=money,luck=luck,talent=talent,work=work); HITS=[(64,30),(70,16),(73.4,14),(75.4,14)]
def hole(c,t,b,b0,x):    # hole in this room's floor, water falls to the next room
    if b<b0: return
    rgb(c,INK); c.save(); c.translate(x,FLR+10); c.scale(1,.22); c.arc(0,0,60,0,2*pi); c.restore(); c.fill(); burst(c,x,FLR,(b-b0)*B,(.7,.9,1),1.1,int(b0))
def fall(c,b,b0,b1,x,sf,t):
    if b0<b<b1+.6: w=84*(1-cl((b-b1)/.6)); g=C.LinearGradient(x-w/2,0,x+w/2,0); [g.add_color_stop_rgba(o,*k,.92) for o,k in((0,(.35,.7,1)),(.5,(.88,.96,1)),(1,(.35,.7,1)))]; c.rectangle(x-w/2,-4,w,sf+4); c.set_source(g); c.fill()
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B; bg(c,t,(.07,.10,.22) if b<64 else (.10,.20,.34))
    c.save(); a=sum(k*math.exp(-(b-h)*B*12) for h,k in HITS if b>=h)+(3 if 57<b<64 else 0)+(8*math.exp(-b*B*5)); c.translate(a*sin(t*97),a*cos(t*83))
    z=1+.42*(sm((b-55.5)/2)-sm((b-67)/1.2)); cy=PY+3*(PH+GAP)+PH/2; c.translate(500*(1-z)+0,cy*(1-z)-150*(z-1)/.42); c.scale(z,z)
    for i,n in enumerate(ORD):
        l=level(n,b); sf=FLR*(1-l/100); c.save(); c.translate(0,PY+i*(PH+GAP)); c.rectangle(0,0,W,PH); c.clip(); room(c,n,t,b)
        off=64 if n=='work' else {'money':76,'luck':74,'talent':72}[n]; fl=1.0 if b<64 else 0
        if n=='money' and 9<b<24: fl=.0 if b>13 else .5
        fl*=cl(b*2+.3)
        if n!='work': hole(c,t,b,{'talent':70,'luck':73.4-1.4,'money':74}[n] if n!='luck' else 72,600)
        if n=='work': fall(c,b,70,72.5,600,sf,t)
        if n=='talent': fall(c,b,72,74.5,600,min(sf,FLR),t)
        if n=='luck': fall(c,b,74,76.5,600,min(sf,FLR),t)
        pipe(c,max(sf,0),t,fl,n); water(c,sf,t,n,b,1.15,0); DEF.clear(); FN[n](c,t,b,l,sf); water(c,sf,t,n,b,.45); [bubble_(c,*a_,**k_) for a_,k_ in DEF]; tag(c,n,l,b)
        dark=0 if l<99.9 else .42*sm((b-LV[n][[k for k,q in enumerate(LV[n]) if q[1]==100][0]][0])/2) if n!='work' else 0
        if dark: rgb(c,INK,dark); c.rectangle(0,0,W,PH); c.fill()
        if n!='work' and l>=99.9:
            t1=[q[0] for q in LV[n] if q[1]==100][0]; c.save(); c.translate(760,150); c.rotate(-.1); pop(c,'100%',0,0,120,(b-t1)*B,(1,.25,.25),16); c.restore()
        c.restore(); c.rectangle(-8,PY+i*(PH+GAP),W+16,PH); rgb(c,(1,1,1) if l<99.9 else (.8,.2,.2)); c.set_line_width(7); c.stroke()
    c.restore()
    if z>1.01:
        g=C.LinearGradient(0,0,0,470); q_=(z-1)/.42; [g.add_color_stop_rgba(o,*INK,k*q_) for o,k in((0,.96),(.72,.92),(1,0))]; c.rectangle(0,0,W,470); c.set_source(g); c.fill()
    if b<55.5: txt(c,'WHO SURVIVES',540,190,112,ol=18); k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,345); c.scale(k,k); txt(c,'THE FLOOD?',0,0,150,(.35,.78,1),1,22); c.restore()
    elif b<60: lab(c,'HE HAS NOTHING LEFT.',(b-55.7)*B,250,140)
    elif b<64: pop(c,f'{["ONE","ONE MORE","ONE MORE TRY"][min(2,int(max(0,b-61)))]}',540,250,170,(b-60)%1*B+.1,COL['work'])
    elif b<67.6: lab(c,'YES!',(b-64)*B,250,240,COL['work'])
    elif b<69.8: lab(c,'HE COULD LEAVE.',(b-67.6)*B,250,160)
    elif b<77: lab(c,"HE DIDN'T.",(b-70)*B,250,200,COL['work'])
    elif b<82.5: pop(c,'THEN THEY SAVED',540,180,120,(b-77)*B); pop(c,'EACH OTHER.',540,320,170,(b-78)*B,COL['work'])
    else: lab(c,'WHICH ONE ARE YOU?',(b-82.5)*B,250,150,COL['talent'])
    if b>84: pop(c,'FOLLOW FOR THE NEXT ROUND',540,1640,70,(b-84)*B,(1,1,1),14)
    u=(b-64)*B
    if 0<=u<.09: rgb(c,(1,1,1),.6*(1-u/.09)); c.paint()
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.4))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ims=[cv2.resize(draw(float(x)*B),(432,768),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=5
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
