# sound for esc04.py (Who Escapes The Giant Drill?), 90 BPM grid, sfx only (no music: the user adds S0N6F0RMYD34TH - Fatal Slowed)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
B=60/90; END=60; N=int(END*B*SR); o=np.zeros((2,N))
def put(x,b,g=1,p=0):
    i=int(b*B*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
def drillhum(d,f0=60): t=T(d); return (np.tanh(np.sin(2*np.pi*f0*t)*3)*.3+F(nz(d),[800,4000],'band')*.25*(1+.5*np.sin(2*np.pi*22*t)))*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.2)
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)
def crumble(d=.8): t=T(d); return np.tanh(F(nz(d),[80,1500],'band')*np.exp(-t*5)*3)*.7
put(drillhum(40*B),0,.55); put(drillhum(4.2*B,40),41.2,.5)
for k in range(0,40,2): put(crumble(.5),k+.5,.25,(-.3 if k%4 else .3))
for k in range(0,7): put(chalk(.1),k+.5,.25)            # Money stacks cash
put(boom(1.0),7,1); put(squish(),7.15,.7); [put(coin(),7.1+i*.12,.4) for i in range(6)]
put(click(),9,.6); [put(block(),8+i*.25,.3) for i in range(6)]   # dice roll
put(click(),11.6,.8); put(crumble(1.2),12,.9); put(boom(.8),12.1,.7)
for k in np.arange(18,29.5,1): put(dig(),k,.8); put(chalk(.08),k+.05,.3)
put(clang(700),29.5,1); put(snap(),29.55,.9); put(thud(),30.2,.7)
put(bell(900,1),34,.3)
o[:,int(38*B*SR):int(40*B*SR)]*=.08
for k in(38.2,38.9,39.6): put(beat_(),k,.9)
put(boom(1.4),40,1.1); put(whoosh(.6,200,1600),41.2,.7); put(fall(.9),41.5,.5)
put(whoosh(.5,300,3000),45.6,.8); put(boom(.9),46,.8); put(tweet(),47,.4); put(tweet(),48,.35)
for k in range(5): put(grip(),49+k*.8,.8)
put(sparkle(),53,.6); put(bell(),53,.4)
put(rumble(2.5),55,.9); put(drillhum(3*B,45),55.5,.5); put(bell(1300,1),56.5,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('esfx4.wav',SR,o.T.astype(np.float32))
