# sound effects for ESCAPE07 (quick.js), 87 BPM grid for "Unstoppable - Sia" (sfx only; the song goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
B=60/87; DUR=33.5; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0):
    i=int(sec*SR); x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
def gloop(d=.5,f=120): t=T(d); return np.tanh((np.sin(2*np.pi*np.cumsum(f+260*np.exp(-t*9))/SR)*np.exp(-t*7)+F(nz(d),[150,1400],'band')*np.exp(-t*10))*1.8)*.8
def popb(): t=T(.12); return np.sin(2*np.pi*np.cumsum(500+900*t/.12)/SR)*np.exp(-t*30)*.5
def windb(d): t=T(d); return F(nz(d),[150,1000],'band')*.2*(1+.4*np.sin(2*np.pi*.2*t))
def creak(d=1.0): t=T(d); return np.sin(2*np.pi*np.cumsum(140+60*np.sin(2*np.pi*1.1*t)+r.normal(size=len(t))*40)/SR)*.22*np.sin(np.pi*t/d)
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def swish(): t=T(.35); return F(nz(.35),[400,2200],'band')*np.sin(np.pi*t/.35)**2*.55
at(windb(DUR),0,1)
for s in np.arange(0,DUR,.9): at(popb(),s+r.uniform(0,.5),.25,r.uniform(-.8,.8))
for i in range(4): at(chime(1320+i*180),.3+i*B,.5)
# Madness thrash
for s in np.arange(0,8.3,.21): at(squish() if r.random()<.5 else gloop(.25,200),s,.22,-.2)
at(gloop(.8,90),8.3,.9,-.2); at(boom(.6),9.0,.5); at(squish(),9.0,.8,-.2)
for s in np.arange(9.4,12.2,.2): at(squish(),s,.25,-.2)
at(gloop(1.0,70),12.2,1.0,-.2); [at(popb(),12.5+i*.15,.5,-.2) for i in range(6)]
# Money: coins, throw, plop, step, sink
for s in np.arange(0,10,.5): at(coin(),s,.18,-.7)
at(whoosh(.4,600,2500),3.3,.5,-.7); at(thud(),4.0,.5,-.7); at(squish(),4.2,.8,-.7); at(gloop(.6,110),4.3,.6,-.7)
at(gloop(1.2,60),10.3,1.0,-.7); [at(popb(),10.6+i*.18,.5,-.7) for i in range(6)]
# Talent: jump every 2 beats
k=0
while k*2*B<13.5: at(whoosh(.3,500,2500),k*2*B,.4,.3); at(squish(),k*2*B+.35,.5,.3); k+=1
at(grip(),14.0,.9,.3); at(whoosh(.5,300,2000),13.6,.5,.3); at(creak(2.4),14.2,1.0,.3)
at(snap(),16.6,1.2,.3); at(whoosh(.7,2000,300),16.65,.6,.3); at(squish(),17.35,1.0,.3); at(gloop(.9,80),17.4,.8,.3); at(gloop(1.0,60),18.2,.7,.3)
# Knowledge: still, lies down, strokes on the beat, edge, win
at(heart(),6.3,.7); at(heart(),7.0,.7); at(whoosh(.8,300,900),8.0,.4,.5)
k=0
while 18.6+k*B<27.0: at(swish(),18.6+k*B,.7,.5); k+=1
for s in(25.6,26.1,26.6): at(heart(),s,.8)
at(thud(),27.0,.7,.5); at(bell(1150,1.4),28.4,.6); at(sparkle(),28.45,.5)
# cliffhanger bubbles under his feet
for i in range(10): at(popb(),31.3+i*.2,.7,.5)
at(gloop(1.2,60),32.2,.8,.5); at(boom(1.2),32.3,.35)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.3*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('qsfx.wav',SR,o.T.astype(np.float32)); print('ok')
