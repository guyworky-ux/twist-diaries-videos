# COUNTRY BATTLE 02: Nordic battle  Denmark vs Iceland vs Norway vs Sweden vs Finland  (Short, 1080x1920, 128 BPM)
# Round 1 electricity per person (tiny Iceland wins, Denmark out by 3.8 s), Round 2 Eurovision wins (leader Iceland drops to 0),
# Round 3 forest cover (Finland overtakes, Norway out), Final happiness score (Finland by 0.51 points).
import sys, os, subprocess, math, numpy as np, cairocffi as C, cv2
from country import *
WHO=['den','isl','nor','swe','fin']
F={'den':dict(load('DNK',keep=.05),name='DENMARK',col=(.90,.12,.22)),
   'isl':dict(load('ISL',keep=.02),name='ICELAND',col=(.20,.40,.95)),
   'nor':dict(load('NOR',keep=.5,box=250),name='NORWAY',col=(.85,.20,.25)),
   'swe':dict(load('SWE',keep=.02,box=250),name='SWEDEN',col=(1,.80,.10)),
   'fin':dict(load('FIN',keep=.02,box=250),name='FINLAND',col=(.55,.78,1))}
F['nor']['col']=(.95,.45,.20)   # keep Norway and Denmark apart on screen
# ---------------- DATA (never edit numbers for the story)
ELEC=dict(den=5865.410,isl=48423.500,nor=28172.797,swe=16229.858,fin=14695.645)   # kWh per person, 2024, Our World in Data energy dataset (Ember / Energy Institute)
EURO=dict(den=3,isl=0,nor=3,swe=7,fin=1)                                         # Eurovision Song Contest wins, all time to 2026 (Bulgaria won 2026)
FOREST=dict(den=None,isl=None,nor=33.2475087160623,swe=68.5884057259312,fin=74.1546052631579)  # forest, % of land area, World Bank 2024
HAPPY=dict(swe=7.255,fin=7.764)                                                  # World Happiness Report 2026 life evaluation (2023-2025)
def share(d,alive): s=sum(d[k] for k in alive); return [100*d[k]/s if k in alive else 0 for k in WHO]
R1=share(ELEC,WHO); R1b=share(ELEC,['isl','nor','swe','fin'])
R2=share(EURO,['isl','nor','swe','fin']); R2b=share(EURO,['nor','swe','fin'])
R3=share(FOREST,['nor','swe','fin']); R3b=share(FOREST,['swe','fin'])
R4=share(HAPPY,['swe','fin'])
V1={k:f'{round(v):,} KWH' for k,v in ELEC.items()}
V2={k:f'{v} WIN'+('S' if v!=1 else '') for k,v in EURO.items()}
V3={k:f'{v:.0f}% TREES' for k,v in FOREST.items() if v}
V4={k:f'{v:.3f}' for k,v in HAPPY.items()}
EQ=[20]*5
# ---------------- events  (beats; 128 BPM, B = 0.469 s)
E1=hits(0,5.5,[('isl','den'),('nor','fin'),('isl','swe'),('isl','den'),('nor','den'),('isl','den')],EQ,R1,'ppkupk')
KO1=(8,'isl','den','k',R1b,1.9)
E2=hits(14,19.5,[('swe','isl'),('nor','isl'),('swe','fin'),('swe','isl'),('nor','isl'),('swe','isl')],R1b,R2,'pkpupk')
KO2=(22,'swe','isl','u',R2b,1.9)
E3=hits(27.5,33,[('fin','nor'),('swe','nor'),('fin','swe'),('fin','nor'),('swe','nor'),('fin','nor')],R2b,R3,'ppkpuk')
KO3=(35.5,'fin','nor','k',R3b,1.9)
E4=hits(41,47.5,[('swe','fin'),('fin','swe'),('swe','fin'),('fin','swe'),('fin','swe'),('fin','swe')],R3b,R4,'pbpkpu')
KO4=(50,'fin','swe','k',[0,0,0,0,100],2.2)
SC=[0,12.5,25.5,39,53]; END=70
def stat_label(c,t,a,b,col,b0,z=150):
    pop(c,a,540,215,120,t-b0*B,(1,1,1),18); pop(c,b,540,370,z,t-(b0+.5)*B,col,20)
def ko_label(c,t,a,b,col,b0):
    pop(c,a,540,225,170,t-b0*B,col,22)
    if b: pop(c,b,540,390,100,t-(b0+.8)*B,(1,1,1),16)
def xcol(pc,i): return AX+AW*(sum(pc[:i])+pc[i]/2)/100
def s1(c,t):
    b=t/B; bg(c,t,(.06,.08,.2)); c.save(); shake(c,t,[(e[0]*B,7) for e in E1]+[(KO1[0]*B,30),(5.5*B,18)])
    X,pc=fight(c,F,WHO,E1+[KO1],t,EQ,gone={'den':KO1[0]},vals=V1,va=t-6*B,S=1.0,gap=186)
    if 'isl' in X:
        for k in (1.5,3.5,5.5): zap(c,t-k*B,X['isl'],seed=int(k))
    flyout(c,F,'den',t-KO1[0]*B,AX+110,-1,1.0); stamp(c,t-KO1[0]*B,'OUT!',540,1000); c.restore()
    if b<KO1[0]:
        txt(c,'WHO GETS 100%?',540,190,104,(1,.8,.12),1,16)
        pop(c,'ROUND 1: ELECTRICITY',540,320,84,t-.3,(1,1,1),14); pop(c,'PER PERSON',540,420,70,t-.6,(1,.95,.4),12)
    else: ko_label(c,t,'DENMARK OUT!','5,865 VS 48,424 KWH',F['den']['col'],KO1[0])
def s2(c,t):
    b=t/B+SC[1]; T=t+SC[1]*B; bg(c,T,(.16,.07,.22)); c.save(); shake(c,T,[(e[0]*B,7) for e in E2]+[(KO2[0]*B,30)])
    def nt(c,xs): x=(xs[3][0]+xs[3][1])/2; notes(c,T-13.6*B,x); notes(c,T-17.5*B,x,seed=9)
    X,pc=fight(c,F,WHO,E2+[KO2],T,R1b,gone={'den':0,'isl':KO2[0]},vals=V2,va=T-20*B,S=1.18,gap=225,keep=('isl',),under=nt)
    flyout(c,F,'isl',T-KO2[0]*B,AX+125,-1,1.18); stamp(c,T-KO2[0]*B,'OUT!',540,1000); c.restore()
    if b<KO2[0]: stat_label(c,T,'ROUND 2','EUROVISION WINS',(1,.55,.9),SC[1],130)
    else: ko_label(c,T,'ICELAND: 0 WINS!','FROM 45% TO OUT',F['isl']['col'],KO2[0])
def s3(c,t):
    b=t/B+SC[2]; T=t+SC[2]*B; bg(c,T,(.05,.16,.1)); c.save(); shake(c,T,[(e[0]*B,7) for e in E3]+[(KO3[0]*B,30)])
    def tr(c,xs): a,b_=xs[4]; trees(c,T-27*B,a+10,b_-10); trees(c,T-31.5*B,a+10,b_-10,seed=8,n=6)
    X,pc=fight(c,F,WHO,E3+[KO3],T,R2b,gone={'den':0,'isl':0,'nor':KO3[0]},vals=V3,va=T-33.6*B,S=1.3,gap=255,under=tr)
    flyout(c,F,'nor',T-KO3[0]*B,AX+125,-1,1.3); stamp(c,T-KO3[0]*B,'OUT!',540,1000); c.restore()
    if b<KO3[0]: stat_label(c,T,'ROUND 3','FOREST COVER',(.4,1,.5),SC[2])
    else: ko_label(c,T,'NORWAY OUT!','33% VS 74% TREES',F['nor']['col'],KO3[0])
def s4(c,t):
    b=t/B+SC[3]; T=t+SC[3]*B; bg(c,T,(.22,.15,.04)); c.save(); shake(c,T,[(e[0]*B,8) for e in E4]+[(KO4[0]*B,40)])
    X,pc=fight(c,F,WHO,E4+[KO4],T,R3b,gone={'den':0,'isl':0,'nor':0,'swe':KO4[0]},vals=V4,va=T-48*B)
    if 'fin' in X: hearts(c,T-45*B,X['fin']); hearts(c,T-47.5*B,X['fin'],seed=11)
    flyout(c,F,'swe',T-KO4[0]*B,AX+125,-1); c.restore()
    if b<44.5: stat_label(c,T,'FINAL','HAPPINESS SCORE',(1,.85,.3),SC[3])
    elif b<KO4[0]: pop(c,'CLOSEST',540,215,120,T-44.5*B,(1,1,1),18); pop(c,'ROUND YET...',540,370,130,T-45*B,(1,.85,.3),18)
    else: ko_label(c,T,'SWEDEN OUT!','BY 0.51 POINTS',F['swe']['col'],KO4[0])
def s5(c,t):
    b=t/B+SC[4]; T=t+SC[4]*B; bg(c,T,(.06,.15,.3)); arena(c,F,WHO,[0,0,0,0,100])
    cfig(c,F,'fin',540 if b<61 else 640,FL,bob(UP,T,12),1,1.45,'happy',cr=b>53.6)
    if b<53.6: u=T-53*B; c.save(); c.translate(545,lp(300,FL-560,cl(u/.28)**2)); crown(c); c.restore()
    hearts(c,T-53*B,540,seed=2,n=24)
    if b>=61:   # Sweden sneaks back in with its 7 Eurovision trophies
        x=lp(-200,250,out(cl((b-61)/1.2))); cfig(c,F,'swe',x,FL,bob(UP,T,8),1,1.2,'angry')
    r=np.random.default_rng(2)
    for i in range(60):
        w=T-53*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,1,1),(.1,.3,.8),(.55,.78,1)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
    if b<57: pop(c,'FINLAND',540,215,130,T-53*B,(1,1,1),18); pop(c,'100%',540,400,230,T-53.5*B,(1,.8,.1),24)
    elif b<61: pop(c,'HAPPIEST COUNTRY',540,215,110,T-57*B,(1,1,1),16); pop(c,'9 YEARS IN A ROW',540,370,110,T-57.8*B,(1,.85,.3),16)
    else: pop(c,'SWEDEN: 7 EUROVISIONS',540,215,96,T-61.5*B,F['swe']['col'],16); pop(c,'FINLAND: STILL SMILING',540,370,96,T-63*B,(.55,.78,1),16)
    if b>=65: pop(c,'WHO FIGHTS NEXT? FOLLOW!',540,1500,64,T-65*B,(1,1,1),12)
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
        for n,r in (('R1 elec',R1),('R1b',R1b),('R2 euro',R2),('R2b',R2b),('R3 forest',R3),('R3b',R3b),('R4 happy',R4)): print(n,[round(x,2) for x in r])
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
