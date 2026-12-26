# WHO REACHES THE TOP? #1  CLIFF RACE  (stick-figure Short, 1080x1920, 128 BPM grid = same tempo as Battle01, fits ELECTROSOULS)
# 4 vertical lanes, each a cliff. Money buys a helicopter (storm), Talent races up and stops for a selfie (slips), Luck floats on a balloon (bird),
# Hard Work falls 3 times and keeps climbing. Top at 100%... then the clouds open: a GIANT mountain behind. "LEVEL 2".
import v; from v import *
v.B=B=60/128; END=80
ORD=['money','talent','madness','luck','work']; LX=[5,220,435,650,865]; LW=210; LT,LB=440,1560   # lanes
S=.5
I=lambda b,k:float(np.interp(b,[a for a,_ in k],[z for _,z in k]))
LV=dict(money=[(0,3),(3,8),(4.5,10),(14,84),(15,86),(16.2,60),(17.6,4),(80,4)],
 talent=[(0,4),(13.5,72),(17.6,73),(18.7,0),(80,0)],
 madness=[(0,3),(6,30),(12,44),(16.6,50),(18.4,52),(22,60),(26,66),(32,76),(38,86),(44,97),(46,100),(48.4,100),(48.8,99),(51,0),(80,0)],
 luck=[(0,2),(8,9),(9,10),(20,90),(21.8,92),(22.6,70),(24,3),(80,3)],
 work=[(0,2),(11.6,20),(12.6,11),(25.6,33),(26.6,23),(37.6,46),(38.6,36),(44,58),(48,74),(51,88),(53,93),(54,96),(55,99),(56.2,100),(80,100)])
lev=lambda n,b:I(b,LV[n])
FALLS=[12,26,38]
def Y(l): return LB-30-(LB-LT-150)*l/100
DEF=[]
def bubble(c,*a,**k): DEF.append((a,k))
def bubble_(c,s,x,y,u,dur=1.6,z=34):
    if not 0<=u<dur: return
    c.save(); k=back(u/.16); c.translate(x,y); c.scale(k,k); c.select_font_face(FONT); c.set_font_size(z); w=c.text_extents(s)[2]+30
    rr(c,-w/2,-z*.85,w,z*1.45,14); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); txt(c,s,0,z*.32,z,INK); c.restore()
def cliff(c,i,n,t,b):
    x0=LX[i]; k=COL[n]; g=C.LinearGradient(0,LT,0,LB); g.add_color_stop_rgb(0,*mix(mix(k,(.55,.5,.45),.7),INK,.55)); g.add_color_stop_rgb(1,*mix(mix(k,(.55,.5,.45),.7),INK,.3)); c.set_source(g); c.rectangle(x0,LT,LW,LB-LT); c.fill()
    r=np.random.default_rng(i)
    for j in range(26):   # rock ledges / cracks
        y=r.uniform(LT+120,LB-40); x=x0+r.uniform(10,LW-60); w=r.uniform(30,70)
        c.move_to(x,y); c.line_to(x+w,y+r.uniform(-8,8)); rgb(c,(0,0,0),.28); c.set_line_width(6); c.stroke()
        c.move_to(x,y+5); c.line_to(x+w*.7,y+5); rgb(c,(1,1,1),.08); c.set_line_width(3); c.stroke()
    # summit flag line
    c.set_dash([18,14]); c.move_to(x0,Y(100)-10); c.line_to(x0+LW,Y(100)-10); rgb(c,(1,1,1),.7); c.set_line_width(5); c.stroke(); c.set_dash([])
    c.move_to(x0+LW-50,Y(100)-10); c.line_to(x0+LW-50,Y(100)-90); rgb(c,(.9,.9,.95)); c.set_line_width(6); c.stroke()
    c.move_to(x0+LW-50,Y(100)-90); c.line_to(x0+LW-6,Y(100)-76); c.line_to(x0+LW-50,Y(100)-62); c.close_path(); rgb(c,(1,.85,.2)); c.fill()
    # ground
    rgb(c,(.2,.35,.18)); c.rectangle(x0,LB-26,LW,26); c.fill()
def climb_pose(t,sp=1.0,tired=False):
    a=t*2*pi*sp; q=sin(a)
    return P(0,10+6*abs(q),0,0,(34+8*q,-96+30*q),(-34-8*q,-96-30*q),(26,-26-24*max(0,q)),(-26,-26-24*max(0,-q)))
def head(c,i,n,l,fail=None,b=0):
    x=LX[i]+LW/2; k=COL[n]; txt(c,NAME[n],x,LT-58,30,k,1,8)
    col=mix((1,.3,.3),(.3,1,.45),cl(l/80)) if n!='work' else (1,.6,.2)
    txt(c,f'{round(l)}%',x,LT-8,46,col,1,10)
def heli(c,x,y,t,spin=0,a=1):
    c.save(); c.translate(x,y); c.rotate(spin)
    rr(c,-70,-34,140,68,30); fs(c,(.2,.75,.45),5); rr(c,-20,-22,48,30,10); rgb(c,(.75,.9,1)); c.fill()
    c.rectangle(60,-10,80,14); fs(c,(.2,.75,.45),4); c.move_to(0,-34); c.line_to(0,-52); rgb(c,INK); c.set_line_width(6); c.stroke()
    w=110*abs(cos(t*40)); c.move_to(-w,-52); c.line_to(w,-52); rgb(c,INK); c.set_line_width(7); c.stroke()
    txt(c,'$',-40,14,40,INK); c.restore()
def balloon(c,x,y,t,popu=None):
    if popu is not None and popu>=0:
        burst(c,x,y-150,popu,(1,.55,.75),.8,7); return
    c.move_to(x,y-60); c.curve_to(x+10,y-90,x-10,y-110,x,y-120); rgb(c,(1,1,1)); c.set_line_width(3); c.stroke()
    c.save(); c.translate(x,y-170+6*sin(t*3)); c.scale(1,1.15); c.arc(0,0,50,0,2*pi); c.restore(); fs(c,(1,.55,.75),5)
    c.arc(x-16,y-190,10,0,2*pi); rgb(c,(1,1,1),.6); c.fill()
def bird(c,x,y,t):
    f=sin(t*25)*18; c.move_to(x-40,y-f); c.curve_to(x-20,y-20,x-5,y-10,x,y); c.curve_to(x+5,y-10,x+20,y-20,x+40,y-f); rgb(c,INK); c.set_line_width(8); c.stroke()
    c.move_to(x+8,y); c.line_to(x+22,y+5); c.line_to(x+8,y+9); rgb(c,(1,.7,.2)); c.fill()
def rock(c,x,y,a,s=1):
    c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s); c.move_to(-30,-10); [c.line_to(*p) for p in((-10,-30),(25,-22),(34,8),(10,30),(-26,22))]; c.close_path(); fs(c,(.55,.5,.45),5); c.restore()
def phone(c,x,y,flash=0):
    rr(c,x-14,y-24,28,48,6); fs(c,(.15,.15,.2),3)
    if flash>0: c.arc(x,y,60*flash,0,2*pi); rgb(c,(1,1,1),.8*(1-flash)); c.fill()
def lane(c,i,n,t,b):
    l=lev(n,b); x=LX[i]+LW/2; y=Y(l)
    if n=='money':
        if b<4.5: fig(c,n,x,y,climb_pose(t,.8),1,S,'angry')
        elif b<15:
            hx=x+lp(400,0,sm((b-3)/1.5)); heli(c,hx,y-210,t)
            c.move_to(hx,y-180); c.line_to(hx,y-100); rgb(c,(.9,.9,.9)); c.set_line_width(4); c.stroke()
            fig(c,n,x,y,UP,1,S,'happy' if b>5 else 'shock')
        elif b<17.6:
            u=(b-15)/2.6; heli(c,x+30*sin(t*12),y-210,t,u*9)
            fig(c,n,x,y,FLY,1,S,'hurt',rot=u*6)
        else: fig(c,n,x,LB-26,bob(SIT,t,2),1,S,'sad')
        for k in range(14,18):   # storm streaks over this lane
            u=(b-14)/4
            if 0<=u<1:
                rr_=np.random.default_rng(k)
                for j in range(14): yy=LT+rr_.uniform(0,LB-LT); xx=LX[i]+((rr_.uniform(0,LW)+u*900)%LW); c.move_to(xx,yy); c.line_to(xx-50,yy+18); rgb(c,(.8,.9,1),.7); c.set_line_width(4); c.stroke()
        bubble(c,'I PAY. I FLY.',x,y-290 if 4.5<b<15 else y-160,(b-5.5)*B,2.0); bubble(c,'STORM?!',x,LT+130,(b-14.8)*B,1.6); bubble(c,'OUT OF CASH',x,LB-230,(b-18.4)*B,2.2,30)
    elif n=='talent':
        if b<13.5: fig(c,n,x,y,climb_pose(t,1.7),1,S,'happy')
        elif b<17.6: fig(c,n,x,y,P(0,0,0,0,(40,-90),(-30,10),(26,0),(-26,0)),1,S,'happy' if b<17 else 'shock'); phone(c,x+30,y-150,cl(((b-14)%1.5)/.6) if b>14 else 0)
        elif b<18.7: fig(c,n,x-20,y,FLY,1,S,'hurt',rot=(b-17.6)*6)
        else:
            splat(c,x,LB-28,(b-18.7)*B,1.3,2); fig(c,n,x,LB-30,P(0,0,-1.45,0,(60,-10),(-50,10),(40,0),(-40,0)),1,S,'dead',rot=-1.45); ghost(c,x,LB-150,(b-19.2)*B,.8)
        bubble(c,'TOO EASY.',x,y-170,(b-3)*B,2.0); bubble(c,'SELFIE TIME',x,y-200,(b-14)*B,1.8,30)
    elif n=='luck':
        if b<8: fig(c,n,x,y,climb_pose(t,.5),1,S,'shock')
        elif b<22.6:
            balloon(c,x,y-110,t); fig(c,n,x,y,UP,1,S,'happy',roll=.15*sin(t*2))
        elif b<24: balloon(c,x,y-110,t,(b-22.6)*B); fig(c,n,x,y,FLY,1,S,'hurt',rot=(b-22.6)*5)
        else: fig(c,n,x,LB-26,bob(SIT,t,2),1,S,'sad')
        if 7<b<9: u=(b-7)/2; balloon(c,lp(x-200,x,u),lp(LB,y,u)-110,t)
        bubble(c,'LUCKY BALLOON!',x,y-320,(b-9)*B,2.0,30); bubble(c,'HEY!!',x,y-330,(b-22.6)*B,1.4,30); bubble(c,'BAD LUCK.',x,LB-230,(b-24.5)*B,2.0)
    elif n=='madness': pass   # drawn unclipped in mad_overlay
    else:
        fl=[f for f in FALLS if f<=b<f+1]
        if fl: fig(c,n,x,y,FLY,1,S,'hurt',rot=.0001)
        elif b<56: fig(c,n,x,y,climb_pose(t,.6 if b<44 else 1.0),1,S,'angry' if b<40 else 'tired' if b<44 else 'angry',thick=1.15)
        else: fig(c,n,x,y,bob(UP,t,8),1,S,'happy',thick=1.15)
        for f in FALLS:
            u=(b-f+1.6)/1.6
            burst(c,x,y-110,(b-f)*B,(.75,.7,.65),.7,f)
        if b<44: bubble(c,'ONE STEP...',x,y-180,(b-2)*B,3.0,26)
        txt(c,f'FALLS: {sum(1 for f in FALLS if b>=f)}',x,LB-50,30,(1,1,1),.9,6)

def mx(b):   # madness position (x,y): own lane, leaps into Talent's lane to kick
    i=ORD.index('madness'); x0=LX[i]+LW/2; xt=LX[1]+LW/2+60
    k=sm((b-16.6)/.8)*(1-sm((b-17.8)/.6)); return lp(x0,xt,k), Y(lev('madness',b))-lp(0,Y(50)-Y(73)+40,k)
def mad_overlay(c,t,b):
    x,y=mx(b); i=ORD.index('madness')
    if b<46:
        if 16.6<b<17.9: p=keys([(0,UP),(.6,KW),(1.0,KK),(1.3,G)],(b-16.6)*B*1.3); d=-1
        elif any(f-1.8<b<f-1.2 for f in FALLS+[21]): p=P(-14,4,-.3,.25,(-66,-58),(-70,-40),(40,0),(-36,0)); d=1
        else: p=climb_pose(t,2.2); d=1
        fig(c,'madness',x,y,p,d,S,'happy' if (b%2)<1 else 'angry')
    elif b<48.8:   # on the snow cornice at the top, laughing
        rr(c,LX[i]-10,Y(100)+8,LW+20,34,16); rgb(c,(.95,.97,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke()
        if b>48:
            for k in range(4): c.move_to(LX[i]+40+k*40,Y(100)+10); c.line_to(LX[i]+52+k*40,Y(100)+40); rgb(c,INK); c.set_line_width(4); c.stroke()
        fig(c,'madness',x,Y(100)+10,bob(UP,t,14),1,S,'happy' if b<48 else 'shock')
    elif b<51:
        u=(b-48.8)/2.2; fig(c,'madness',x,lp(Y(100),LB-40,u*u),FLY,1,S,'shock',rot=u*10)
        for k in range(6): c.save(); c.translate(LX[i]+30+k*30,lp(Y(100)+20,LB-40,cl(u*1.1+k*.03)**2)); c.rotate(u*6+k); rr(c,-18,-10,36,20,8); rgb(c,(.95,.97,1)); c.fill(); c.restore()
    else:
        splat(c,x,LB-28,(b-51)*B,1.5,9); fig(c,'madness',x,LB-30,P(0,0,-1.45,0,(60,-10),(-50,10),(40,0),(-40,0)),1,S,'dead',rot=-1.45); ghost(c,x,LB-150,(b-51.5)*B,.8)
    # rocks: thrown at Hard Work (FALLS) and at Luck's balloon (21 -> 22.6)
    for f,tx,ty in [(f,LX[4]+LW/2,Y(lev('work',f))-110) for f in FALLS]+[(22.6,LX[3]+LW/2,Y(lev('luck',22.6))-280)]:
        u=(b-(f-1.4))/1.4
        if 0<=u<1: X0,Y0=mx(f-1.4); X0+=40; Y0-=120; rock(c,lp(X0,tx,u),lp(Y0,ty,u)-220*sin(pi*u),u*9,.9)
    if b<46: bubble_(c,['HAHAHA!','MOVE!!','HAHAHAHA!'][int(b/16)%3],x,y-190,((b%16)-2)*B,1.6,30)
def scene_race(c,t,b):
    a=(sum(k*math.exp(-(b-h)*B*12) for h,k in HITS if b>=h)); c.save(); c.translate(a*sin(t*97),a*cos(t*83))
    z=1+1.3*sm((b-51.5)/2); wl=lev('work',b); px,py=LX[4]+LW/2,Y(wl)-60
    c.translate(px+(540-px)*sm((b-42)/2)-px*z*0,0)
    if z>1.001: c.translate(0,0)
    M=C.Matrix();
    c.translate(-px*(z-1)*0,0)
    c.restore(); c.save(); c.translate(a*sin(t*97),a*cos(t*83))
    if z>1.001:
        tx=lp(px,540,sm((b-51.5)/2)); ty=lp(py,1080,sm((b-51.5)/2)); c.translate(tx,ty); c.scale(z,z); c.translate(-px,-py)
    for i,n in enumerate(ORD):
        c.save(); c.rectangle(LX[i],LT,LW,LB-LT); c.clip(); cliff(c,i,n,t,b); DEF.clear(); lane(c,i,n,t,b); [bubble_(c,*a_,**k_) for a_,k_ in DEF]
        fail={'money':17.6,'luck':24,'talent':18.7,'madness':51}.get(n)
        if fail and b>fail:
            rgb(c,INK,.45*sm((b-fail-1)/1.5)); c.paint(); c.save(); c.translate(LX[i]+LW/2,LT+360); c.rotate(-.2); pop(c,'DEAD' if n in('talent','madness') else 'FAILED',0,0,70,(b-fail)*B,(1,.25,.25),12); c.restore()
        c.restore(); rr(c,LX[i],LT,LW,LB-LT,6); rgb(c,(1,1,1) if not (fail and b>fail) else (.8,.2,.2)); c.set_line_width(6); c.stroke()
        if b<51.5: head(c,i,n,lev(n,b))
    mad_overlay(c,t,b)
    c.restore()
    if z>1.01:
        q=(z-1)/1.3; g=C.LinearGradient(0,0,0,620); [g.add_color_stop_rgba(o,*INK,k*q) for o,k in((0,.97),(.85,.93),(1,0))]; c.rectangle(0,0,W,620); c.set_source(g); c.fill()
        x0,y0=140,1380; qq=sm((q-.6)/.4); l=lev('work',b); txt(c,'HARD WORK: HEIGHT',540,y0-20,46,(1,1,1),qq,10); rr(c,x0,y0,800,56,28); rgb(c,INK,qq); c.fill()
        rr(c,x0+6,y0+6,788*cl(l/100),44,22); rgb(c,(1,.6,.2),qq); c.fill(); txt(c,f'{round(l)}%',540,y0+150,110,(1,.6,.2),qq,14)
def scene_top(c,t,b):
    u=sm((b-62)/4)   # clouds open, giant mountain rises
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*mix((.35,.6,.95),(.25,.18,.4),u)); g.add_color_stop_rgb(1,*mix((.85,.93,1),(.95,.55,.4),u)); c.set_source(g); c.paint()
    gy=lp(1900,560,u)   # giant mountain
    c.move_to(-100,H); c.line_to(540,gy); c.line_to(1180,H); c.close_path(); rgb(c,(.32,.3,.4)); c.fill()
    c.move_to(540,gy); c.line_to(470,gy+160); c.line_to(510,gy+140); c.line_to(540,gy+180); c.line_to(575,gy+140); c.line_to(610,gy+160); c.close_path(); rgb(c,(.95,.97,1)); c.fill()
    r=np.random.default_rng(5)
    for i in range(9):   # clouds drift apart
        cx=r.uniform(0,W); d=1 if cx>540 else -1; cx+=d*u*700; cy=r.uniform(500,1100)
        for j in range(4): c.arc(cx+j*55-80,cy+12*sin(j*2),60+15*(j%2),0,2*pi)
        rgb(c,(1,1,1),.92); c.fill()
    c.move_to(140,H); c.line_to(540,1330); c.line_to(940,H); c.close_path(); rgb(c,(.5,.45,.4)); c.fill_preserve(); rgb(c,INK); c.set_line_width(8); c.stroke()
    c.move_to(540,1330); c.line_to(540,1150); rgb(c,(.9,.9,.95)); c.set_line_width(9); c.stroke()
    c.move_to(540,1150); c.line_to(640,1180); c.line_to(540,1210); c.close_path(); fs(c,(1,.6,.2),5)
    e='happy' if b<62 else 'shock' if b<67 else 'angry'
    p=bob(UP,t,10) if b<62 else STAND if b<67 else keys([(0,STAND),(.3,KW),(.6,G)],((b-67)%2)*B)
    fig(c,'work',470,1335,p,1,1.0,e,thick=1.15,cr=b>58.6 and b<66)
    if 58<b<58.6: w=(b-58)/.6; c.save(); c.translate(474,lp(300,1335-290,w*w)); crown(c); c.restore()
    if b>=66:   # crown blows away
        w=(b-66)*B; c.save(); c.translate(474+900*w,1045-300*w); c.rotate(w*8); crown(c); c.restore()
    r=np.random.default_rng(2)
    for i in range(50):
        w=(b-56.5)*B
        if b>62: break
        c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,.85,.1),(1,.5,.15),(1,1,1)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
FN=None
HITS=[(17.6,20),(18.7,16),(46,10),(48.4,14),(51,30),(0,12),(4.5,8),(12,16),(15,10),(17.6,18),(18.6,14),(22.6,16),(24,12),(26,16),(35.2,16),(38,18),(46,8),(48,8),(50,10),(56.2,40),(62,10),(66,14)]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<56.6:
        bg(c,t,(.1,.14,.26)); scene_race(c,t,b)
        if b<42:
            txt(c,'WHO REACHES',540,150,104,ol=18); k=1+.05*math.exp(-(b%1)*5); c.save(); c.translate(540,290); c.scale(k,k); txt(c,'THE TOP FIRST?',0,0,126,(1,.6,.2),1,20); c.restore()
        elif b<46: pop(c,'3 FALLS.',540,170,150,(b-42.2)*B); pop(c,'STILL CLIMBING.',540,310,100,(b-43.2)*B,(1,.6,.2))
        elif b<48.4: pop(c,'MADNESS',540,170,130,(b-46)*B,COL['madness']); pop(c,'100%?!',540,320,150,(b-46.5)*B,(1,1,1))
        elif b<51: pop(c,'THE SNOW',540,170,130,(b-48.4)*B); pop(c,'BROKE.',540,320,150,(b-48.8)*B,(.7,.9,1))
        elif b<53: pop(c,'TOO FAST.',540,260,180,(b-51)*B,COL['madness'])
        else: pop(c,['ONE MORE','ONE MORE','ONE MORE!'][min(2,int(b-53))],540,280,170,((b-53)%1)*B,(1,.6,.2))
        if b>=56.2: u=(b-56.2)*B; rgb(c,(1,1,1),cl(u/.15)); c.paint()
    else:
        scene_top(c,t,b); u=(b-56.6)*B
        if u<.25: rgb(c,(1,1,1),1-u/.25); c.paint()
        if b<62: pop(c,'HARD WORK',540,200,120,(b-57)*B); pop(c,'100%',540,380,220,(b-57.5)*B,(1,.85,.1))
        elif b<67: pop(c,'WAIT...',540,260,200,(b-62.5)*B)
        elif b<72: pop(c,'THAT WAS',540,200,130,(b-67)*B); pop(c,'LEVEL 1.',540,370,170,(b-67.6)*B,(1,.6,.2))
        else: pop(c,'WHO CLIMBS NEXT?',540,250,130,(b-72)*B,COL['talent'])
        if b>=75: pop(c,'FOLLOW FOR LEVEL 2',540,1560,72,(b-75)*B,(1,1,1),14)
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
