# sound for tr01.py (She Never Stood Up): train clatter bed (on the beat), hits, beam clangs, Luck's jump whoosh,
# snore loop for Laziness, train horn + sound drop before the tunnel, tunnel roar, bell + sparkle on the win, brakes screech at the bridge.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
from tr01 import EV,KO1,KO2,KO3,LEAP,FRZ,DARK,passb,B1,xat
B=60/128; END=72; N=int(END*B*SR); o=np.zeros((2,N))
def clack(): t=T(.09); return F(nz(.09),[400,3000],'band')*np.exp(-t*60)*1.3+np.sin(2*np.pi*180*t)*np.exp(-t*50)*.6
def snore(): t=T(1.2); return F(nz(1.2),[90,600],'band')*np.sin(np.pi*cl_(t/1.0))**2*(1+.8*np.sin(2*np.pi*28*t))*.5
cl_=lambda x:np.clip(x,0,1)
def horn(d=1.4): t=T(d); return sum(np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*5*t)) for f in(311,370,466))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.2)*.3
def roar(d): t=T(d); return F(nz(d),[60,900],'band')*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.3)*1.4
def screechb(d=1.6): t=T(d); return np.tanh(np.sin(2*np.pi*np.cumsum(2400+300*np.sin(2*np.pi*7*t))/SR)*2)*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.4)*.35
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)
for k in range(0,END*2):                      # clickety-clack on the beat (two per beat), off inside the freeze
    b=k/2
    if FRZ[0]<=b<FRZ[1]: continue
    put(clack(),b,.35 if k%2==0 else .2,.3*(-1)**k)
for b in np.arange(0,END,2.5):
    if not (FRZ[0]<=b<DARK[1]+.3): put(snore(),b+.5,.45,-.4)
put(bell(),0,.4)
for i,e in enumerate(EV):
    p=-.35 if i%2 else .35
    put(whoosh(.18),e[0]-.33,.35,p); put(punch(1.25 if e[3]=='k' else 1),e[0],.75*min(1.4,e[5]+.3),p)
put(whoosh(.5,300,2500),KO1-.9,.6); put(clang(380),KO1,1.0); put(boom(.8),KO1,.8); [put(coin(),KO1+.1+i*.15,.45) for i in range(8)]; put(fall(),KO1+.2,.6)
pl=passb(B1,xat('luck',KO1)); put(whoosh(.35,250,2200),pl-1.1,.5)
put(whoosh(.5,250,3000),LEAP[0],.7); put(clang(300),KO2,1.0); put(boom(.8),KO2,.8); put(fall(),KO2+.2,.6)
put(cackle(),5,.3)
put(horn(1.6),36,.75); put(horn(1.2),37.6,.6)
o[:,int(FRZ[0]*B*SR):int(FRZ[1]*B*SR)]*=.08
put(beat_(),FRZ[0]+.2,.9); put(beat_(),FRZ[0]+.75,.7)
put(whoosh(.6,250,3000),FRZ[1],.7)
put(boom(1.6),KO3,1.3); put(clang(220),KO3,.9); put(fall(1.0),KO3+.2,.6)
put(roar((DARK[1]-DARK[0])*B),DARK[0],.8)
put(whoosh(.5,600,5000),DARK[1]-.3,.6)
put(bell(),48,.55); put(bell(1500,.8),48.3,.4); put(sparkle(),48.6,.6)
for k in(53,54): put(whoosh(.2),k-.3,.35)
put(screechb(2.2),59.5,.7); put(rumble(2.0),60,.7)
for k in range(8): put(beat_(),61+k*1.0,.6-.03*k)
put(bell(1300,1),66,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('trsfx.wav',SR,o.T.astype(np.float32))
