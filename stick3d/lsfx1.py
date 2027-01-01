# sound effects for LOYAL01 (loyal.js), sfx only (Friday: the user adds his song in the app). Real time; freeze 20.0-20.35 = silence.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
DUR=33.5; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0): put(x,sec/B,g,p)
FZ=.35; R=lambda t: t if t<20.0 else t+FZ
def crack(): t=T(.4); return np.tanh(F(nz(.4),[900,7000],'band')*np.exp(-t*16)*3)*.7+np.sin(2*np.pi*np.cumsum(1800*np.exp(-t*9)+200)/SR)*np.exp(-t*12)*.3
def splash(d=1.2): t=T(d); return np.tanh((F(nz(d),[300,5000],'band')*np.exp(-t*5)+F(nz(d),[60,300],'band')*np.exp(-t*8)*1.5)*2)*.9
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def rainb(d): return F(nz(d),[1500,9000],'band')*.13+F(nz(d),[200,900],'band')*.08
def thunder(d=2.5): t=T(d); return np.tanh((F(nz(d),[30,400],'band')*np.exp(-t*1.6)*(1+2*np.exp(-t*12))+F(nz(d),[800,5000],'band')*np.exp(-t*9)*.6)*2.2)*.9
def roar(d=2.6): t=T(d); return F(nz(d),[80,2500],'band')*np.sin(np.pi*t/d)**1.5*.9
def shat(): return np.pad(np.tanh(snap()*1.2)*.9,(0,int(.6*SR)))
at(rainb(DUR),0,1)
for s,g in((0,.5),(1.9,1),(7.3,.9),(R(20.45),1.2),(28.9,1)): at(thunder(),s,g)
for i in range(4): at(chime(1320+i*180),.3+i*B,.5)
# Money: punch, counting coins, tile cracks, fall, splash
at(punch(1.1),.15,.9,-.5)
for s in np.arange(.8,3.3,.22): at(coin(),s,.22,-.6)
at(crack(),2.6,.5,-.6); at(crack(),3.3,.9,-.6); at(fall(.9),3.35,.7,-.5); at(splash(),4.66,.7,-.5)
# Talent flips
for s in(.55,2.05,3.55): at(whoosh(.5,500,3000),s,.5,.4)
for s in np.arange(4.6,5.15,.14): at(step(),s,.5,.3)
at(whoosh(.35,800,3000),5.25,.5); at(punch(1.3),5.6,1.0); at(thud(),6.1,.6)
# Madness vs Loyalty early
at(whoosh(.3),2.55,.4); at(punch(.9),2.8,.9,.3); at(block(),2.82,.5,.3); at(punch(1.0),3.75,.9,.3); at(block(),3.77,.5,.3)
for s in np.arange(7.5,8.1,.13): at(step(),s,.5,.3)
at(whoosh(.4,1500,400),8.05,.5,.4); at(fall(.6),8.3,.35,.5)
# ground pound
at(whoosh(.5,300,2000),9.4,.5); at(boom(1.2),9.9,1.0); at(crack(),9.95,.9)
for i in range(4): at(crack(),10.5+i*.12,.6,(-1)**i*.4)
# wave
at(roar(3.0),10.9,1.1); at(splash(1.4),12.3,.8,.3); at(whoosh(.9,2000,300),12.7,.5,.5); at(splash(),14.0,.6,.6)
# hits on Loyalty
for h in(14.9,15.8,16.7,17.6): at(whoosh(.25),h-.25,.35); at(punch(1.0+.1*(h-14.9)),h,1.0,.2); at(block(),h+.02,.5,.2)
for i in range(7): at(crack(),14.8+i*.55,.5,(-1)**i*.5)
# wind-up, heartbeat, jump, FREEZE (silence), shatter
for s in(18.4,18.95,19.5): at(heart(),s,.9)
at(whoosh(.6,300,2500),19.2,.6)
at(boom(1.6),R(20.45),1.2); at(shat(),R(20.45),1.0)
for i in range(8): at(crack(),R(20.45)+i*.05,.6,(-1)**i*.6)
at(fall(1.2),R(20.5),.6)
# catch, Madness falls, pull up
at(thud(),R(20.8),.9); at(grip(),R(20.8),.9)
at(cackle(.9) if 'cackle' in dir() else whoosh(.9,2000,300),R(20.9),.35,-.3); at(splash(1.4),R(22.2),.9,-.3)
for s in(R(21.3),R(21.85),R(22.35)): at(heart(),s,.7)
for s in np.arange(R(22.4),R(26.5),.42): at(grip(),s,.6)
# win
at(bell(1150,1.4),R(26.6),.6); at(sparkle(),R(26.65),.5); at(thunder(3),31.5,.5)
# freeze silence
i0,i1=int(20.0*SR),int(20.35*SR); o[:,i0:i1]*=np.linspace(1,0,i1-i0)**0*0
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.3*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('lsfx1.wav',SR,o.T.astype(np.float32)); print('ok')
