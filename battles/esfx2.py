import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
B=60/90; END=60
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
put(clang(),0,.7); put(clang(380),0,.5,-.5); put(boom(.6),0,.5)
for k in range(0,12,2): put(whoosh(.15),k+.1,.35,.5); put(coin(),k+.95,.7,.5); put(coin(),k+1.05,.5,.5)
put(clang(300),12.2,.9); put(boom(.7),12.2,.8)
for k in range(3,16,1): put(click(),k+.2,.5,-.3)
put(whoosh(.4,200,1200),15.4,.5); put(siren(),17,.8); put(clang(260),17.2,1.0); put(boom(.8),17.2,.8)
for k in(8,8.5,9,9.5,10.5): put(block(),k,.4)
put(sparkle(),10.4,.6); put(clang(1400),12.4,.4)
for k in(18,19,20,21): put(click(),k,.6)
put(snap(),22.2,1.0); put(boom(.6),22.2,.6); put(clang(1600),22.6,.5)
for k in range(3,31): put(dig(),k+.35,.65 if k<27 else .8,.2)
put(whoosh(.8,150,900),26.6,.6); put(boom(1.0),27.2,.6)
put(snap(),31.2,1.1); put(fall(.5),31.3,.6)
for k,g in((33,.7),(34,.85),(35,1.0)): put(punch(.9),k+.25,g); put(thud(),k+.25,g); put(rumble(.7),k+.3,.4*g)
put(boom(1.6),36,1.1); put(rumble(1.2),35.6,.8)
put(whoosh(.6,300,3000),36.4,.6); put(boom(.8),37.6,.7); put(bell(),38,.5); put(bell(1500,.8),38.3,.4)
put(bell(),41,.5); put(bell(1700,1),41.5,.45); put(sparkle(),42,.6)
for k in(46,47.5,51,52.5,55): put(whoosh(.2),k-.3,.35); put(punch(1.2),k,.35)
put(bell(1300,1),55.5,.35)

def squish(): t=T(.5); return np.tanh((F(nz(.5),[150,2500],'band')*np.exp(-t*9)*2+sw(t,160,40,12)*np.exp(-t*7))*1.8)
def cackle(d=.9):
    t=T(d); f=520+90*np.sin(2*np.pi*3*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sign(np.sin(2*np.pi*7*t)))*np.exp(-t*2)*.35
for k in range(0,23,2): put(punch(.7),k+.7,.55,-.5); put(thud(),k+.7,.5,-.5)
for k in(1,7,14): put(cackle(),k,.6,-.3)
put(boom(1.2),23,1.0); put(rumble(1.0),23,.6)
put(whoosh(2.0,150,800),23.5,.5); put(fall(1.0),23.6,.6); put(squish(),25.73,1.1); put(boom(.5),25.73,.6); put(chime(660),26.1,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('esfx2.wav',SR,o.T.astype(np.float32))
