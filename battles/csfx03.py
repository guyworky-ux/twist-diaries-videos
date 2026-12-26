import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
from c03 import B,END,E1,E2,E3,E4,KO1,KO2,KO3,KO4,SC
SR=48000; N=int(END*B*SR); o=np.zeros((2,N)); r=np.random.default_rng(1)
T=lambda d:np.arange(int(d*SR))/SR
def F(x,fc,t): return S.sosfilt(S.butter(2,fc,t,fs=SR,output='sos'),x)
nz=lambda d:r.normal(size=int(d*SR))
def put(x,b,g=1,p=0):
    i=int(b*B*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
sw=lambda t,a,b,k:np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*k))/SR)
def punch(k=1):
    t=T(.28); return np.tanh((sw(t,240*k,60,30)*np.exp(-t*17)*1.5+F(nz(.28),[700,4500],'band')*np.exp(-t*55)*1.6+F(nz(.28),[180,900],'band')*np.exp(-t*28))*1.6)
def boom(d=1.1):
    t=T(d); return np.tanh((sw(t,170,38,13)*np.exp(-t*4)*1.6+F(nz(d),[200,6000],'band')*np.exp(-t*8))*1.5)
def whoosh(d=.22,a=500,b=3500):
    t=T(d); n=nz(d); u=t/d; return (F(n,[a,a*3],'band')*(1-u)+F(n,[b,b*2.2],'band')*u)*np.sin(np.pi*u)**2*1.3
def fall(d=.45): t=T(d); return sw(t,900,220,5)*np.sin(np.pi*t/d)*.35
def thud(): t=T(.3); return np.tanh((sw(t,130,45,20)*np.exp(-t*14)+F(nz(.3),[100,700],'band')*np.exp(-t*20))*2)
def chalk(d=.13): t=T(d); return F(nz(d),[2500,8000],'band')*np.sin(np.pi*t/d)*(.6+.4*np.sin(2*np.pi*70*t))*.9
def bell(f=1150,d=1.0): t=T(d); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,4),(2.01,.3,6),(2.76,.3,8),(5.4,.15,14)))
def coin(): t=T(.3); f=r.uniform(.93,1.07); return (np.sin(2*np.pi*3100*f*t)+.6*np.sin(2*np.pi*4700*f*t))*np.exp(-t*20)*.4
def block(): t=T(.2); return np.tanh(F(nz(.2),[300,1800],'band')*np.exp(-t*32)*2)+.3*np.sin(2*np.pi*620*t)*np.exp(-t*30)
def step(): t=T(.07); return F(nz(.07),[150,900],'band')*np.exp(-t*50)*1.2
def hit(e,b0,g=.75,p=0):
    b=b0+e[0]; put(whoosh(.18),b-.33,.35,p)
    if e[3]=='b': put(block(),b,.7,p)
    elif len(e)>5 and e[5]>1.15: put(boom(.8),b,.9,p); put(punch(),b,.6,p)
    else: put(punch(1.15 if e[3]=='p' else .9),b,g,p)

def zapsnd(d=.5):
    t=T(d); n=nz(d); cr=(r.random(len(t))<.08)*r.normal(size=len(t))*3
    return np.tanh((F(n,[1500,7000],'band')*(.6+.4*np.sign(np.sin(2*np.pi*60*t)))+F(cr,[800,6000],'band')+sw(t,1800,90,9)*.6)*np.exp(-t*5)*1.6)
def chime(f=1320): t=T(.6); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,6),(2,.25,9),(3,.12,12)))
def sprout(): t=T(.25); return sw(t,180,900,-8)*np.sin(np.pi*t/.25)*.5+F(nz(.25),[300,1500],'band')*np.exp(-t*20)*.5
def sparkle(): return sum(np.pad(chime(r.uniform(1800,3200))*.5,(int(i*.06*SR),int(.4*SR)))[:int(.9*SR)] for i in range(6))
put(bell(),0,.4)
for E,KO in((E1,KO1),(E2,KO2),(E3,KO3),(E4,KO4)):
    for i,e in enumerate(E): hit(e,0,.65,(-.4 if i%2 else .4))
    put(bell(1500,.5),E[-1][0]+.9,.3)
    o[:,int((KO[0]-.75)*B*SR):int((KO[0]-.33)*B*SR)]*=.25   # freeze before the KO (silence, then the hit)
    put(whoosh(.18),KO[0]-.33,.45); put(boom(.9),KO[0],.95); put(punch(.8),KO[0],.7); put(fall(),KO[0]+.1,.75)
for b in SC[1:]: put(whoosh(.3,300,2600),b-.25,.6); put(bell(1150,.6),b+.1,.3)
def water(d=1.0):
    t=T(d); n=nz(d); return F(n,[300,2500],'band')*np.minimum(1,t/.05)*np.exp(-t*2.5)*(1+.4*np.sin(2*np.pi*9*t))*1.1
def splash(): t=T(.5); return F(nz(.5),[600,5000],'band')*np.exp(-t*9)*1.4
for k in(1.5,3.5,4.5,5.5): put(water(.9),k,.55); put(splash(),k+.25,.5)
for k0 in(15,18.5):
    for j in range(7): put(coin(),k0+j*.12,.6,(j%3-1)*.5)
    put(chime(1568),k0+.2,.3)
put(fall(.6),25.5,.6); put(boom(.7),26.6,.8); put(thud(),26.6,.8)
for k in(28,31.5): put(water(1.2),k,.7); put(whoosh(.5,200,1500),k,.5)
for k0 in(42.5,46): put(sparkle(),k0,.5); put(chime(880),k0+.3,.35)
for k0 in(53,):
    put(sparkle(),k0,.5)
put(bell(),53,.6); put(bell(),53.3,.45); put(bell(1700,1),53.6,.4)
for k in(57,61.5): put(whoosh(.2),k-.3,.35)
put(water(1.0),61.4,.6); put(splash(),62,.6)
for j in range(8): put(step(),62.6+j*.12,.5)
put(bell(1300,1),64.5,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('sfx.wav',SR,o.T.astype(np.float32))
