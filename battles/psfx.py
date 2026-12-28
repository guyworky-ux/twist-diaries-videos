# sound for pat01.py (Patience Never Threw A Punch): hits, misses (whoosh only), thunder on every lightning, rain bed,
# freeze before the one punch (sound drops out + heartbeat), bell + sparkle on the win, low thunder + heartbeat on the cliffhanger.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
from pat01 import EV,KO1,KO3,RUSH,LT,CH,MISS,D,D1
B=60/128; END=72; N=int(END*B*SR); o=np.zeros((2,N))
def thunder(d=2.2): t=T(d); n=F(nz(d),[30,900],'band'); return np.tanh(n*np.exp(-t*2.2)*(1+2*np.exp(-t*12))*2.2)*.8
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)
def rainbed(d): t=T(d); return F(nz(d),[1500,9000],'band')*.08+F(nz(d),[200,900],'band')*.05
put(rainbed(48*B),0,1)
put(bell(),0,.4)
for i,e in enumerate(EV):
    if e is KO3: continue
    p=-.35 if i%2 else .35
    if e[5]<.01: put(whoosh(.3,400,3000),e[0]-.2,.8,p)
    else: put(whoosh(.18),e[0]-.33,.35,p); put(punch(1.25 if e[3]=='k' else 1),e[0],.75*min(1.4,e[5]+.3),p)
for k in LT: put(thunder(2.4 if k<58 else 3.2),k,.75)
put(boom(.9),KO1[0],.95); [put(coin(),KO1[0]+.12+i*.18,.5) for i in range(8)]; put(fall(),KO1[0]+.1,.6)
for k in range(8): put(step(),RUSH[0]+k*(RUSH[1]-RUSH[0])/8,.9)
put(fall(.8),RUSH[1]+.1,.75); put(boom(.8),RUSH[1]+1.2,.5)
put(cackle(),1,.5); put(cackle(),15,.5); put(cackle(1.2),RUSH[0],.6)
o[:,int(CH[0]*B*SR):int(43.2*B*SR)]*=.1
put(beat_(),42.7,.9); put(beat_(),43.05,.7)
for k in range(6): put(step(),43.2+k*.23,1)
put(whoosh(.4,300,2500),CH[1]-.45,.8)
put(boom(1.3),CH[1],1.2); put(punch(.8),CH[1],1.1); put(fall(),CH[1]+.2,.6)
put(bell(),48,.55); put(bell(1500,.8),48.3,.4); put(sparkle(),48.6,.6)
for k in(53,54): put(whoosh(.2),k-.3,.35)
for k in range(8): put(beat_(),59+k*1.0,.6-.03*k)
put(bell(1300,1),66,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('psfx.wav',SR,o.T.astype(np.float32))
