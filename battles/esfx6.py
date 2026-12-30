# sound for esc06.py (Who Escapes The Frozen Lake?), 130 BPM grid, sfx only (his song "Murder In My Mind" goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
from esc06 import HOLES,BREAK,RUN,END
B=60/130; N=int(END*B*SR); o=np.zeros((2,N))
def put(x,b,g=1,p=0):
    i=int(b*B*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
def icecrack(): t=T(.4); return np.tanh(F(nz(.4),[1500,9000],'band')*np.exp(-t*18)*3)*.8+np.sin(2*np.pi*np.cumsum(3000*np.exp(-t*9)+400)/SR)*np.exp(-t*12)*.3
def splashs(d=.8): t=T(d); return np.tanh((F(nz(d),[300,5000],'band')*np.exp(-t*6)+F(nz(d),[60,300],'band')*np.exp(-t*10)*1.5)*2)*.9
def step_s(): t=T(.16); return F(nz(.16),[400,4000],'band')*np.exp(-t*25)*1.1
def glub(): t=T(.5); return sum(np.sin(2*np.pi*np.cumsum(300+500*((t*6+k/3)%1))/SR)*(((t*6+k/3)%1)<.3) for k in range(3))*np.exp(-t*3)*.25
def wind_(d): t=T(d); return F(nz(d),[300,1500],'band')*(1+.5*np.sin(2*np.pi*.3*t))*.18
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)
put(wind_(END*B),0,1)
for k in(0,1,2,7.5,8,8.5): put(thud(),k,.6); put(icecrack(),k+.05,.5)
put(cackle(),.5,.4); put(cackle(),7.5,.35)
for k in np.arange(1,5.5,.5): put(step(),k,.5)
for k in np.arange(6,13,.5): put(whoosh(.2,1500,5000),k,.25,.3)
for hx,hw,hb in HOLES: put(icecrack(),hb-.2,.9); put(splashs(),hb,1.0); put(glub(),hb+1,.6)
put(boom(.6),HOLES[0][1]*0+HOLES[0][2],.4); [put(coin(),HOLES[0][2]+.1+i*.2,.35) for i in range(5)]
put(whoosh(.5,300,2500),13,.6)
for k in np.arange(2,26.5,1): 
    if 11<=k<14 or 19.5<=k<22: continue
    put(step_s(),k,.45,-.3)
for k in(13.5,21.5): put(thud(),k,.7)
put(icecrack(),BREAK-.3,1.0); put(icecrack(),BREAK,1.0); put(rumble(1.5),BREAK,.9); put(boom(1.2),BREAK,.9); put(icecrack(),BREAK+.6,.7)
o[:,int((RUN[0]-1.5)*B*SR):int(RUN[0]*B*SR)]*=.12
put(beat_(),RUN[0]-1.2,.9); put(beat_(),RUN[0]-.6,.8)
for k in range(14):
    bb=RUN[0]+k*.33
    if bb<RUN[1]: put(splashs(.3),bb,.55,.3*(-1)**k)
put(whoosh(.6,300,3000),RUN[0],.7); put(cackle(1.2),RUN[1],.6)
put(bell(),RUN[1]+.2,.55); put(sparkle(),RUN[1]+.5,.55)
put(whoosh(1.0,200,1500),48,.6); put(rumble(2.5),49,.5)
for k in range(8): put(beat_(),50+k*1.0,.55-.03*k)
put(bell(1300,1),58,.3)
for i in range(4): put(chime(1200+200*i),.25+i*.5,.45,(-.4,.4)[i%2]); put(whoosh(.15),.15+i*.5,.25)
put(bell(1500,.6),54,.35); put(bell(1800,.6),54.5,.35)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('esfx6.wav',SR,o.T.astype(np.float32))
