import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
from c01 import B,END,E1,E2,E3,E4,KO1,KO2,KO3,KO4,SC,DROP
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

put(bell(),0,.5); put(bell(),.25,.3)
for E,KO in((E1,KO1),(E2,KO2),(E3,KO3),(E4,KO4)):
    for i,e in enumerate(E): hit(e,0,.65,(-.4 if i%2 else .4))
    put(bell(1500,.5),E[-1][0]+1.3,.3)            # numbers freeze
    put(whoosh(.18),KO[0]-.33,.45); put(boom(.9),KO[0],.95); put(punch(.8),KO[0],.7); put(fall(),KO[0]+.1,.75)
for b in SC[1:]: put(whoosh(.3,300,2600),b-.25,.6); put(bell(1150,.6),b+.1,.3)
put(fall(.5),DROP-1.2,.6); put(boom(1.2),DROP+.53,1.0); put(thud(),DROP+.53,.9)
put(bell(),78,.6); put(bell(),78.3,.45); put(bell(1700,1),78.6,.4)
for k in(82,83.3,86.5,87.5): put(whoosh(.2),k-.3,.35)
put(boom(.6),87.5,.5); put(bell(1300,1),90,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('sfx.wav',SR,o.T.astype(np.float32))
