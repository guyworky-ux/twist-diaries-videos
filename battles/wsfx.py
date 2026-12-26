import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
B=60/128; END=76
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

def chime(f=1320): t=T(.6); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,6),(2,.25,9),(3,.12,12)))
def sparkle(): return sum(np.pad(chime(r.uniform(1800,3200))*.5,(int(i*.06*SR),int(.4*SR)))[:int(.9*SR)] for i in range(6))
def clang(f=520): t=T(.8); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,5),(2.7,.35,7),(4.2,.25,10),(6.1,.15,14)))+F(nz(.8),[2000,8000],'band')*np.exp(-t*30)*.6
def click(): t=T(.05); return F(nz(.05),[3000,9000],'band')*np.exp(-t*120)*1.4
def dig(): t=T(.22); return F(nz(.22),[200,1600],'band')*np.exp(-t*16)*1.3+np.sin(2*np.pi*2600*t)*np.exp(-t*40)*.25
def siren(d=2.4): t=T(d); return np.sin(2*np.pi*np.cumsum(700+250*np.sin(2*np.pi*1.6*t))/SR)*.35*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.3)
def snap(): t=T(.2); return F(nz(.2),[1500,7000],'band')*np.exp(-t*35)*1.5+np.sin(2*np.pi*3300*t)*np.exp(-t*25)*.4
def rumble(d=1.0): t=T(d); return F(nz(d),[40,300],'band')*np.minimum(1,t/d)*2

def wind(d=1.5): t=T(d); return F(nz(d),[200,1200],'band')*np.sin(np.pi*t/d)*(1+.5*np.sin(2*np.pi*.8*t))*.9
def rotor(d=4.0): t=T(d); return F(nz(d),[60,400],'band')*(.5+.5*np.sign(np.sin(2*np.pi*11*t)))*.9*np.minimum(1,t/.4)
def shutter(): t=T(.15); return F(nz(.15),[1500,7000],'band')*np.exp(-t*40)*1.2
def pop_(): t=T(.25); return np.tanh(F(nz(.25),[500,6000],'band')*np.exp(-t*30)*4)
def tweet(): t=T(.3); return np.sin(2*np.pi*np.cumsum(3000+800*np.sin(2*np.pi*14*t))/SR)*np.exp(-t*8)*.3
def grip(): t=T(.09); return F(nz(.09),[300,2500],'band')*np.exp(-t*50)*.9
def squish(): t=T(.5); return np.tanh((F(nz(.5),[150,2500],'band')*np.exp(-t*9)*2+sw(t,160,40,12)*np.exp(-t*7))*1.8)
def cackle(d=.9):
    t=T(d); f=520+90*np.sin(2*np.pi*3*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sign(np.sin(2*np.pi*7*t)))*np.exp(-t*2)*.35

def boing(): t=T(.5); return np.sin(2*np.pi*np.cumsum(200+600*np.exp(-t*6)*(1+.3*np.sin(2*np.pi*14*t)))/SR)*np.exp(-t*4)*.5
def bonk(): t=T(.6); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((700,.5,6),(1890,.3,9),(2950,.2,12)))+np.tanh(F(nz(.6),[200,3000],'band')*np.exp(-t*40)*3)*.6
def scream(d=1.2): t=T(d); return np.sin(2*np.pi*np.cumsum(900-500*t/d+40*np.sin(2*np.pi*7*t))/SR)*np.exp(-t*1.5)*.25
for k in np.arange(0,76,.5): put(step(),k,.55 if k<56 else .45,(-.3,.3)[int(k*2)%2])
put(bell(),0,.4)
for k in(5,6,7): put(whoosh(.3),k,.4); put(coin(),k+.6,.6); put(coin(),k+.7,.5)
for k in(1,9,20,29,44,52): put(cackle(),k,.6,-.4)
put(punch(),10,.9); put(squish(),10.1,1.0); put(fall(),10.2,.6)
put(fall(.4),15.3,.5); put(boing(),16.3,.8); put(chime(1568),16.4,.35)
put(fall(1.0),22.2,.7); put(scream(1.3),22.2,.7); put(thud(),24.5,.5)
put(bonk(),31,1.0); put(punch(.8),32.2,.8); put(squish(),32.3,1.0); put(chime(660),32.8,.3)
put(whoosh(.4),40-.4,.4); put(punch(.7),46,.6); put(clang_(),46.1,.6) if False else None
put(bell(2200,.6),46.1,.4)
for k in(50,51,52,53,54): put(punch(1.2),k,.35)
put(whoosh(1.0,200,2500),54.8,.7); put(scream(1.6),55.6,.7); put(thud(),55.8,.8); put(boom(1.2),57.5,.8); put(squish(),57.6,.7)
put(bell(),56,.55); put(bell(1500,.8),56.3,.4); put(sparkle(),58.6,.6)
put(boom(.8),66,.6); put(cackle(1.3),66.5,.8); put(bell(1300,1),72,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('wsfx.wav',SR,o.T.astype(np.float32))
