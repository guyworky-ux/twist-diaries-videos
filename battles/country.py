# COUNTRY FIGHTERS for "Who Gets 100%?" country battles.
# A fighter = the country's real outline (Natural Earth 50m, ne.json) filled with its flag (flag-icons 4x3 svg),
# with the face(), arms and legs of battles/v.py.  Import this from a film file (see c01.py).
import json, math, io, numpy as np, cairocffi as C, cairosvg, cv2
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union, polylabel
import v
from v import (W,H,FPS,B,INK,cl,sm,out,back,lp,mix,rgb,P,G,keys,PUN,KIC,UPP,RE,BLK,FLY,UP,STAND,TIR,SLEEP,
               ik,line,rr,fs,face,crown,txt,pop,burst,bg,shake,dust,bob)
AX,AW,AT,FL,AB=40,1000,560,1300,1420
_geo={}
def load(a3,keep=.004,box=200,iso=None):
    """outline of ADM0_A3 code, projected (lon*cos lat0, -lat), fitted to a box of `box` units, centred on 0,0"""
    for g in json.load(open('ne.json'))['features']:
        p=g['properties']
        if p['ADM0_A3']==a3: geo=shape(g['geometry']); iso=iso or p['ISO_A2_EH'].lower(); break
    ps=list(geo.geoms) if geo.geom_type=='MultiPolygon' else [geo]
    lat0=unary_union(ps).centroid.y; k=math.cos(math.radians(lat0))
    ps=[Polygon([(x*k,-y) for x,y in q.exterior.coords]) for q in ps]
    m=max(q.area for q in ps); ps=[q.simplify(.01) for q in ps if q.area>keep*m]
    u=unary_union(ps); x0,y0,x1,y1=u.bounds; s=box/max(x1-x0,y1-y0); cx,cy=(x0+x1)/2,(y0+y1)/2
    rings=[np.array([((x-cx)*s,(y-cy)*s) for x,y in q.exterior.coords]) for q in ps]
    big=max(ps,key=lambda q:q.area); pl=polylabel(big,tolerance=.01)
    return dict(rings=rings,w=(x1-x0)*s,h=(y1-y0)*s,face=((pl.x-cx)*s,(pl.y-cy)*s),iso=iso)
_fl={}
def flagpat(iso):
    if iso not in _fl:
        png=cairosvg.svg2png(url=f'flags/{iso}.svg',output_width=480,output_height=360); _fl[iso]=C.ImageSurface.create_from_png(io.BytesIO(png))
    return _fl[iso]
def opath(c,o):
    for r in o['rings']:
        c.move_to(*r[0]); [c.line_to(*q) for q in r[1:]]; c.close_path()
def body(c,o,ex='angry',fo=(0,0),fz=1):
    """outline filled with flag, ink border, face; local units, centred"""
    c.set_line_join(C.LINE_JOIN_ROUND); opath(c,o); rgb(c,INK); c.set_line_width(16); c.stroke_preserve()
    rgb(c,(1,1,1)); c.set_line_width(7); c.stroke_preserve(); c.save(); c.clip()
    su=flagpat(o['iso']); sx=max(o['w']/480,o['h']*1.0/360)*1.02; c.translate(-240*sx,-180*sx); c.scale(sx,sx); c.set_source_surface(su,0,0); c.paint(); c.restore(); c.new_path()
    fx,fy=o['face'][0]+fo[0],o['face'][1]+fo[1]; c.save(); c.translate(fx,fy); c.scale(fz,fz)
    # white eye patches so the face reads on any flag
    for e in(-1,1):
        c.save(); c.translate(8+e*17,-2); c.scale(1,1.3); c.arc(0,0,17,0,2*pi_); c.restore(); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(4); c.stroke()
    c.arc(8,25,13,0,2*pi_); rgb(c,(1,1,1),.0); c.fill()
    face(c,ex,1,False); c.restore()
pi_=math.pi
def cfig(c,F,k,x,y,p,d=1,s=1.0,ex='angry',rot=0,cr=False,thick=1):
    """F: dict key->fighter (outline dict + col). Returns head-top point."""
    o=F[k]; col=o['col']; dk=mix(col,INK,.32); c.save(); c.translate(x,y)
    c.save(); rgb(c,(0,0,0),.35); c.scale(85*s,13*s)
    if not rot: c.arc(p[0]/90*d,0,1,0,2*pi_); c.fill()
    c.restore(); c.scale(s*d,s)
    if rot: c.translate(0,-170); c.rotate(rot); c.translate(0,170)
    pe=(p[0],-92+p[1]); L=p[2]+p[3]*.5; sh=(pe[0]+70*math.sin(L),pe[1]-70*math.cos(L)); bc=(pe[0]+(o['h']/2-4)*math.sin(L),pe[1]-(o['h']/2-4)*math.cos(L))
    w=19*thick
    def arm(q,kk): m,e=ik(sh,(sh[0]+q[0]*1.15,sh[1]+q[1]*1.15),55,1); line(c,[sh,m,e],kk,w); c.arc(*e,16*thick,0,2*pi_); fs(c,kk,5)
    def leg(q,kk):
        m,e=ik(pe,(q[0],q[1]-8),54,-1); line(c,[pe,m,e],kk,w); c.save(); c.translate(e[0]+7,e[1]); c.scale(1.5,.8); c.arc(0,0,14,0,2*pi_); c.restore(); fs(c,kk,5)
    arm(p[6:8],dk); leg(p[10:12],dk); leg(p[8:10],dk)
    c.save(); c.translate(*bc); c.rotate(L*.7); c.scale(d,1); body(c,o,ex,o.get('fo',(0,0)),o.get('fz',1))
    if cr: c.translate(0,-o['h']/2-10); c.rotate(.12); crown(c)
    c.restore(); arm(p[4:6],dk); c.restore()
def arena(c,F,who,pc,vals=None,va=0):
    c.save(); rr(c,AX,AT,AW,AB-AT,34); c.clip(); x=AX; xs=[]
    for n,p in zip(who,pc):
        w=AW*p/100; k=F[n]['col']
        if w>.5:
            g=C.LinearGradient(0,AT,0,AB); g.add_color_stop_rgb(0,*mix(k,INK,.74)); g.add_color_stop_rgb(.86,*mix(k,INK,.42)); g.add_color_stop_rgb(.862,*mix(k,INK,.12)); g.add_color_stop_rgb(1,*mix(k,INK,.3))
            c.rectangle(x,AT,w+1,AB-AT); c.set_source(g); c.fill()
            z=min(118,w*.34)
            if z>17: txt(c,f'{round(p)}%',x+w/2,AT+38+z,z,mix(k,(1,1,1),.45))
            if vals and va>0 and vals.get(n):
                s=vals[n]; c.select_font_face('Anton'); c.set_font_size(54); zz=min(54,54*(w-14)/max(1,c.text_extents(s)[2]))
                if zz>14: pop(c,s,x+w/2,AT+70+z+zz*.7,zz,va,(1,1,1),max(4,zz*.22))
            z=min(46,w*.16)
            if z>13: txt(c,F[n]['name'],x+w/2,AB-48+z*.4,z,INK)
        xs.append((x,x+w)); x+=w
    for a,b in xs[1:]:
        if AX+3<a<AX+AW-3: c.rectangle(a-5,AT,10,AB-AT); rgb(c,(1,1,1)); c.fill()
    c.restore(); rr(c,AX,AT,AW,AB-AT,34); rgb(c,(1,1,1)); c.set_line_width(10); c.stroke(); return xs
def pcs(ev,t,p0):
    p=np.array(p0,float)
    for e in ev:
        if t>=e[0]*B: q=np.array(e[4],float); p=p+(q-p)*cl(back((t-e[0]*B)/.22),0,1.06)
    p=np.maximum(p,0); return p*100/p.sum()
def layout(xs,alive,gap=262,lo=AX+125,hi=AX+AW-125):
    ks=[i for i in range(len(xs)) if alive[i]]; X=np.array([cl((xs[i][0]+xs[i][1])/2,lo,hi) for i in ks],float)
    for it in range(60):
        for j in range(len(X)-1):
            ov=gap-(X[j+1]-X[j])
            if ov>0: X[j]-=ov/2; X[j+1]+=ov/2
        X=np.clip(X,lo,hi)
    return {i:x for i,x in zip(ks,X)}
def fight(c,F,who,ev,t,p0,gone={},skip=(),exo={},vals=None,va=0,cr=None,S=1.35,enter={},gap=262,keep=(),under=None):
    """ev: (beat, attacker, victim, kind p/k/u/b, new pcs over who, power). gone: key->beat of KO (fly out drawn by caller)."""
    pc=pcs(ev,t,p0); xs=arena(c,F,who,pc,vals,va)
    if under: under(c,xs)
    alive=[(n not in gone or t<gone[n]*B) and (pc[i]>.05 or n in keep) or n in enter for i,n in enumerate(who)]
    L=layout(xs,alive,gap); X={who[i]:x for i,x in L.items()}; ord_=[]
    for i,n in enumerate(who):
        if n not in X or n in skip: continue
        p=bob(G,t+i*.13); x=X[n]; ex='angry'; top=0
        o=[e for e in ev if n in(e[1],e[2]) and e[1] in X and e[2] in X]; near=min(o,key=lambda e:abs(t-e[0]*B)) if o else None
        d=1 if x<540 else -1
        if near: other=near[2] if near[1]==n else near[1]; d=1 if X[other]>x else -1
        for e in o:
            u=t-e[0]*B
            if e[1]==n and -.22<u<.3:
                p=keys(KIC if e[3]=='k' else UPP if e[3]=='u' else PUN,u); r=(170 if e[3]=='k' else 205)*S
                env=sm((u+.2)/.2) if u<0 else 1-sm((u-.09)/.2); x=lp(X[n],X[e[2]]-d*r,env); top=1
            elif e[2]==n and 0<=u<.36:
                if e[3]=='b': p=keys([(0,BLK),(.2,BLK),(.36,G)],u)
                else: p=keys(RE,u); ex='hurt'
                x=X[n]-d*26*math.sin(pi_*cl(u/.3))
        ord_.append((top,n,x,p,d,exo.get(n,ex)))
    for top,n,x,p,d,ex in sorted(ord_,key=lambda q:q[0]): cfig(c,F,n,x,FL,p,d,S,ex,cr=cr==n)
    for k,e in enumerate(ev):
        u=t-e[0]*B
        if 0<=u<.6 and e[2] in X and e[1] in X:
            d=1 if X[e[2]]>X[e[1]] else -1; pw=e[5] if len(e)>5 else .8
            burst(c,X[e[2]]-d*40,FL-(250 if e[3]!='k' else 215),u,F[e[1]]['col'],pw,k)
    return X,pc
def flyout(c,F,k,u,x0,d,s=1.35,ex='hurt'):
    if 0<=u<1.1: cfig(c,F,k,x0+d*1500*u,FL-60-1000*u+1400*u*u,FLY,-d,s,ex,rot=-9*u*d)
def hits(b0,b1,pairs,a,bb,kinds='ppkpup'):
    """events from b0 to b1 (beats) moving pcs from a to bb monotonically (last hit lands exactly on bb)"""
    n=len(pairs); ev=[]
    for i,(x,y) in enumerate(pairs):
        u=(i+1)/n; q=[lp(p,q_,1-(1-u)**1.6) for p,q_ in zip(a,bb)]; ev.append((lp(b0,b1,i/max(1,n-1)),x,y,kinds[i%len(kinds)],q,.7+.5*(i==n-1)))
    return ev
# ---------- SPECIAL MOVES: one per stat, so every round LOOKS different (added after "boring" feedback 2026-12-24)
def wave(c,u,x0,d=1,col=(.35,.75,1),h=420):
    """coastline / ocean stats: a cartoon wave rolls across the arena from x0 in direction d; u = seconds since start (0..1.1)"""
    if not 0<=u<1.1: return
    q=out(u/.8); a=1-cl((u-.8)/.3); front=x0+d*1250*q; c.save(); rr(c,AX,AT,AW,AB-AT,34); c.clip()
    c.move_to(x0-d*60,FL+60)
    for i in range(0,61):
        k=i/60; x=lp(x0-d*60,front,k); y=FL-h*a*(k**1.6)*(1+.08*math.sin(k*20+u*9)); c.line_to(x,y)
    c.curve_to(front+d*40,FL-h*a-60,front+d*120,FL-h*a+40,front+d*20,FL-h*a*.55); c.line_to(front,FL+60); c.close_path()
    g=C.LinearGradient(0,FL-h,0,FL); g.add_color_stop_rgba(0,*mix(col,(1,1,1),.35),.95*a); g.add_color_stop_rgba(1,*mix(col,INK,.3),.95*a); c.set_source(g); c.fill_preserve(); rgb(c,(1,1,1),a); c.set_line_width(9); c.stroke()
    r=np.random.default_rng(4)
    for i in range(22):
        x=front-d*r.uniform(0,260); y=FL-h*a*r.uniform(.5,1.05); c.arc(x,y-30*math.sin(u*12+i),r.uniform(7,20)*a+.1,0,2*pi_); rgb(c,(1,1,1),.9*a); c.fill()
    c.restore()
def money(c,u,x,seed=0,n=26,w=500):
    """money stats: bills and coins rain over x; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    r=np.random.default_rng(seed)
    for i in range(n):
        X=x+r.uniform(-w/2,w/2)+40*math.sin(u*6+i); Y=AT-80+r.uniform(-300,0)+u*r.uniform(700,1100); 
        if Y>FL: continue
        c.save(); c.translate(X,Y); c.rotate(math.sin(u*5+i)*.8)
        if i%3: rr(c,-46,-24,92,48,6); fs(c,(.45,.85,.45),4); txt(c,'$',0,13,36,(.1,.35,.1))
        else: c.scale(abs(math.cos(u*9+i))*.8+.2,1); c.arc(0,0,22,0,2*pi_); fs(c,(1,.85,.25),4)
        c.restore()
def crowd(c,u,x0,d,col,n=14,seed=1):
    """population stats: a crowd of tiny people runs in from x0 and shoves; u seconds (0..1.4)"""
    if not 0<=u<1.4: return
    r=np.random.default_rng(seed); a=1-cl((u-1.1)/.3)
    for i in range(n):
        x=x0+d*(-300+u*900*r.uniform(.8,1.2)-i*28); y=FL-r.uniform(0,40); k=r.uniform(.95,1.25)
        c.save(); c.translate(x,y); c.scale(k*d,k); ph=u*16+i
        for s_ in(-1,1): c.move_to(0,-60); c.line_to(s_*18*math.sin(ph),0); 
        c.move_to(0,-60); c.line_to(0,-120); c.move_to(0,-105); c.line_to(30,-95+10*math.sin(ph)); c.move_to(0,-105); c.line_to(-20,-80)
        rgb(c,INK,a); c.set_line_width(16); c.stroke_preserve(); rgb(c,col,a); c.set_line_width(9); c.stroke()
        c.arc(0,-140,20,0,2*pi_); rgb(c,col,a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(5); c.stroke(); c.restore()
def stamp(c,u,s='OUT!',x=540,y=980,col=(.95,.15,.2)):
    """knock-out stamp slammed over the arena; u seconds (0..1.2)"""
    if not 0<=u<1.2: return
    k=lp(3,1,out(u/.12)); a=1-cl((u-.9)/.3); c.save(); c.translate(x,y); c.rotate(-.18); c.scale(k,k)
    c.select_font_face('Anton'); c.set_font_size(230); e=c.text_extents(s); rr(c,-e[2]/2-40,-150,e[2]+80,200,26); rgb(c,col,a*.25); c.fill_preserve(); rgb(c,col,a); c.set_line_width(16); c.stroke()
    txt(c,s,0,30,230,col,a,0); c.restore()

def zap(c,u,x,col=(1,.95,.3),seed=0):
    """electricity / energy stats: a lightning bolt strikes x from the sky, white flash; u seconds (0..0.7)"""
    if not 0<=u<.7: return
    a=1-cl(u/.7); r=np.random.default_rng(seed+int(u*30)); y=AT+5; pts=[(x+r.uniform(-60,60),y)]
    while y<FL-150: y+=r.uniform(70,130); pts.append((x+r.uniform(-70,70),y))
    pts.append((x,FL-150))
    if u<.08: c.rectangle(0,0,W,H); rgb(c,(1,1,.85),.45*(1-u/.08)); c.fill()
    for w,k in((46,col),(16,(1,1,1))):
        c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; rgb(c,k,a); c.set_line_width(w*a+1); c.set_line_join(C.LINE_JOIN_MITER); c.stroke()
    for i in range(10):
        an=i*.63+u*3; d=60+260*out(u/.4); c.move_to(x+math.cos(an)*d*.4,FL-150+math.sin(an)*d*.3); c.line_to(x+math.cos(an)*d,FL-150+math.sin(an)*d*.6)
        rgb(c,col,a); c.set_line_width(8); c.stroke()
def notes(c,u,x,col=(1,.85,.3),seed=3):
    """music / song contest stats: spotlight from above on x and music notes flying up; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    a=min(1,u/.15)*(1-cl((u-1.3)/.3)); c.save(); c.move_to(x-60,AT-160); c.line_to(x+60,AT-160); c.line_to(x+230,FL+40); c.line_to(x-230,FL+40); c.close_path()
    g=C.LinearGradient(0,AT-160,0,FL); g.add_color_stop_rgba(0,1,1,.85,.55*a); g.add_color_stop_rgba(1,1,1,.85,.05*a); c.set_source(g); c.fill(); c.restore()
    r=np.random.default_rng(seed)
    for i in range(14):
        X=x+r.uniform(-330,330)+40*math.sin(u*5+i); Y=FL-80-u*r.uniform(500,900); k=r.uniform(.8,1.3)
        c.save(); c.translate(X,Y); c.scale(k,k); c.rotate(.3*math.sin(u*6+i)); aa=a*(1-cl((FL-80-Y)/900))
        c.save(); c.translate(0,0); c.scale(1.3,1); c.arc(0,0,16,0,2*pi_); c.restore(); rgb(c,col,aa); c.fill_preserve(); rgb(c,INK,aa); c.set_line_width(4); c.stroke()
        c.rectangle(16,-70,7,70); rgb(c,col,aa); c.fill_preserve(); rgb(c,INK,aa); c.set_line_width(3); c.stroke()
        if i%2: c.move_to(23,-70); c.curve_to(45,-60,50,-40,38,-25); rgb(c,col,aa); c.set_line_width(8); c.stroke()
        c.restore()
def trees(c,u,x0,x1,seed=5,n=7):
    """forest stats: pine trees shoot up out of the floor between x0 and x1; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    r=np.random.default_rng(seed); a=1-cl((u-1.3)/.3)
    for i in range(n):
        x=lp(x0,x1,(i+.5)/n)+r.uniform(-20,20); h=r.uniform(200,300)*back(cl((u-i*.05)/.3)); 
        if h<=1: continue
        c.save(); c.translate(x,FL+40)
        c.rectangle(-14,-50,28,50); rgb(c,(.45,.28,.12),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(5); c.stroke()
        for k in range(3):
            y0=-40-h*k*.28; w=lp(110,50,k/2); c.move_to(-w,y0); c.line_to(0,y0-h*.45); c.line_to(w,y0); c.close_path()
            rgb(c,mix((.12,.55,.25),(.3,.8,.35),k/2),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(6); c.stroke()
        c.restore()
def hearts(c,u,x,seed=7,n=16):
    """happiness stats: smileys and hearts burst up from x; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    r=np.random.default_rng(seed); a=1-cl((u-1.2)/.4)
    for i in range(n):
        an=r.uniform(-2.6,-.5); sp=r.uniform(500,900); X=x+math.cos(an)*sp*u; Y=FL-200+math.sin(an)*sp*u+500*u*u; k=r.uniform(.7,1.2)*out(cl(u/.2))
        c.save(); c.translate(X,Y); c.scale(k,k)
        if i%2:
            c.move_to(0,18); c.curve_to(-50,-14,-24,-52,0,-26); c.curve_to(24,-52,50,-14,0,18); rgb(c,(1,.3,.45),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(5); c.stroke()
        else:
            c.arc(0,0,30,0,2*pi_); rgb(c,(1,.85,.2),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(5); c.stroke()
            for e in(-1,1): c.arc(e*10,-7,4,0,2*pi_); rgb(c,INK,a); c.fill()
            c.arc(0,2,16,.3,pi_-.3); rgb(c,INK,a); c.set_line_width(4); c.stroke()
        c.restore()
