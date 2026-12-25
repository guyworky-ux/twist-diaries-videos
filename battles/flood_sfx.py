import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
B=60/129; END=90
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

def bub(f0=300,d=.12): t=T(d); return np.sin(2*np.pi*np.cumsum(f0*(1+2.2*t/d))/SR)*np.sin(np.pi*t/d)*.8
def splash(d=.4): t=T(d); return F(nz(d),[500,6000],'band')*np.exp(-t*11)*(1-np.exp(-t*200))*1.3
def popb(): t=T(.09); return np.sin(2*np.pi*np.cumsum(500+900*t/.09)/SR)*np.exp(-t*30)
# water bed, gets louder and deeper, stops at the drain
t=T(64*B); e=np.interp(t/B,[0,8,40,57,64],[.25,.45,.7,.95,.8]); put((F(nz(64*B),[300,2600],'band')*.8+F(nz(64*B),[60,300],'band')*1.4)*e,0,.20)
put(boom(.9),0,.9); put(splash(.8),0,.6); put(whoosh(.3),.2,.4)
for k in range(4): put(thud(),k*.22,.4)
put(popb(),4,.6)
for k in range(8,14): put(whoosh(.16),k,.35); put(punch(1.4),k+.95,.25); put(coin(),k+.95,.45)
put(popb(),8.5,.6); put(bell(1700,.7),14.2,.45); put(popb(),15,.6)
for k in range(9): put(block()[:3000],8+(k/9)**1.6*2,.35)
put(bell(1300,.8),11,.4); put(splash(),11.4,.8); put(popb(),12,.6)
for k in range(8): put(splash(.3),10+k*4,.45)
for k in range(5,26): put(splash(.22),2*k+.36,.40); put(whoosh(.2),2*k+1.0,.35); put(splash(.16),2*k+1.75,.22)
put(popb(),9,.6); put(popb(),15.1,.4); put(popb(),26,.6)
put(boom(.9),24,.9); 
for j in range(12): put(coin(),24+j*.2,.35,r.uniform(-.6,.6))
put(popb(),31,.6); put(punch(1.8),38,.7); put(popb()*1.2,38,.9); put(fall(.5),38.1,.6); put(popb(),41,.6)
for b0 in(44,49,55): put(boom(.8),b0,.8); [put(bub(r.uniform(220,420)),b0+.4+j*.25,.35) for j in range(6)]
put(popb(),53.5,.6); put(fall(.5),53.5,.5)
for j in range(14): put(bub(r.uniform(180,380)),56+j*.55,.28)
hb=lambda: sw(T(.2),110,48,25)*np.exp(-T(.2)*18)*1.4
for k in range(56,64): put(hb(),k,.8); put(hb(),k+.28,.5)
for k in(61.25,62.25,63.25): put(block(),k,.6); put(thud(),k,.5)
put(boom(2.0),64,1.5); put(punch(.7),64,1.0)
t=T(3.2*B); put(F(nz(3.2*B),[250,1800],'band')*(1-t/t[-1])*(1+.5*np.sin(2*np.pi*(5+6*t)*t))*1.3,64.1,.7)
put(bell(1500,1),66.5,.4)
for b0 in(70,73.4,75.4): put(whoosh(.2),b0-.35,.5); put(boom(.8),b0,.95); put(punch(),b0,.6)
for b0 in(70.1,72.1,74.1): t=T(2.4*B); put(F(nz(2.4*B),[300,3500],'band')*(1-t/t[-1])*1.1,b0,.6)
for k,f in enumerate((1047,1319,1568,2093)): put(bell(f,1),77+k*.25,.32)
for k in range(4): put(block(),80.45+k*.04,.5)
put(bell(1300,1),82.5,.35); put(whoosh(.2),83.8,.35)
o=np.tanh(o*.85); o*=.82/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f); WV.write('sfx.wav',SR,o.T.astype(np.float32))
