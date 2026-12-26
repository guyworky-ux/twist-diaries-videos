# COUNTRY BATTLE 03: Latin America  Mexico vs Colombia vs Argentina vs Brazil  (Short, 1080x1920, 128 BPM)
# R1 hydropower share (Colombia beats giant Brazil, Mexico out by 3.75 s), R2 Copa America titles (leader Colombia falls),
# R3 COMEBACK: Mexico drops back in, coastline (Argentina falls from the lead), FINAL solar share (Brazil wins its FIRST round).
import sys, os, subprocess, math, numpy as np, cairocffi as C, cv2
from country import *
import country
_lay=country.layout
def layout(xs,alive,gap=262): return _lay(xs,alive,gap,lo=AX+165,hi=AX+AW-165)
country.layout=layout
WHO=['mex','col','arg','bra']
F={'mex':dict(load('MEX',keep=.02),name='MEXICO',col=(.88,.16,.22)),
   'col':dict(load('COL',keep=.02,box=220),name='COLOMBIA',col=(1,.82,.12)),
   'arg':dict(load('ARG',keep=.02,box=270),name='ARGENTINA',col=(.48,.76,1)),
   'bra':dict(load('BRA',keep=.02,box=235),name='BRAZIL',col=(.16,.72,.32))}
# ---------------- DATA (never edit numbers for the story)
HYDRO=dict(mex=8.054,col=69.17,arg=17.14,bra=51.78)    # hydropower, % of electricity 2025, Our World in Data energy dataset (Ember)
COPA=dict(col=1,arg=16,bra=9)                           # Copa America titles, all time to 2024 (CONMEBOL)
COAST=dict(mex=9330,arg=4989,bra=7491)                  # coastline km, CIA World Factbook
SOLAR=dict(mex=7.379,bra=11.81)                         # solar, % of electricity 2025, Our World in Data energy dataset (Ember)
def share(d,alive): s=sum(d[k] for k in alive); return [100*d[k]/s if k in alive else 0 for k in WHO]
R1=share(HYDRO,WHO); R1b=share(HYDRO,['col','arg','bra'])
R2=share(COPA,['col','arg','bra']); R2b=share(COPA,['arg','bra'])
R3=share(COAST,['mex','arg','bra']); R3b=share(COAST,['mex','bra'])
R4=share(SOLAR,['mex','bra'])
EQ=[25]*4; EQ3=[100/3,0,100/3,100/3]   # equal start (staging), like every first round
V1={k:f'{v:.0f}% HYDRO' for k,v in HYDRO.items()}
V2={k:f'{v} TITLE'+('S' if v!=1 else '') for k,v in COPA.items()}
V3={k:f'{v:,} KM' for k,v in COAST.items()}
V4={k:f'{v:.1f}% SOLAR' for k,v in SOLAR.items()}
# ---------------- events  (beats; 128 BPM, B = 0.469 s)
E1=hits(0,5.5,[('col','mex'),('bra','arg'),('col','bra'),('col','mex'),('arg','mex'),('col','mex')],EQ,R1,'pupkpk')
KO1=(8,'col','mex','k',R1b,1.9)
E2=hits(14,19.5,[('arg','col'),('bra','col'),('arg','bra'),('arg','col'),('bra','col'),('arg','col')],R1b,R2,'pkpupk')
KO2=(22,'arg','col','u',R2b,1.9)
E3=hits(27.5,33,[('mex','arg'),('bra','arg'),('mex','bra'),('mex','arg'),('bra','arg'),('mex','arg')],EQ3,R3,'kppukp')
KO3=(35.5,'mex','arg','k',R3b,1.9)
E4=hits(41,47.5,[('mex','bra'),('bra','mex'),('mex','bra'),('bra','mex'),('bra','mex'),('bra','mex')],R3b,R4,'pbpkpu')
KO4=(50,'bra','mex','k',[0,0,0,100],2.2)
SC=[0,12.5,25.5,39,53]; END=68
BAR='WAIT FOR BRAZIL...'
# ---------------- new specials
def dam(c,u,x,col=(.35,.7,1)):
    """hydropower: a pipe opens above x and a torrent pours down with a splash; u seconds (0..1.2)"""
    if not 0<=u<1.2: return
    a=1-cl((u-.9)/.3); y1=lp(AT+20,FL-40,out(u/.25)); w=70*a+4
    rr(c,x-90,AT-10,180,70,20); fs(c,(.55,.58,.66),6)
    g=C.LinearGradient(x-w,0,x+w,0); g.add_color_stop_rgba(0,.25,.55,.95,.85*a); g.add_color_stop_rgba(.5,.75,.92,1,.95*a); g.add_color_stop_rgba(1,.25,.55,.95,.85*a)
    c.rectangle(x-w,AT+55,2*w,y1-AT-55); c.set_source(g); c.fill()
    for i in range(7): c.move_to(x-w+20*i+(u*900)%20,AT+60); c.line_to(x-w+20*i+(u*900)%20,y1); rgb(c,(1,1,1),.35*a); c.set_line_width(3); c.stroke()
    if u>.2:
        r=np.random.default_rng(int(x))
        for i in range(26):
            an=r.uniform(-pi_+.2,-.2); sp=r.uniform(250,700); v=u-.2; X=x+math.cos(an)*sp*v; Y=FL-40+math.sin(an)*sp*v+900*v*v
            if Y<FL+30: c.arc(X,Y,r.uniform(6,16)*a+.1,0,2*pi_); rgb(c,mix(col,(1,1,1),.4),a); c.fill()
def trophy(c,u,x,seed=0,n=7):
    """titles / cups: golden trophies pop up around x, spin and fly; u seconds (0..1.5)"""
    if not 0<=u<1.5: return
    r=np.random.default_rng(seed); a=1-cl((u-1.2)/.3)
    for i in range(n):
        k=back(cl((u-i*.06)/.3))*r.uniform(.7,1.1)
        if k<=0: continue
        X=x+r.uniform(-260,260); Y=FL-260-r.uniform(0,380)-u*120
        c.save(); c.translate(X,Y); c.scale(k*math.cos(u*5+i),k)
        c.move_to(-40,-50); c.line_to(40,-50); c.curve_to(40,10,20,25,0,28); c.curve_to(-20,25,-40,10,-40,-50); c.close_path(); fs(c,(1,.83,.2),5)
        for s_ in(-1,1): c.arc(s_*44,-28,16,0,2*pi_); rgb(c,INK,a); c.set_line_width(7); c.stroke()
        c.rectangle(-8,28,16,22); fs(c,(1,.75,.15),4); rr(c,-30,48,60,16,5); fs(c,(.6,.35,.15),4)
        c.restore()
def sun(c,u,x):
    """solar: a sun drops in above x and fires beams down on it; u seconds (0..1.5)"""
    if not 0<=u<1.5: return
    a=min(1,u/.12)*(1-cl((u-1.2)/.3)); y=lp(AT-200,AT+330,out(u/.3))
    c.save(); c.move_to(x-70,y); c.line_to(x+70,y); c.line_to(x+260,FL+40); c.line_to(x-260,FL+40); c.close_path()
    g=C.LinearGradient(0,y,0,FL); g.add_color_stop_rgba(0,1,.95,.4,.6*a); g.add_color_stop_rgba(1,1,.85,.2,.08*a); c.set_source(g); c.fill(); c.restore()
    c.save(); c.translate(x,y); c.scale(.72,.72); c.rotate(u*2.5)
    for i in range(12):
        c.save(); c.rotate(i*pi_/6); c.move_to(-14,-95); c.line_to(0,-150-10*math.sin(u*14+i)); c.line_to(14,-95); c.close_path(); rgb(c,(1,.65,.1),a); c.fill(); c.restore()
    c.arc(0,0,85,0,2*pi_); rgb(c,(1,.88,.25),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(7); c.stroke(); c.restore()
    c.save(); c.translate(x,y); c.scale(.72,.72); face(c,'happy',1,False); c.restore()
def drip(c,u,x):
    """final gag: a bucket of water lands on the winner; u seconds (0..1.4)"""
    if not 0<=u<1.4: return
    a=1-cl((u-1.1)/.3)
    for i in range(30):
        r=np.random.default_rng(i); X=x+r.uniform(-120,120); Y=lp(FL-700,FL,cl((u-r.uniform(0,.25))/.4))
        c.save(); c.translate(X,Y); c.move_to(0,-22); c.curve_to(14,-2,12,14,0,14); c.curve_to(-12,14,-14,-2,0,-22); rgb(c,(.45,.75,1),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(3); c.stroke(); c.restore()
# ---------------- helpers
def posx(ev,tb,p0,gone={},keep=(),enter={},gap=262):
    """x of every fighter on stage at beat tb (no drawing): same maths as fight()"""
    pc=pcs(ev,tb*B,p0); x=AX; xs=[]
    for p in pc: w=AW*p/100; xs.append((x,x+w)); x+=w
    alive=[(n not in gone or tb<gone[n]) and (pc[i]>.05 or n in keep) or n in enter for i,n in enumerate(WHO)]
    L=layout(xs,alive,gap); return {WHO[i]:x for i,x in L.items()}
def stat_label(c,t,a,b,col,b0,z=150):
    pop(c,a,540,215,120,t-b0*B,(1,1,1),18); pop(c,b,540,370,z,t-(b0+.5)*B,col,20)
def ko_label(c,t,a,b,col,b0):
    pop(c,a,540,225,170,t-b0*B,col,22)
    if b: pop(c,b,540,390,100,t-(b0+.8)*B,(1,1,1),16)
def bar(c,s=BAR):
    """CaseOh-style fixed teaser bar between the labels and the arena"""
    c.select_font_face('Anton'); c.set_font_size(54); e=c.text_extents(s); w=e[2]+60
    rr(c,540-w/2,462,w,78,18); rgb(c,(1,1,1)); c.fill(); txt(c,s,540,519,54,INK)
def s1(c,t):
    b=t/B; bg(c,t,(.05,.12,.24)); c.save(); shake(c,t,[(e[0]*B,7) for e in E1]+[(KO1[0]*B,30),(5.5*B,18)])
    X,pc=fight(c,F,WHO,E1+[KO1],t,EQ,gone={'mex':KO1[0]},vals=V1,va=t-6*B,S=1.18,gap=225)
    for k in (1.5,3.5,5.5):
        if 'col' in X: dam(c,t-k*B,X['col'])
    dam(c,t-4.5*B,X.get('bra',700))
    flyout(c,F,'mex',t-KO1[0]*B,posx(E1+[KO1],KO1[0]-.01,EQ,gap=225)['mex'],-1,1.18); stamp(c,t-KO1[0]*B,'OUT!',540,1000); c.restore()
    if b<KO1[0]:
        txt(c,'WHO GETS 100%?',540,190,104,(1,.8,.12),1,16)
        pop(c,'ROUND 1: HYDROPOWER',540,320,84,t-.3,(1,1,1),14); pop(c,'% OF ELECTRICITY',540,415,66,t-.6,(.55,.85,1),12)
    else: ko_label(c,t,'MEXICO OUT!','8% VS 69% HYDRO',F['mex']['col'],KO1[0])
    bar(c)
def s2(c,t):
    b=t/B+SC[1]; T=t+SC[1]*B; bg(c,T,(.2,.15,.05)); c.save(); shake(c,T,[(e[0]*B,7) for e in E2]+[(KO2[0]*B,30)])
    def tr(c,xs): x=(xs[2][0]+xs[2][1])/2; trophy(c,T-15*B,x); trophy(c,T-18.5*B,x,seed=4,n=9)
    X,pc=fight(c,F,WHO,E2+[KO2],T,R1b,gone={'mex':0,'col':KO2[0]},vals=V2,va=T-20*B,S=1.3,gap=255,keep=('col',),under=tr)
    flyout(c,F,'col',T-KO2[0]*B,posx(E2+[KO2],KO2[0]-.01,R1b,{'mex':0},('col',),gap=255)['col'],-1,1.3); stamp(c,T-KO2[0]*B,'OUT!',540,1000); c.restore()
    if b<KO2[0]: stat_label(c,T,'ROUND 2','COPA AMERICA TITLES',(1,.85,.3),SC[1],118)
    else: ko_label(c,T,'COLOMBIA OUT!','FROM 50% TO OUT',F['col']['col'],KO2[0])
    bar(c)
def s3(c,t):
    b=t/B+SC[2]; T=t+SC[2]*B; bg(c,T,(.04,.16,.22)); c.save(); shake(c,T,[(e[0]*B,7) for e in E3]+[(KO3[0]*B,30),(26.6*B,26)])
    ent=b<27.5
    X,pc=fight(c,F,WHO,E3+[KO3],T,EQ3,gone={'col':0,'arg':KO3[0]},vals=V3,va=T-33.6*B,S=1.3,gap=255,skip=('mex',) if b<26.6 else (),enter={'mex':1} if ent else {})
    if b<26.6:   # Mexico falls back into the arena
        u=cl((b-25.5)/1.1); cfig(c,F,'mex',X.get('mex',230),lp(-300,FL,u*u),FLY if u<1 else G,1,1.3,'angry')
    dust(c,X.get('mex',230),FL,T-26.6*B)
    for k in(28,31.5):
        if 'mex' in X: wave(c,T-k*B,X['mex']-80,1)
    flyout(c,F,'arg',T-KO3[0]*B,posx(E3+[KO3],KO3[0]-.01,EQ3,{'col':0},gap=255)['arg'],1,1.3); stamp(c,T-KO3[0]*B,'OUT!',540,1000); c.restore()
    if b<26.6: pop(c,'WAIT...',540,300,170,T-25.6*B,(1,1,1),22)
    elif b<29.5: pop(c,'MEXICO',540,215,130,T-26.6*B,F['mex']['col'],20); pop(c,'IS BACK!',540,370,130,T-27*B,(1,1,1),20)
    elif b<KO3[0]: stat_label(c,T,'ROUND 3','COASTLINE',(.45,.85,1),29.5)
    else: ko_label(c,T,'ARGENTINA OUT!','4,989 KM OF COAST',F['arg']['col'],KO3[0])
    bar(c)
def s4(c,t):
    b=t/B+SC[3]; T=t+SC[3]*B; bg(c,T,(.24,.12,.04)); c.save(); shake(c,T,[(e[0]*B,8) for e in E4]+[(KO4[0]*B,40)])
    X,pc=fight(c,F,WHO,E4+[KO4],T,R3b,gone={'col':0,'arg':0,'mex':KO4[0]},vals=V4,va=T-48*B)
    for k in(42.5,46):
        if 'bra' in X: sun(c,T-k*B,X['bra'])
    flyout(c,F,'mex',T-KO4[0]*B,posx(E4+[KO4],KO4[0]-.01,R3b,{'col':0,'arg':0})['mex'],-1); c.restore()
    if b<44.5: stat_label(c,T,'FINAL','SOLAR POWER',(1,.85,.2),SC[3])
    elif b<KO4[0]: pop(c,"BRAZIL'S FIRST",540,215,120,T-44.5*B,(1,1,1),18); pop(c,'ROUND WIN?',540,370,130,T-45*B,F['bra']['col'],18)
    else: ko_label(c,T,'MEXICO OUT!','7.4% VS 11.8% SOLAR',F['mex']['col'],KO4[0])
    bar(c)
def s5(c,t):
    b=t/B+SC[4]; T=t+SC[4]*B; bg(c,T,(.05,.2,.12)); arena(c,F,WHO,[0,0,0,100])
    cfig(c,F,'bra',540 if b<61 else 640,FL,bob(UP,T,12),1,1.4,'happy' if b<61.6 else 'hurt',cr=b>53.6)
    if b<53.6: u=T-53*B; c.save(); c.translate(545,lp(300,FL-560,cl(u/.28)**2)); crown(c); c.restore()
    if b>=61:   # Colombia sneaks back in and soaks the champion
        x=lp(-200,240,out(cl((b-61)/1.0))); cfig(c,F,'col',x,FL,bob(UP,T,8),1,1.15,'angry'); dam(c,T-61.4*B,640); drip(c,T-62.6*B,640)
    r=np.random.default_rng(2)
    for i in range(60):
        w=T-53*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,.85,.1),(.1,.6,.3),(.15,.3,.75)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
    if b<57: pop(c,'BRAZIL',540,215,130,T-53*B,(1,1,1),18); pop(c,'100%',540,400,230,T-53.5*B,(1,.85,.1),24)
    elif b<61: pop(c,'NEVER WON A ROUND',540,215,104,T-57*B,(1,1,1),16); pop(c,'...UNTIL THE FINAL',540,370,110,T-57.8*B,F['bra']['col'],16)
    else: pop(c,'COLOMBIA: STILL',540,215,104,T-61.5*B,F['col']['col'],16); pop(c,'#1 IN HYDRO',540,370,110,T-62.3*B,(.55,.85,1),16)
    if b>=64.5: pop(c,'FOLLOW FOR ROUND 2',540,1490,66,T-64.5*B,(1,1,1),12)
SCN=[(SC[i],f) for i,f in enumerate((s1,s2,s3,s4,s5))]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    i=max(k for k in range(len(SCN)) if b>=SCN[k][0]-1e-9); t0=SCN[i][0]*B; u=t-t0; TR=.17; blur=0
    if i and u<TR:
        e=out(u/TR); d=-1
        c.save(); c.translate(-d*W*e,0); c.rectangle(0,0,W,H); c.clip(); SCN[i-1][1](c,t0-1e-3-SCN[i-1][0]*B); c.restore()
        c.save(); c.translate(d*W*(1-e),0); c.rectangle(0,0,W,H); c.clip(); SCN[i][1](c,u); c.restore(); blur=int(150*(1-e))
    else: SCN[i][1](c,u)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    if blur>3: a=cv2.blur(a,(blur,1))
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(95,95,95,0)); q=cv2.GaussianBlur(q,(0,0),9); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.5))
if __name__=='__main__':
    if sys.argv[1]=='data':
        for n,r in (('R1 hydro',R1),('R1b',R1b),('R2 copa',R2),('R2b',R2b),('R3 coast',R3),('R3b',R3b),('R4 solar',R4)): print(n,[round(x,2) for x in r])
    elif sys.argv[1]=='still':
        ims=[cv2.resize(draw(float(x)*B),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=6
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    elif sys.argv[1]=='big':
        cv2.imwrite(sys.argv[2],draw(float(sys.argv[3])*B))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
