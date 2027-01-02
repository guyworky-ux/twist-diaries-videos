# sound effects for ESCAPE08 (stick3d/mine.js), sfx only; freeze 17.0-17.35 = silence.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
DUR=32.0; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0): put(x,sec/B,g,p)
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def crash(d=1.2): t=T(d); return np.tanh((F(nz(d),[40,600],'band')*np.exp(-t*4)*2+F(nz(d),[800,6000],'band')*np.exp(-t*10))*2)*.9
def rock(): t=T(.35); return np.tanh((sw(t,110,40,18)*np.exp(-t*14)*1.5+F(nz(.35),[300,3000],'band')*np.exp(-t*24)*.9)*2)*.8
def crowd(d): t=T(d); return F(nz(d),[300,2500],'band')*.35*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.4)
def clink(): t=T(.2); f=r.uniform(1800,2600); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t))*np.exp(-t*30)*.35+F(nz(.2),[2000,8000],'band')*np.exp(-t*60)*.4
def drip(): t=T(.4); return np.sin(2*np.pi*np.cumsum(900+900*np.exp(-t*25))/SR)*np.exp(-t*18)*.35
def stepc(): t=T(.18); return F(nz(.18),[200,2000],'band')*np.exp(-t*26)*.8
def air(d): t=T(d); return F(nz(d),[500,2500],'band')*(.6+.4*np.sin(2*np.pi*.25*t))*.12
def hiss(d=.6): t=T(d); return F(nz(d),[3000,9000],'band')*np.exp(-t*5)*.3
def whistle(d=1.1,f=1500): t=T(d); e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.15); return np.sin(2*np.pi*np.cumsum(f*(1+.25*np.sin(np.pi*t/d)))/SR)*e*.4
def echo(x,dl=.28,g=.45,n=4):
    y=np.zeros(len(x)+int(dl*SR*n))
    for k in range(n): i=int(dl*SR*k); y[i:i+len(x)]+=x*(g**k)
    return y
def bird(): t=T(.25); return np.sin(2*np.pi*np.cumsum(3000+1500*np.sin(2*np.pi*18*t))/SR)*np.exp(-t*10)*.15
at(rumble(2.6),0,1.0); at(crash(1.6),.25,1.0)
for k in range(16): at(rock(),.55+k*.12,.55,((k%5)-2)*.3)
at(crowd(1.8),1.0,.9); at(boom(1.5),1.95,.8)
for s in np.arange(2.7,9.2,.24): at(clink(),s,.45,r.uniform(-.6,.6))
at(air(24),2.6,1.0)
for s in(3.4,5.1,8.2,12.9,15.2): at(drip(),s,.5,.5)
for s in(6.9,7.5,8.1): at(heart(),s,.6)
at(whoosh(1.2,300,900),6.6,.35)
for s in np.arange(9.3,14.2,.46): at(stepc(),s,.7)
at(crowd(1.0),10.2,.6,-.3); at(grip(),10.2,.7); at(whoosh(.3),10.8,.5)
for s in np.arange(14.3,16.9,.42): at(stepc(),s,.6)
for s in(15.9,16.3,16.6): at(hiss(.3),s,.5)
at(hiss(.5),16.85,.9)
for s in(17.4,18.0,18.6,19.2): at(heart(),s,1.0)
at(sparkle(),17.75,.35); at(bell(1320,1.8),17.8,.18)
for s in np.arange(17.9,19.95,.45): at(stepc(),s,.6)
for k in range(5): at(rock(),20.1+k*.08,.7,(k%2-.5))
at(whoosh(.5,300,4000),20.2,.8); at(boom(1.6),20.3,1.0)
at(wind(11.5),20.5,.55)
for s in(21.6,22.4,23.3,26.2,27.9,30.5): at(bird(),s,.6,r.uniform(-.7,.7))
at(bell(880,3.0),22.6,.3)
for s in(25.0,25.9): at(echo(whistle(.8,1550)),s,.9)
at(echo(whistle(.8,1550),.3,.35,3)*.35,27.4,.8)
for s in np.arange(27.0,28.0,.24): at(clink(),s,.35,r.uniform(-.6,.6))
for s in(28.1,28.6): at(heart(),s,.9)
at(boom(2.0),29.1,.8); at(bell(660,3.0),29.15,.3)
i0,i1=int(17.0*SR),int(17.35*SR); o[:,i0:i1]=0
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.5*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('mine_sfx.wav',SR,o.T.astype(np.float32)); print('ok')
