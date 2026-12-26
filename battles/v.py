import cairocffi as C, numpy as np, cv2, math, sys, subprocess, os
from math import sin,cos,pi
W,H,FPS=1080,1920,30; B=60/128; FONT='Anton'
COL=dict(luck=(.70,.40,1),money=(.20,.86,.48),talent=(1,.80,.12),work=(1,.40,.14),kid=(.45,.80,1),madness=(.92,.10,.18))
NAME=dict(luck='LUCK',money='MONEY',talent='TALENT',work='HARD WORK',madness='MADNESS')
WHO=['luck','money','talent','work']; INK=(.035,.04,.08)
AX,AW,AT,FL,AB=40,1000,520,1285,1400; S0=1.32
cl=lambda x,a=0,b=1:max(a,min(b,x)); sm=lambda u:(lambda v:v*v*(3-2*v))(cl(u)); out=lambda u:1-(1-cl(u))**3
def back(u): u=cl(u)-1; return 1+2.7*u**3+1.7*u*u
lp=lambda a,b,u:a+(b-a)*u
mix=lambda c,d,u:tuple(lp(x,y,u) for x,y in zip(c,d))
def rgb(c,k,a=1): c.set_source_rgba(k[0],k[1],k[2],a)
# ---------- poses
def P(px=0,py=0,lean=.12,ht=0,hF=(52,-14),hB=(34,0),fF=(34,0),fB=(-34,0)): return np.array([px,py,lean,ht,*hF,*hB,*fF,*fB],float)
G=P(); WIND=P(-16,4,-.2,.1,(45,-10),(-46,4),(30,0),(-44,0)); STR=P(30,8,.42,-.2,(4,26),(92,-10),(66,0),(-60,0))
KW=P(-8,0,-.1,0,(20,10),(-30,10),(34,-56),(-20,0)); KK=P(8,2,-.55,.3,(-4,34),(-44,10),(112,-118),(-14,0))
REC=P(-26,8,-.5,-.35,(46,-34),(4,-50),(26,-14),(-62,0)); BLK=P(-4,10,-.02,.1,(30,-46),(40,-26),(36,0),(-46,0))
PSH=P(14,16,.6,-.3,(88,2),(84,26),(22,0),(-96,0)); TIR=P(-4,16,.75,.25,(14,68),(-4,70),(30,0),(-30,0))
SIT=P(-10,74,-.12,.12,(34,56),(-32,62),(86,0),(70,-2)); UP=P(0,0,0,0,(44,-78),(-44,-78),(28,0),(-28,0))
STAND=P(0,0,0,0,(14,88),(-16,88),(18,0),(-18,0)); HEAD=P(0,2,0,0,(10,88),(-14,86),(18,0),(-18,0))
CROUCH=P(-6,48,.55,-.2,(40,50),(-10,60),(34,0),(-40,0)); UPW=P(-18,44,.5,-.2,(40,-6),(-20,70),(40,0),(-46,0)); UPC=P(22,-26,-.12,-.3,(-10,40),(58,-88),(30,-14),(-30,-10))
DRAW=P(8,0,.12,0,(60,-52),(-14,86),(24,0),(-24,0)); SLEEP=P(-10,74,-.62,-.25,(-40,30),(-50,20),(92,0),(74,-4)); FLY=P(0,0,-.3,-.4,(60,-50),(30,-70),(60,-40),(10,-10))
def keys(k,u):
    if u<=k[0][0]: return k[0][1]
    for (a,p),(b,q) in zip(k,k[1:]):
        if u<b: return p+(q-p)*sm((u-a)/(b-a))
    return k[-1][1]
PUN=[(-.2,G),(-.09,WIND),(0,STR),(.09,STR),(.27,G)]; KIC=[(-.22,G),(-.1,KW),(0,KK),(.1,KK),(.3,G)]
UPP=[(-.42,G),(-.14,UPW),(0,UPC),(.3,UPC),(.6,UP)]; RE=[(0,G),(.05,REC),(.16,REC),(.36,G)]
def run(t,v=2.6):
    a=t*v*2*pi; f=lambda a:(52*cos(a),-max(0,34*sin(a)))
    return P(6,4+5*abs(sin(a)),.32,-.1,(44*sin(a)+10,34),(-44*sin(a)+10,34),f(a),f(a+pi))
def bob(p,t,k=5):
    q=p.copy(); q[1]+=k*(.5+.5*cos(2*pi*t/B)); return q
# ---------- figure
def ik(a,b,l,bend):
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1; m=2*l-.5
    if d>m: b=(a[0]+dx*m/d,a[1]+dy*m/d); dx,dy=b[0]-a[0],b[1]-a[1]; d=m
    h=math.sqrt(max(0,l*l-d*d/4)); return ((a[0]+b[0])/2-dy/d*h*bend,(a[1]+b[1])/2+dx/d*h*bend),b
def line(c,pts,col,w):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    for k,ww in((INK,w+11),(col,w)):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; rgb(c,k); c.set_line_width(ww); c.stroke()
def rr(c,x,y,w,h,r):
    r=min(r,abs(w)/2,abs(h)/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def fs(c,col,w=6): rgb(c,col); c.fill_preserve(); rgb(c,INK); c.set_line_width(w); c.stroke()
def helmet(c,s=1):
    c.save(); c.scale(s,s); c.new_path(); c.arc(0,-12,46,pi,2*pi); c.close_path(); fs(c,(1,.93,.55)); rr(c,-58,-18,116,14,7); fs(c,(1,.88,.4)); rr(c,-9,-62,18,42,8); fs(c,(1,.98,.8),4); c.restore()
def crown(c):
    c.move_to(-40,0); [c.line_to(*p) for p in((-46,-44),(-22,-20),(0,-54),(22,-20),(46,-44),(40,0))]; c.close_path(); fs(c,(1,.9,.3))
def face(c,ex,d,money):
    x0=8*d
    c.set_line_cap(C.LINE_CAP_ROUND); rgb(c,INK); c.set_line_width(7)
    for e in(-1,1):
        x=x0+e*17
        if ex=='hurt': c.move_to(x+e*9,-10); c.line_to(x-e*7,0); c.line_to(x+e*9,10); c.stroke()
        elif ex=='dead': c.move_to(x-9,-9); c.line_to(x+9,9); c.move_to(x+9,-9); c.line_to(x-9,9); c.stroke()
        elif ex=='sleep': c.arc(x,-2,9,.15*pi,.85*pi); c.stroke()
        elif ex=='happy': c.arc(x,6,10,1.12*pi,1.88*pi); c.stroke()
        else:
            if money: txt(c,'$',x,14,38,INK)
            else:
                r=13 if ex=='shock' else 9
                c.save(); c.translate(x,0); c.scale(1,1.35); c.arc(0,0,r,0,2*pi); c.restore(); c.fill()
                rgb(c,(1,1,1)); c.arc(x+3,-5,3.2,0,2*pi); c.fill(); rgb(c,INK)
            if ex=='angry': c.move_to(x-e*11,-15); c.line_to(x+e*11,-25); c.stroke()
            if ex in('tired','sad'): c.move_to(x-e*10,-25); c.line_to(x+e*11,-17); c.stroke()
    c.set_line_width(6)
    if ex in('angry',): c.move_to(x0-9,25); c.line_to(x0+9,25); c.stroke()
    elif ex=='happy': c.arc(x0,17,12,.1*pi,.9*pi); c.stroke()
    elif ex in('hurt','shock','tired'): c.arc(x0,26,7,0,2*pi); c.fill()
    elif ex=='sad': c.arc(x0,33,9,1.15*pi,1.85*pi); c.stroke()
def fig(c,who,x,y,p,d=1,s=S0,ex='angry',rot=0,hat=None,cr=False,thick=1,roll=0):
    col=COL[who]; dk=mix(col,INK,.32); c.save(); c.translate(x,y)
    c.save(); rgb(c,(0,0,0),.35); c.scale(70*s,12*s)
    if not rot: c.arc(p[0]/90*d,0,1,0,2*pi); c.fill()
    c.restore(); c.scale(s*d,s)
    if rot: c.translate(0,-120); c.rotate(rot); c.translate(0,120)
    pe=(p[0],-100+p[1]); L=p[2]; sh=(pe[0]+84*sin(L),pe[1]-84*cos(L)); hd=(sh[0]+58*sin(L+p[3]),sh[1]-58*cos(L+p[3]))
    w=19*thick
    def arm(o,k): m,e=ik(sh,(sh[0]+o[0],sh[1]+o[1]),47,1); line(c,[sh,m,e],k,w); c.arc(*e,15*thick,0,2*pi); fs(c,k,5)
    def leg(o,k):
        m,e=ik(pe,(o[0],o[1]-8),54,-1); line(c,[pe,m,e],k,w); c.save(); c.translate(e[0]+7,e[1]); c.scale(1.5,.8); c.arc(0,0,14,0,2*pi); c.restore(); fs(c,k,5)
    arm(p[6:8],dk); leg(p[10:12],dk); line(c,[pe,sh],col,w*1.25); leg(p[8:10],col)
    c.save(); c.translate(*hd); c.scale(d,1); c.rotate((L+p[3])*d*.6+roll)
    if who=='talent':
        for i in range(10): a=-pi/2+i*pi/5; r=70 if i%2==0 else 43; c.line_to(r*cos(a),r*sin(a)+2)
        c.close_path(); c.set_line_join(C.LINE_JOIN_ROUND); rgb(c,INK); c.set_line_width(20); c.stroke_preserve(); rgb(c,col); c.set_line_width(9); c.stroke_preserve(); c.fill()
    elif who=='madness':
        for i in range(16): a=-pi/2+i*pi/8; r=62 if i%2==0 else 44; c.line_to(r*cos(a),r*sin(a))
        c.close_path(); c.set_line_join(C.LINE_JOIN_MITER); fs(c,col,7)
    elif who=='luck':
        rr(c,-46,-46,92,92,20); fs(c,col)
        rgb(c,(1,1,1),.9)
        for a,b in((-31,-31),(31,-31),(-31,31),(31,31)): c.arc(a,b,6.5,0,2*pi); c.fill()
    else:
        c.arc(0,0,48,0,2*pi); fs(c,col)
        if who=='money': c.arc(0,0,39,0,2*pi); rgb(c,(.85,1,.88),.8); c.set_line_width(4); c.stroke()
    if who=='madness': madface(c,ex)
    else: face(c,ex,1,who=='money')
    if (hat if hat is not None else who=='work'): c.translate(0,-14); helmet(c)
    if cr: c.translate(0,-50); c.rotate(.12); crown(c)
    c.restore(); arm(p[4:6],col); c.restore()
    return x+d*s*hd[0],y+s*hd[1]
# ---------- text / fx
def txt(c,s,x,y,z,col=(1,1,1),a=1,ol=0,al=.5):
    c.select_font_face(FONT); c.set_font_size(z); e=c.text_extents(s); c.move_to(x-e[2]*al-e[0],y)
    if ol: c.text_path(s); c.set_line_join(C.LINE_JOIN_ROUND); rgb(c,INK,a); c.set_line_width(ol); c.stroke_preserve(); rgb(c,col,a); c.fill()
    else: rgb(c,col,a); c.show_text(s); c.new_path()
def pop(c,s,x,y,z,u,col=(1,1,1),ol=20,mw=980):
    if u<0: return
    c.select_font_face(FONT); c.set_font_size(z); z*=min(1,mw/c.text_extents(s)[2])
    k=lp(1.35,1,back(u/.2)); c.save(); c.translate(x,y); c.scale(k,k); txt(c,s,0,z*.36,z,col,cl(u/.06),ol); c.restore()
def burst(c,x,y,u,col,big=1,seed=0):
    if u<0 or u>.6: return
    r=np.random.default_rng(seed+11)
    if u<.13:
        R=95*big*(.6+u*5); c.save(); c.translate(x,y); c.rotate(seed)
        for i in range(18): a=i*pi/9; q=R*(1 if i%2==0 else .45); c.line_to(q*cos(a),q*sin(a))
        c.close_path(); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,col); c.set_line_width(12); c.stroke(); c.restore()
    if u<.3: c.new_sub_path(); c.arc(x,y,(40+520*u)*big,0,2*pi); rgb(c,(1,1,1),.8*(1-u/.3)); c.set_line_width(14*(1-u/.3)+1); c.stroke()
    for i in range(int(12*big)):
        a=r.uniform(-pi,0.3); v=r.uniform(300,900)*big; k=1-u/.6
        c.arc(x+cos(a)*v*u,y+sin(a)*v*u+1100*u*u,r.uniform(5,12)*k+.1,0,2*pi); rgb(c,col if i%3 else (1,1,1),1); c.fill()
def bg(c,t,k=(.10,.11,.24)):
    g=C.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*mix(k,(0,0,0),.35)); g.add_color_stop_rgb(.5,*k); g.add_color_stop_rgb(1,*mix(k,(0,0,0),.6)); c.set_source(g); c.paint()
    p=.5+.5*math.exp(-((t/B)%1)*4); c.save(); c.translate(540,960); c.rotate(t*.12)
    for i in range(14):
        a=i*2*pi/14; c.move_to(0,0); c.arc(0,0,1300,a,a+.22); c.close_path(); rgb(c,(1,1,1),.022+.022*p); c.fill()
    c.restore()
def arena(c,pc,t,flash=None,who=WHO):
    c.save(); rr(c,AX,AT,AW,AB-AT,34); c.clip(); x=AX; xs=[]
    for n,p in zip(who,pc):
        w=AW*p/100; k=COL[n]
        if w>.5:
            g=C.LinearGradient(0,AT,0,AB); g.add_color_stop_rgb(0,*mix(k,INK,.74)); g.add_color_stop_rgb(.86,*mix(k,INK,.42)); g.add_color_stop_rgb(.862,*mix(k,INK,.12)); g.add_color_stop_rgb(1,*mix(k,INK,.3))
            c.rectangle(x,AT,w+1,AB-AT); c.set_source(g); c.fill()
            z=min(120,w*.36)
            if z>17: txt(c,f'{round(p)}%',x+w/2,AT+42+z,z,mix(k,(1,1,1),.35))
            z=min(58,w*.2)
            if z>15: txt(c,NAME[n],x+w/2,AB-57+z*.4,z,INK)
        xs.append((x,x+w)); x+=w
    for a,b in xs[1:]:
        if AX+3<a<AX+AW-3: c.rectangle(a-5,AT,10,AB-AT); rgb(c,(1,1,1)); c.fill()
    c.restore(); rr(c,AX,AT,AW,AB-AT,34); rgb(c,(1,1,1)); c.set_line_width(10); c.stroke(); return xs
def pcs(ev,t,p0):
    p=np.array(p0,float)
    for e in ev:
        if t>=e[0]*B: q=np.array(e[4],float); p=p+(q-p)*cl(back((t-e[0]*B)/.22),0,1.06)
    p=np.maximum(p,0); return p*100/p.sum()
def shake(c,t,hits):
    a=sum(k*math.exp(-(t-h)*13) for h,k in hits if t>=h); c.translate(a*sin(t*97),a*cos(t*83))
def fight(c,ev,t,p0,skip=(),exo={},yo={},scl={},thick={},cr=None,gone={}):
    """ev: (beat, attacker, victim, kind, pcs, power)"""
    pc=pcs(ev,t,p0); xs=arena(c,pc,t); X={}
    for i,n in enumerate(WHO): a,b=xs[i]; X[n]=cl((a+b)/2,AX+85,AX+AW-85)
    ord_=[]
    for i,n in enumerate(WHO):
        if n in skip or (n in gone and t>gone[n]*B): continue
        p=bob(G,t+i*.11); x=X[n]; ex='angry'; top=0
        o=[e for e in ev if n in(e[1],e[2])]; near=min(o,key=lambda e:abs(t-e[0]*B)) if o else None
        d=1 if i<2 else -1
        if near: other=near[2] if near[1]==n else near[1]; d=1 if X[other]>x else -1
        for e in o:
            u=t-e[0]*B
            if e[1]==n and -.22<u<.3:
                p=keys(KIC if e[3]=='k' else UPP if e[3]=='u' else PUN,u); r=(145 if e[3]=='k' else 188)*S0
                env=sm((u+.2)/.2) if u<0 else 1-sm((u-.09)/.2); x=lp(X[n],X[e[2]]-d*r,env); top=1
            elif e[2]==n and 0<=u<.36:
                if e[3]=='b': p=keys([(0,BLK),(.2,BLK),(.36,G)],u)
                else: p=keys(RE,u); ex='hurt'
                x=X[n]-d*26*sin(pi*cl(u/.3))
            elif e[2]==n and e[3]=='b' and -.16<u<0: p=BLK
        ord_.append((top,n,x,p,d,exo.get(n,ex)))
    for top,n,x,p,d,ex in sorted(ord_,key=lambda q:q[0]): fig(c,n,x,FL,p,d,S0*scl.get(n,1),ex,thick=thick.get(n,1),cr=cr==n)
    for k,e in enumerate(ev):
        u=t-e[0]*B
        if 0<=u<.6:
            d=1 if WHO.index(e[2])>WHO.index(e[1]) else -1; pw=e[5] if len(e)>5 else .8
            burst(c,X[e[2]]-d*30,FL-(250 if e[3]!='k' else 225),u,COL[e[1]],pw,k)
    return X,pc
def flyout(c,who,u,x0,d,ex='hurt',s=S0,**k):
    if 0<=u<1: fig(c,who,x0+d*1500*u,FL-60-900*u+1300*u*u,FLY,-d,s,ex,rot=-9*u,**k)
# ---------- alley
def tally(c,n,x0=390,y0=930,frac=1,gold=False):
    c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(n):
        g=i//5; k=i%5; q=g if g<4 else 4 if g==19 else g+1; x=x0+(q%5)*138; y=y0-(q//5)*104; r=np.random.default_rng(i); j=r.uniform(-4,4,4); f=frac if i==n-1 else 1
        a,b=((x+k*22+j[0],y+j[1]),(x+k*22+j[2],y+72+j[3])) if k<4 else ((x-16,y+58),(x+84,y+12))
        rgb(c,(1,.82,.2) if gold and i==n-1 else (.95,.95,.9),1 if gold and i==n-1 else .88); c.set_line_width(13 if gold and i==n-1 else 9)
        c.move_to(*a); c.line_to(lp(a[0],b[0],f),lp(a[1],b[1],f)); c.stroke()
def alley(c,t,day=0,warm=0):
    a=mix((.05,.06,.16),(.98,.55,.32),day); b=mix((.12,.11,.28),(1,.78,.5),day)
    g=C.LinearGradient(0,0,0,1300); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); c.set_source(g); c.paint()
    r=np.random.default_rng(3)
    for i in range(40): c.arc(r.uniform(0,W),r.uniform(0,480),r.uniform(1.5,4),0,2*pi); rgb(c,(1,1,1),(1-day)*(.4+.4*sin(t*3+i))); c.fill()
    wc=mix((.15,.16,.27),(.42,.27,.27),max(day*.8,warm)); rgb(c,wc); c.rectangle(270,520,900,770); c.fill()
    rgb(c,mix(wc,INK,.35)); c.set_line_width(4)
    for j in range(11):
        y=520+j*70; c.move_to(270,y); c.line_to(1100,y); c.stroke()
        for i in range(7): x=270+i*140+70*(j%2); c.move_to(x,y); c.line_to(x,y+70); c.stroke()
    rgb(c,mix(wc,(1,1,1),.2)); c.rectangle(250,496,900,28); c.fill()
    # arena edge at left, glowing gold
    g=C.LinearGradient(0,0,260,0); g.add_color_stop_rgba(0,1,.8,.2,.38); g.add_color_stop_rgba(1,1,.8,.2,0); c.set_source(g); c.rectangle(0,480,260,820); c.fill()
    rgb(c,mix(COL['talent'],INK,.35)); c.rectangle(-20,AT,46,FL-AT); c.fill(); rgb(c,(1,1,1)); c.rectangle(26,AT,10,FL-AT); c.fill()
    g=C.LinearGradient(0,FL-25,0,H); g.add_color_stop_rgb(0,*mix((.13,.13,.22),(.4,.24,.24),day)); g.add_color_stop_rgb(.5,.03,.03,.07); c.set_source(g); c.rectangle(0,FL-25,W,H); c.fill()
def dust(c,x,y,u):
    if 0<=u<.5:
        for i in range(9): a=(i-4)*55*(.4+out(u/.5)*1.3); c.arc(x+a,y-30*sin(pi*u/.5),26*(1-u/.5)+1,0,2*pi); rgb(c,(.7,.7,.8),.55*(1-u/.5)); c.fill()
def land(c,t,x1,th=1):   # thrown in from arena, slides to x1; lands at .3s
    u=cl(t/.3)
    if u<1: fig(c,'work',lp(-150,x1,u),lp(980,FL-10,u*u),FLY,-1,S0,'hurt',rot=-5.2*(1-u)-1.5,thick=th)
    else: fig(c,'work',x1,FL+62-10*sin(pi*cl((t-.3)/.15)),FLY,-1,S0,'hurt',rot=-1.5,thick=th)
def lab(c,a,u,y=300,z=190,col=(1,1,1)): pop(c,a,540,y,z,u,col)
# ---------- scenes (start beat, fn)
E1=[(1,'money','luck','p',(20,30,25,25)),(2,'talent','work','k',(20,30,31,19)),(3,'luck','money','p',(27,23,31,19)),(4,'work','talent','p',(27,23,26,24)),(5,'money','talent','k',(27,29,20,24)),(5.5,'talent','work','p',(27,29,24,20)),
(6.5,'talent','money','p',(27,23,30,20)),(7,'luck','money','k',(33,17,30,20)),(8,'talent','work','p',(33,17,36,14)),(9,'money','luck','p',(25,25,36,14)),(9.5,'work','talent','p',(25,25,34,16)),(10.5,'talent','work','k',(25,25,40,10)),(11,'luck','money','p',(28,22,40,10)),(12,'talent','work','p',(28,22,45,5)),(13,'talent','work','k',(28,22,50,0),1.7),(14.5,'money','luck','p',(22,28,50,0))]
def s1(c,t):
    bg(c,t); c.save(); shake(c,t,[(e[0]*B,(26 if len(e)>5 else 7)) for e in E1])
    fight(c,E1,t,(25,25,25,25),exo={'work':'hurt'} if 10.5<t/B<13 else {},gone={'work':13})
    flyout(c,'work',t-13*B,950,1); c.restore()
    if t<13*B: txt(c,'WHO GETS',540,235,120,ol=18); k=1+.06*math.exp(-((t/B)%1)*5); c.save(); c.translate(540,440); c.scale(k,k); txt(c,'100%?',0,0,210,COL['talent'],1,24); c.restore()
    else: lab(c,'HARD WORK: OUT',t-13*B,330,170,COL['work'])
def s2(c,t):
    b=t/B; alley(c,t); 
    f=cl((t-3.4*B)/.16); tally(c,1 if f>0 else 0,frac=f)
    if b<1.7: c.save(); shake(c,t,[(.3,18)]); land(c,t,560); c.restore(); dust(c,560,FL,t-.3)
    elif b<2.7: u=(b-1.7); fig(c,'work',lp(520,300,sm(u*.9)),FL,CROUCH+(G-CROUCH)*sm(u*1.6-.2),1,S0,'tired')
    elif b<4.6: fig(c,'work',lp(290,300,1),FL,keys([(0,STAND),(.25,DRAW),(.45,DRAW+np.array([0,0,0,0,0,50,0,0,0,0,0,0])),(.7,STAND)],t-2.7*B),1,S0,'angry')
    else: u=t-4.6*B; fig(c,'work',300-650*u-300*u*u,FL,run(t),-1,S0,'angry')
    if b<2.6: lab(c,'ROUND 1: LOST',t-.3,300,170)
    else: lab(c,'+1%',t-3.4*B,310,260,COL['work'])
RN=[(2,1),(7,4),(19,9),(34,15)]
def s3(c,t):
    k=min(3,int(t/(2*B))); u=t-k*2*B; n,p=RN[k]; bg(c,t)
    q=(100-p)/100; base=(22,28,50,0); ev=[(1,'work','talent','p',(22*q,28*q,50*q,p),.6+.15*k),(1.75,'talent','work','k',base,1.2)]
    c.save(); shake(c,u,[(1*B,8+4*k),(1.75*B,20)])
    pc=pcs(ev,u,base); th=1+.07*k
    ev2=ev+[(.35,'money','luck','p',base),(1.2,'luck','money','p',(22*q,28*q,50*q,p))]; ev2.sort(key=lambda e:e[0])
    if u<.5*B:
        fight(c,ev2,u,base,skip=('work',)); fig(c,'work',lp(1250,955,out(u/(.5*B))),FL,run(t,3),-1,S0,'angry',thick=th)
    else: fight(c,ev2,u,base,gone={'work':1.75},thick={'work':th}); flyout(c,'work',u-1.75*B,955,1,thick=th)
    c.restore(); lab(c,f'ROUND {n}',u,300,210)
def coins(c,x,y,u,n,seed,d=1):
    r=np.random.default_rng(seed)
    for i in range(n):
        v=r.uniform(300,1000)*d; w=r.uniform(-900,-300); X=x+v*u; Y=min(FL-8,y+w*u+1500*u*u)
        c.save(); c.translate(X,Y); c.scale(abs(cos(u*9+i))*.8+.2,1); c.arc(0,0,19,0,2*pi); fs(c,(1,.85,.25),5); c.restore()
def s4(c,t):
    b=t/B; bg(c,t)
    if b<4:
        ev=[(1,'luck','money','p',(27,24,49,0)),(3,'money','luck','k',(0,45,55,0),1.6)]; c.save(); shake(c,t,[(B,8),(3*B,24)])
        fight(c,ev,t,(22,28,50,0),skip=('work','luck') if 1.6<b<3 else ('work',),gone={'luck':3})
        if 1.6<b<3:  # dice head spins to a bad roll
            x=AX+135; fig(c,'luck',x,FL,bob(BLK,t),1,S0,'shock',roll=(1-out((b-1.6)/1.1))*16)
        flyout(c,'luck',t-3*B,180,-1); c.restore(); lab(c,'LUCK RAN OUT',t-1.6*B,320,190,COL['luck'])
    elif b<8:
        b-=4;u=t-4*B; sh=[1,.86,.7,.5][min(3,int(b+.02))]
        ev=[(k,'money','talent','p',q) for k,q in((.5,(0,52,48,0)),(1,(0,48,52,0)),(1.5,(0,43,57,0)),(2,(0,34,66,0)),(2.5,(0,22,78,0)))]+[(3.2,'talent','money','k',(0,0,100,0),1.5)]
        c.save(); shake(c,u,[(3.2*B,22)]); X,_=fight(c,ev,u,(0,45,55,0),skip=('work','luck'),scl={'money':sh},gone={'money':3.2},exo={'money':'tired'} if b>2.2 else {})
        for k in(.5,1,1.5,2,2.5): 
            v=u-k*B
            if 0<=v<1.2: coins(c,X['money']+60,FL-240*sh,v,7,int(k*10))
        flyout(c,'money',u-3.2*B,120,-1,s=S0*.5); c.restore(); lab(c,'MONEY RAN OUT',t-6*B,320,190,COL['money'])
    else:
        b-=8;u=t-8*B; arena(c,(0,0,100,0),t)
        if b<1.2: fig(c,'talent',540,FL,bob(UP,t,14),1,S0*1.1,'happy',cr=u>.25)
        else:
            q=sm((b-1.2)/.8); fig(c,'talent',540,FL,UP+(SLEEP-UP)*q,1,S0*1.1,'happy' if q<.8 else 'sleep',cr=True)
            for i in range(3):
                v=(b-2-i*.5)/2
                if 0<v<1: txt(c,'Z',600+i*50+90*v,960-230*v,60+50*v,(1,1,1),1-v)
        if u<.25: c.save(); c.translate(545,lp(500,905,(u/.25)**2)); crown(c); c.restore()
        lab(c,'TALENT GOT LAZY',u-1.9*B,320,190,COL['talent'])
def s5(c,t):
    b=t/B
    if b<2: n=35+int(b*2); c_=.0
    elif b<9: n=int(lp(39,96,((b-2)/7)**1.25))
    elif b<10: n=98
    else: n=99
    day=0 if b<2 or b>9 else .5-.5*cos((b-2)/7*3*2*pi)
    alley(c,t,day); f=cl((b-10)*2.2); tally(c,n,frac=f if b>=10 else 1); th=1.22+.02*b
    if b<2: land(c,t,600,1.2); dust(c,600,FL,t-.3)
    elif b<6.6:
        v=.5+.5*cos(2*pi*(b-2)); c.save(); y=FL-26; x=360; k=S0
        # push-up: custom straight body
        col=COL['work']; dk=mix(col,INK,.32); hy=lp(62,122,v)*1.25; sx,sy=x+255,y-hy; fx_,fy=x-20,y-4; px,py=lp(fx_,sx,.52),lp(fy,sy,.52)
        for dx,kk in((14,dk),(0,col)):
            m,e=ik((sx+dx,sy),(sx+dx+6,y+8),62,1); 
            if dx: line(c,[(sx+dx,sy),m,e],kk,25)
        line(c,[(px,py),(fx_,fy)],col,25); line(c,[(px,py),(sx,sy)],col,31); m,e=ik((sx,sy),(sx+6,y+8),62,1); line(c,[(sx,sy),m,e],col,25); c.arc(*e,20,0,2*pi); fs(c,col,5)
        c.translate(sx+66,sy-34); c.scale(S0,S0); c.rotate(.25); c.arc(0,0,48,0,2*pi); fs(c,col); face(c,'angry',1,0); c.translate(0,-14); helmet(c); c.restore()
        for i in range(3):
            q=((b*1.0+i/3)%1); c.arc(x+350+i*22,y-130+110*q,6*(1-q)+2,0,2*pi); rgb(c,(.6,.85,1),.9); c.fill()
    elif b<9: 
        u=t-6.6*B; v=u%(1.2*B); land(c,v,560,1.35); dust(c,560,FL,v-.3)
    else:
        u=t-9*B; q=sm(u/.5); 
        if b>10.6:
            for i in range(16): z=(t*1.8+i*.37)%1; c.arc(855+90*sin(i*2.4),FL-20-430*z,(1-z)*20+1,0,2*pi); rgb(c,(1,.5+.4*(1-z),.15),.55*(1-z)); c.fill()
        p=keys([(0,CROUCH),(.35,STAND),(.55,DRAW),(.85,DRAW),(1.05,P(0,0,.05,0,(20,60),(-20,62)))],u); fig(c,'work',855,FL,p,1 if b<11.2 else -1,S0,'tired' if b<10 else 'angry',thick=1.45)
    pop(c,f'ROUND {n}',540,300,220,t if b<2 else 1,(1,1,1) if b<10 else COL['work'])
    if b>10.4: pop(c,'LOST. AGAIN.',540,440,90,t-10.4*B,(1,1,1),14)
E6=[(2,'talent','work','b',(0,0,86,14)),(3,'work','talent','p',(0,0,76,24),1.1),(4,'talent','work','b',(0,0,75,25)),(4.75,'work','talent','p',(0,0,67,33),1),(5.25,'work','talent','p',(0,0,60,40),1),(6,'work','talent','k',(0,0,50,50),1.3)]
def s6(c,t):
    b=t/B; bg(c,t,mix((.10,.11,.24),(.34,.08,.05),sm(b/12))); th={'work':1.45}
    c.save(); z=1+.16*sm((b-10)/2.6)*(b<13.2); c.translate(540,1000); c.scale(z,z); c.translate(-540,-1000)
    if b<1.4:
        arena(c,(0,0,lp(100,88,back(t/.25)),max(.01,lp(0,12,back(t/.25)))),t); shake(c,t,[(.02,18)])
        fig(c,'talent',lp(540,470,0),FL,SLEEP+(G-SLEEP)*sm((b-.5)/.6),1,S0,'sleep' if b<.4 else 'shock',cr=True); fig(c,'work',lp(1200,950,out(t/.3)),FL,G,-1,S0,'angry',thick=1.45)
    elif b<7: shake(c,t,[(e[0]*B,12) for e in E6]); fight(c,E6,t,(0,0,88,12),skip=('luck','money'),thick=th,cr='talent' if b<6 else None,exo={'work':'angry'})
    elif b<8.2:
        X=arena(c,(0,0,50,50),t); fig(c,'talent',290,FL,bob(TIR,t,10),1,S0,'tired'); fig(c,'work',790,FL,bob(G,t),-1,S0,'angry',thick=1.45)
        for i in range(3): q=(b*1.3+i/3)%1; c.arc(330+i*30,FL-300+170*q,8*(1-q)+2,0,2*pi); rgb(c,(.6,.85,1)); c.fill()
    elif b<12:
        q=[(8.2,50),(9,58),(9.8,46),(10.4,40),(11,32),(11.5,27),(12,24)]; v=np.interp(b,[a for a,_ in q],[a for _,a in q])+.7*sin(t*60)
        arena(c,(0,0,v,100-v),t); e=AX+AW*v/100; j=3*sin(t*75); shake(c,t,[(8.2*B,14)]); w=sm((b-8.2)*4)
        fig(c,'talent',e-185-j,FL,PSH,1,S0,'hurt' if b>10 else 'angry'); fig(c,'work',e+185+j,FL,PSH,-1,S0,'angry',thick=1.45)
        burst(c,e,FL-215,(t*3%1)*.12,(1,1,1),.35,int(t*20)); 
    else:
        u=t-13.1*B; hs=u if u<0 else max(0,u-.14)   # hit-stop
        v=24 if u<.14 else 24*(1-out((u-.14)/.22)); arena(c,(0,0,max(v,0),100-v),t); shake(c,t,[(13.1*B,42)])
        x0=AX+AW*.24
        if u<.14: fig(c,'talent',x0-90,FL-(0 if u<0 else 25),bob(TIR,t) if u<0 else REC,1,S0,'tired' if u<0 else 'hurt')
        elif hs<.9: fig(c,'talent',x0-90-560*hs,FL-25-1700*hs+900*hs*hs,FLY,1,S0,'hurt',rot=-10*hs)
        env=sm((u+.45)/.4); wx=lp(x0+225,x0+85,env)
        if u>.55: wx=lp(x0+85,540,sm((u-.55)/.45))
        fig(c,'work',wx,FL-(30*sin(pi*cl(u/.5)) if u>0 else 0),keys(UPP,hs if u>0 else u) if hs<.7 else bob(UP,t,14),-1,S0*(1+.1*sm((u-.5)/.4)),'angry' if u<.6 else 'happy',thick=1.45)
        burst(c,x0-70,FL-320,u*.55 if u>0 else -1,COL['work'],2.4,5)
        if u>.5:
            r=np.random.default_rng(1)
            for i in range(60): w=u-.5; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-500,0)+w*r.uniform(700,1300)); c.rotate(w*8+i); rgb(c,list(COL.values())[i%5]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
    c.restore()
    if b<7: lab(c,'ROUND 100',t,300,230,COL['work'])
    elif b<12.9: pop(c,'ONE',540,240,130,t-8.2*B); pop(c,'MORE.',540,400,190,t-9.2*B,COL['work'])
    elif t-13.1*B>.3: lab(c,'100%',t-13.1*B-.3,310,330,COL['work'])
    u=t-13.1*B
    if 0<=u<.1: rgb(c,(1,1,1),.85*(1-u/.1)); c.paint()
def s7(c,t):
    b=t/B; alley(c,t,.55,.6); f=cl((b-1.6)*2.6); tally(c,100 if f>0 else 99,frac=f if f>0 else 1,gold=f>0)
    kx=430; ks=.74
    # kid
    if b>=5:
        u=t-5*B
        if b<10.6: kp=SIT.copy(); kp[3]=.45 if b<8.2 else 0; kid=('sad' if b<9.2 else 'happy')
        else: kp=keys([(0,SIT),(.35,STAND),(.5,UP),(9,UP)],t-10.6*B); kp=bob(kp,t,10); kid='happy'
        land_=cl(u/.3); 
        if land_<1: fig(c,'kid',lp(-100,kx,land_),lp(900,FL-10,land_**2),FLY,-1,S0*ks,'hurt',rot=-5*(1-land_)-1.2,hat=False)
        else: fig(c,'kid',kx,FL,kp,1,S0*ks,kid,hat=b>=9.2)
        dust(c,kx,FL,u-.3)
        if b>10.6: f2=cl((b-11.6)*3); 
    d=1 if b<4.4 else -1; x=855; ex='happy'; hat=b<8.2; p=STAND
    if b<3: p=keys([(0,STAND),(1.3*B,DRAW),(2.1*B,DRAW),(2.8*B,STAND)],t); ex='angry' if b<2.2 else 'happy'
    elif b>=6.4: x=lp(855,640,sm((b-6.4)/1.5))
    if 6.4<=b<7.9: p=run(t,1.5); p[2]=.1
    if b>=7.9: 
        TO=P(0,0,.05,0,(38,-66),(-14,86)); GV=P(4,34,.5,-.1,(88,8),(-14,80),(40,0),(-34,0)); p=keys([(0,STAND),(.16,TO),(.62,GV),(.9,GV),(1.2,STAND)],t-7.9*B)
    fig(c,'work',x,FL,p,d,S0,ex,hat=hat,thick=1.45)
    if 8.2<=b<9.2: q=sm(b-8.2); c.save(); c.translate(lp(590,kx+4,q),lp(FL-355,FL-222,q)-50*sin(pi*q)); c.scale(lp(S0,S0*ks,q),lp(S0,S0*ks,q)); helmet(c); c.restore()
    if b<5: pop(c,'HE LOST',540,215,130,t-.1); pop(c,'99 TIMES.',540,380,210,t-1*B,COL['work'])
    elif b<9.4: lab(c,'ROUND 1: LOST',t-5*B-.3,310,165)
    else: pop(c,'KEEP GOING.',540,300,200,t-9.4*B,COL['work']); 
    if b>=11: pop(c,'FOLLOW FOR ROUND 2',540,1480,84,t-11*B,(1,1,1),14)
SC=[(0,s1),(16,s2),(22,s3),(30,s4),(43,s5),(55.0,s6),(72,s7)]; END=88
def cur(b):
    for i in range(len(SC)-1,-1,-1):
        if b>=SC[i][0]-1e-9: return i
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B; i=cur(b); t0=SC[i][0]*B; u=t-t0; TR=.17; blur=0
    if i and u<TR:
        e=out(u/TR); d=1 if i in(1,4,6) else -1
        c.save(); c.translate(-d*W*e,0); c.rectangle(0,0,W,H); c.clip(); SC[i-1][1](c,t0-1e-3-SC[i-1][0]*B); c.restore()
        c.save(); c.translate(d*W*(1-e),0); c.rectangle(0,0,W,H); c.clip(); SC[i][1](c,u); c.restore(); blur=int(150*(1-e))
    else: SC[i][1](c,u)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    if blur>3: a=cv2.blur(a,(blur,1))
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(95,95,95,0)); q=cv2.GaussianBlur(q,(0,0),9); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.5))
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

def madface(c,ex,t=None):
    """MADNESS: spiral eyes (X when dead), wide jagged grin"""
    import time
    c.set_line_cap(C.LINE_CAP_ROUND)
    for e in(-1,1):
        x=8+e*18
        c.arc(x,-4,15,0,2*pi); rgb(c,(1,1,.85)); c.fill()
        rgb(c,INK); c.set_line_width(4)
        if ex=='dead': c.move_to(x-9,-13); c.line_to(x+9,5); c.move_to(x+9,-13); c.line_to(x-9,5); c.stroke(); continue
        for k in range(18): a=k*.7*e; r=1+k*.75; c.line_to(x+r*cos(a),-4+r*sin(a))
        c.stroke()
    if ex=='dead': c.move_to(-6,28); c.line_to(22,28); rgb(c,INK); c.set_line_width(5); c.stroke(); return
    c.move_to(-20,16)
    for i in range(9): c.line_to(-20+i*6.5,16+(10 if i%2 else 0)+(8 if ex in('angry','happy') else 0)*sin(pi*i/8))
    c.line_to(36,16); c.close_path(); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(4); c.stroke()
def splat(c,x,y,u,s=1,seed=0):
    """cartoon blood: burst of red drops at u=0, then a pool that stays"""
    if u<0: return
    r=np.random.default_rng(seed)
    k=min(1,u/.15); c.save(); c.translate(x,y); c.scale(s,s*.35)
    c.move_to(70*k,0)
    for i in range(1,17): a=i*pi/8; q=(70 if i%2 else 45)*k*r.uniform(.8,1.2); c.line_to(q*cos(a),q*sin(a))
    c.close_path(); rgb(c,(.75,.02,.08)); c.fill(); c.restore()
    if u<.7:
        for i in range(14):
            a=r.uniform(-pi,0); v_=r.uniform(250,600)*s; c.arc(x+cos(a)*v_*u,y+sin(a)*v_*u+900*u*u,r.uniform(5,11)*s*(1-u/.7)+.5,0,2*pi); rgb(c,(.85,.05,.1)); c.fill()
def ghost(c,x,y,u,s=1):
    """soul floats up after a death"""
    if not 0<=u<2.2: return
    a=.75*(1-cl((u-1.6)/.6)); c.save(); c.translate(x+18*sin(u*5),y-u*260); c.scale(s,s)
    c.move_to(-34,30); c.curve_to(-40,-60,40,-60,34,30); c.line_to(22,18); c.line_to(11,30); c.line_to(0,18); c.line_to(-11,30); c.line_to(-22,18); c.close_path()
    rgb(c,(1,1,1),a); c.fill(); rgb(c,INK,a)
    for e in(-1,1): c.arc(e*12,-14,5,0,2*pi); c.fill()
    c.restore()
