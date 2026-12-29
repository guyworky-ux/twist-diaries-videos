# sound for dis01.py (Discipline Never Jumped): hits; Discipline's jab = the SAME sample every time (snappy tick-punch);
# stomp booms + rock cracks, lava sizzle on every fall, freeze before the finisher (sound drops out + heartbeat), collapse rumble,
# bell + sparkle on the win, deep rumble + heartbeat when the volcano opens its eyes.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
from dis01 import EV,KO1,JUMP,MEGA,FRZ,FIN,JAB
B=60/128; END=72; N=int(END*B*SR); o=np.zeros((2,N))
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)
def sizzle(d=1.2): t=T(d); return F(nz(d),[2500,9000],'band')*np.exp(-t*2.5)*(.7+.3*np.sin(2*np.pi*31*t))*.9
def crack(): t=T(.35); return np.tanh(F(nz(.35),[800,6000],'band')*np.exp(-t*14)*3)*.8+F(nz(.35),[80,400],'band')*np.exp(-t*8)*1.2
t_=T(.16); JABS=np.tanh((sw(t_,420,110,40)*np.exp(-t_*28)*1.4+F(nz(.16),[1800,6000],'band')*np.exp(-t_*70)*1.5)*1.7)
def lavabed(d): t=T(d); return F(nz(d),[40,220],'band')*.25*(1+.3*np.sin(2*np.pi*.4*t))
def drone(d=4): t=T(d); return (np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*82.5*t))*np.minimum(1,t/1.5)*.35
put(lavabed(END*B),0,1)
put(bell(),0,.4)
for i,e in enumerate(EV):
    p=-.35 if i%2 else .35
    if e[1]=='discipline': put(JABS,e[0],.75,p); continue
    put(whoosh(.18),e[0]-.33,.35,p); put(punch(1.25 if e[3]=='k' else 1),e[0],.75*min(1.4,e[5]+.3),p)
put(JABS,51,.8)
put(boom(.9),KO1[0],.95); put(crack(),KO1[0]+.05,.9); [put(coin(),KO1[0]+.12+i*.18,.45) for i in range(8)]; put(fall(),KO1[0]+.2,.6); put(sizzle(),KO1[0]+1.9,.6)
for k,_ in JUMP: put(whoosh(.3,300,2000),k-1.2,.5); put(boom(.7),k,.85); put(crack(),k+.05,.7)
put(cackle(),1,.5); put(cackle(),11,.5); put(cackle(1.3),MEGA[0],.6)
put(whoosh(.5,250,3000),MEGA[0],.8); put(fall(1.2),MEGA[0]+2.2,.6)
put(boom(1.2),MEGA[1],1.1); put(crack(),MEGA[1]+.05,1); put(fall(.8),MEGA[1]+.3,.6); put(sizzle(1.6),MEGA[1]+1.9,.7)
o[:,int(FRZ[0]*B*SR):int(FRZ[1]*B*SR)]*=.1
put(beat_(),FRZ[0]+.2,.9); put(beat_(),FRZ[0]+.55,.7); put(beat_(),FRZ[0]+1.1,.8)
put(whoosh(.6,250,3000),FRZ[1],.8); put(fall(1.0),FIN-1.3,.6)
put(boom(1.6),FIN,1.3); put(crack(),FIN,1.1); put(crack(),FIN+.3,.8); put(rumble(1.8),FIN,.9); put(fall(),FIN+.3,.6); put(sizzle(1.5),FIN+1.9,.7)
put(bell(),48,.55); put(bell(1500,.8),48.3,.4); put(sparkle(),48.6,.6)
for k in(53,54): put(whoosh(.2),k-.3,.35)
put(rumble(3.0),58,.9); put(drone(6),59,.8)
for k in range(8): put(beat_(),60+k*1.0,.6-.03*k)
put(bell(1300,1),66,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('dsfx.wav',SR,o.T.astype(np.float32))
