# sound effects for MIDNIGHT01 (mid.js), 128 BPM grid -> msfx.wav (times in seconds)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
DUR=34.0; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0): put(x,sec/B,g,p)
def tick(f=2400): t=T(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*90)*.6+F(nz(.05),[2000,7000],'band')*np.exp(-t*140)*.5
def hum(d): t=T(d); return (np.sin(2*np.pi*90*t)+.4*np.sin(2*np.pi*180*t))*.18*(1+.2*np.sin(2*np.pi*6*t))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.1)
def whistle(d=1.1): t=T(d); return np.sin(2*np.pi*np.cumsum(600+2400*(t/d)**1.5)/SR)*.3*np.minimum(1,t/.1)+F(nz(d),[2000,6000],'band')*.15
def fallwh(d=1.2): t=T(d); return np.sin(2*np.pi*np.cumsum(1600-1100*(t/d))/SR)*.28*np.sin(np.pi*t/d)
def shatter(): return np.pad(np.tanh(snap()*1.2)*.9,(0,int(.5*SR)))+sum(np.pad(chime(r.uniform(2600,4200))*.35,(int(i*.03*SR),int(.2*SR)))[:int(.7*SR)] for i in range(5))
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def crackle(d=1.2): t=T(d); return F(nz(d),[2500,9000],'band')*(r.random(len(t))<.02)*np.exp(-t*2)*3
def cheer(d=3.5): t=T(d); return F(nz(d),[300,2500],'band')*.4*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.8)
def bigbell(): return clang(196)*1.3+clang(392)*.5
# opening chips
for i in range(4): at(chime(1320+i*180),.3+i*B,.5)
at(boom(.6),0,.5)
# clock ticks every second (louder in the last 10)
for s in range(0,30): at(tick(2400 if s<20 else 2900),s+.0,.35 if s<20 else .65)
# Consistency: one hold per beat (soft knock), not while hanging
k=0
while k*B<30:
    tt=k*B
    if not(12.5<=tt<13.5): at(step(),tt,.55,.3)
    k+=1
# Talent leaps, Madness scrambles
for tt in np.arange(.2,14,2*B): at(whoosh(.16,800,3000),tt,.25,-.4)
for tt in np.arange(.1,28,.31): at(step(),tt,.25,.1)
# Money: elevator hum + coins
at(hum(7.6),0,.7,-.5)
for tt in np.arange(.4,7.5,.55): at(coin(),tt,.45,-.5)
# icicles
at(whoosh(.8,1500,6000),3.1,.5); at(shatter(),3.95,.8); at(thud(),4.0,.9,.2); at(punch(1.2),4.02,.6,.2); at(pop_(),3.8,.4,-.5)
# rocket -> Money out
at(whistle(1.1),6.5,.7,-.4); at(boom(1.1),7.6,1.0,-.3); at(snap(),7.75,.8,-.4); at(fallwh(1.3),7.9,.6,-.4); at(punch(.8),7.95,.5)
# stone kick -> Consistency hangs
at(punch(1.3),12.2,.8,.3); at(whoosh(.35,400,2000),12.25,.5,.4); at(thud(),12.5,.9,.5)
for s in(12.7,13.15): at(heart(),s,.9)
# Talent shows off
for s in(14.1,14.9,15.7,16.5): at(pop_(),s,.35,-.3)
# wind -> Talent out
at(wind(2.4),17.0,1.2); at(whoosh(.5,300,3000),17.4,.7,-.5); at(fallwh(1.2),17.6,.6,-.6); at(punch(.9),17.75,.5)
# Madness leaps for the bell
at(whoosh(.4,600,3500),28.5,.6,.3)
for s in(28.95,29.35,29.7): at(bell(1500,.5),s,.25,.3)
at(heart(),29.4,.8)
# MIDNIGHT
at(bigbell(),30.0,1.0); at(boom(1.4),30.0,.9); at(punch(1.5),30.05,.6,.3); at(fallwh(1.0),30.3,.5,.5)
for i in range(8):
    s=30.05+i*.42; at(whistle(.35),s-.35,.25,(-1)**i*.5); at(boom(.7),s,.55,(-1)**i*.4); at(crackle(1.5),s+.1,.6,(-1)**i*.3)
at(cheer(3.8),30.2,.8)
for s in(31.0,32.0,33.0): at(bigbell()*.5,s,.6)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.2*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('msfx.wav',SR,o.T.astype(np.float32)); print('ok',o.shape[1]/SR)
