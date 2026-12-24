# COUNTRY BATTLE 01: Japan vs South Korea vs Italy vs Germany  (Short, 1080x1920)
import sys, os, subprocess, math, numpy as np, cairocffi as C, cv2
from country import *
WHO=['jpn','kor','ita','deu']
F={'jpn':dict(load('JPN',keep=.01),name='JAPAN',col=(.92,.16,.26)),
   'kor':dict(load('KOR',keep=.02),name='S. KOREA',col=(.20,.45,.98)),
   'ita':dict(load('ITA',keep=.01),name='ITALY',col=(.10,.70,.34)),
   'deu':dict(load('DEU',keep=.02),name='GERMANY',col=(1,.78,.10))}
F['jpn']['fo']=(18,-28)
# ---------------- DATA (never edit numbers for the story)
COAST=dict(jpn=29751,kor=2413,ita=7600,deu=2389)          # km, CIA World Factbook (2014 figures)
POP=dict(jpn=123366734,kor=51684564,ita=58915656,deu=83491249)  # World Bank 2025
WHS=dict(jpn=27,kor=17,ita=62,deu=55)                      # UNESCO World Heritage Sites, 2026
GDP=dict(jpn=None,kor=None,ita=2551556954100.35,deu=5050922925047.05)  # World Bank 2025, current US$
def share(d,alive): s=sum(d[k] for k in alive); return [100*d[k]/s if k in alive else 0 for k in WHO]
R1=share(COAST,WHO); R1b=share(COAST,['jpn','kor','ita'])
R2=share(POP,['jpn','kor','ita']); R2b=share(POP,['jpn','ita'])
R3=share(WHS,['jpn','ita','deu']); R3b=share(WHS,['ita','deu'])
R4=share(GDP,['ita','deu'])
V1={k:f'{v:,} KM' for k,v in COAST.items()}
V2={k:f'{v/1e6:.1f}M' for k,v in POP.items()}
V3={k:f'{v} SITES' for k,v in WHS.items()}
V4={k:f'${v/1e12:.2f}T' for k,v in GDP.items() if v}
EQ=[25]*4
# ---------------- events  (beats; 128 BPM)
E1=hits(1,12,[('jpn','kor'),('ita','deu'),('kor','ita'),('jpn','kor'),('deu','ita'),('ita','deu'),('jpn','kor'),('kor','ita'),('jpn','kor'),('ita','deu'),('jpn','kor'),('ita','deu')],EQ,R1,'ppkpup')
KO1=(15.5,'kor','deu','k',R1b,1.8)
E2=hits(22.5,31,[('kor','jpn'),('jpn','kor'),('kor','jpn'),('ita','kor'),('kor','jpn'),('ita','kor'),('kor','jpn'),('jpn','kor'),('kor','jpn'),('ita','kor')],R1b,R2,'pkpupp')
KO2=(33.5,'ita','kor','u',R2b,1.8)
R2c=[R2b[0]*.92,0,R2b[2]*.92,8]
E3=hits(42.5,51,[('ita','jpn'),('jpn','ita'),('ita','jpn'),('deu','ita'),('ita','jpn'),('ita','deu'),('ita','jpn'),('deu','ita'),('ita','jpn'),('ita','jpn')],R2c,R3,'ppkupp')
KO3=(54,'ita','jpn','k',R3b,2.0)
E4=hits(62.5,71,[('deu','ita'),('ita','deu'),('deu','ita'),('ita','deu'),('deu','ita'),('deu','ita'),('ita','deu'),('deu','ita'),('deu','ita'),('deu','ita')],R3b,R4,'pupkpp')
KO4=(73.5,'deu','ita','k',[0,0,0,100],2.2)
SC=[0,20,38,60,78]; END=96
def stat_label(c,t,a,b,col,b0):
    pop(c,a,540,215,120,t-b0*B,(1,1,1),18); pop(c,b,540,370,150,t-(b0+.5)*B,col,20)
def ko_label(c,t,a,b,col,b0):
    pop(c,a,540,225,170,t-b0*B,col,22)
    if b: pop(c,b,540,390,110,t-(b0+.8)*B,(1,1,1),16)
def s1(c,t):
    b=t/B; bg(c,t); c.save(); shake(c,t,[(e[0]*B,7) for e in E1]+[(KO1[0]*B,30)])
    X,_=fight(c,F,WHO,E1+[KO1],t,EQ,gone={'deu':KO1[0]},vals=V1,va=t-12.6*B)
    flyout(c,F,'deu',t-KO1[0]*B,915,1); c.restore()
    if b<3.2: txt(c,'WHO GETS',540,215,118,ol=18); k=1+.06*math.exp(-(b%1)*5); c.save(); c.translate(540,400); c.scale(k,k); txt(c,'100%?',0,0,200,(1,.8,.12),1,24); c.restore()
    elif b<KO1[0]: stat_label(c,t,'ROUND 1','COASTLINE',(.45,.8,1),3.2)
    else: ko_label(c,t,'GERMANY OUT!','2,389 KM VS 2,413 KM',F['deu']['col'],KO1[0])
def s2(c,t):
    b=t/B+SC[1]; T=t+SC[1]*B; bg(c,T,(.08,.14,.22)); c.save(); shake(c,T,[(e[0]*B,7) for e in E2]+[(KO2[0]*B,30)])
    fight(c,F,WHO,E2+[KO2],T,R1b,gone={'kor':KO2[0]},vals=V2,va=T-31.6*B)
    flyout(c,F,'kor',T-KO2[0]*B,lp(AX,AX+AW,R2[0]/100)+60,1); c.restore()
    if b<KO2[0]: stat_label(c,T,'ROUND 2','POPULATION',(1,.6,.3),SC[1])
    else: ko_label(c,T,'S. KOREA OUT!','51.7M VS 58.9M',F['kor']['col'],KO2[0])
DROP=39.5
def s3(c,t):
    b=t/B+SC[2]; T=t+SC[2]*B; bg(c,T,(.18,.08,.2)); c.save(); shake(c,T,[(e[0]*B,7) for e in E3]+[(KO3[0]*B,32),(DROP*B+.25,34)])
    ev=E3+[KO3]; p0=R2b
    if b<DROP+.6:
        fight(c,F,WHO,ev,T,p0,skip=())
        u=T-DROP*B
        if u>-.6: y=lp(-300,FL,cl((u+.6)/.85)**2); cfig(c,F,'deu',875,y,FLY if y<FL-5 else G,-1,1.35,'angry')
        dust(c,875,FL,u-.25)
    else:
        q=cl((b-DROP-.6)/1.5); pp=[lp(a,x,q) for a,x in zip(p0,R2c)]
        fight(c,F,WHO,ev,T,pp,gone={'jpn':KO3[0]},vals=V3,va=T-51.6*B,enter={'deu':1})
    flyout(c,F,'jpn',T-KO3[0]*B,AX+125,-1); c.restore()
    if b<DROP: stat_label(c,T,'ROUND 3','HERITAGE SITES',(1,.85,.35),SC[2]);
    elif b<42.5: pop(c,'WAIT...',540,215,120,T-DROP*B-.25,(1,1,1),18); pop(c,'GERMANY IS BACK?!',540,380,120,T-(DROP+.9)*B,F['deu']['col'],18)
    elif b<KO3[0]: stat_label(c,T,'ROUND 3','HERITAGE SITES',(1,.85,.35),42.5)
    else: ko_label(c,T,'JAPAN OUT!','THE LEADER FALLS',F['jpn']['col'],KO3[0])
def s4(c,t):
    b=t/B+SC[3]; T=t+SC[3]*B; bg(c,T,(.2,.06,.06)); c.save(); shake(c,T,[(e[0]*B,8) for e in E4]+[(KO4[0]*B,40)])
    X,_=fight(c,F,WHO,E4+[KO4],T,R3b,gone={'ita':KO4[0]},vals=V4,va=T-71.6*B)
    flyout(c,F,'ita',T-KO4[0]*B,AX+125,-1); c.restore()
    if b<KO4[0]: stat_label(c,T,'FINAL','ECONOMY (GDP)',(.4,1,.55),SC[3])
    else: ko_label(c,T,'ITALY OUT!','$5.05T VS $2.55T',F['ita']['col'],KO4[0])
def s5(c,t):
    b=t/B+SC[4]; T=t+SC[4]*B; bg(c,T,(.22,.17,.05)); arena(c,F,WHO,[0,0,0,100])
    if b<80: cfig(c,F,'deu',540,FL,bob(UP,T,14),1,1.75,'happy',cr=b>78.6)
    else: cfig(c,F,'deu',540,FL,bob(UP,T,10),1,1.75,'happy',cr=True)
    if b<78.6: u=T-78*B; c.save(); c.translate(545,lp(300,FL-620,cl(u/.28)**2)); crown(c); c.restore()
    r=np.random.default_rng(2)
    for i in range(70):
        w=T-78*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,.8,.1),(.9,.15,.2),(.05,.05,.05),(1,1,1)][i%4]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
    if b<82: pop(c,'GERMANY',540,215,130,T-78*B,(1,1,1),18); pop(c,'100%',540,400,230,T-78.5*B,(1,.8,.1),24)
    elif b<86.5: pop(c,'OUT IN ROUND 1',540,215,110,T-82*B,(1,1,1),16); pop(c,'BY 24 KM OF COAST',540,370,100,T-83.3*B,(.45,.8,1),16)
    else: pop(c,'...AND STILL',540,215,120,T-86.5*B,(1,1,1),18); pop(c,'WON IT ALL',540,390,160,T-87.5*B,(1,.8,.1),22)
    if b>=90: pop(c,'WHO FIGHTS NEXT? FOLLOW!',540,1500,64,T-90*B,(1,1,1),12)
SCN=[(0,s1),(20,s2),(38,s3),(60,s4),(78,s5)]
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
        for n,r in (('R1 coast',R1),('R1b',R1b),('R2 pop',R2),('R2b',R2b),('R3 whs',R3),('R3b',R3b),('R4 gdp',R4)): print(n,[round(x,2) for x in r])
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
