import numpy as np, scipy.signal as S, scipy.io.wavfile as WV
from v import B,END,E1,E6,RN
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
put(bell(),0,.55); put(bell(),.25,.35)
for i,e in enumerate(E1): hit(e,0,.7,(-.5 if e[2] in('luck','money') else .5))
put(fall(),13.1,.8); 
for b in(16,22,30,43,55,72): put(whoosh(.3,300,2600),b-.25,.6)
put(thud(),16.64,1); put(chalk(.16),19.4,1); put(bell(1500,.5),19.5,.25)
for k in range(5): put(step(),20.6+k*.3,.7)
for k in range(4):
    b=22+2*k; put(bell(1150,.6),b,.3)
    for j in range(2): put(step(),b+.2+j*.3,.6)
    put(whoosh(.18),b+.7,.3); put(punch(1.1),b+1,.6+.12*k); put(boom(.5),b+1.75,.65); put(fall(.25),b+1.8,.5)
put(punch(),31,.6)
for k in range(9): put(block()[:3000],31.6+(k/9)**1.7*1.15,.35)   # dice rattle
put(boom(),33,.9); put(fall(),33.1,.7)
for k in(.5,1,1.5,2,2.5):
    put(punch(1.3),34+k,.4)
    for j in range(4): put(coin(),34+k+j*.12,.35,r.uniform(-.6,.6))
put(boom(),37.2,.9); put(fall(),37.3,.7); put(bell(1900,.7),38.5,.5)
for k in(40.2,41.5): t=T(.5); put(F(nz(.5),[120,500],'band')*np.sin(np.pi*t/.5)**2*(.6+.4*np.sin(2*np.pi*28*t))*1.6,k,.5)
put(thud(),43.64,1)
for i in range(39,97): put(chalk(.05),45+7*((i-39)/57)**.8,.3)
for k in range(5): put(step(),45.5+k,.8); put(whoosh(.2,200,700),45.1+k,.25)
for k in range(2): put(thud(),49.6+1.2*k+.64,1)
put(chalk(.2),53.05,1); put(boom(),53.4,.55)
t=T(1.9*B); put(F(nz(1.9*B),[80,600],'band')*(t/t[-1])**2*2,53.1,.7)
put(boom(),55,1); put(bell(),55.05,.5); put(bell(),55.35,.35)
for e in E6: hit(e,55,.85)
put(thud(),63.2,.9); t=T(3.9*B); put(np.tanh(F(nz(3.9*B),[60,350],'band')*3)*(.25+.75*t/t[-1])*(.8+.2*np.sin(2*np.pi*22*t)),63.2,.5)
put(whoosh(.45,200,2500),67.2,1); put(boom(2.0),68.1,1.5); put(punch(.7),68.1,1.2); put(fall(.8),68.5,.7)
t=T(1.6); put(sum(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*f*t)*np.exp(-t*4)) for f in(349,523,698))*np.exp(-t*2.2)*.22,68.74,.9)
put(boom(.9),69.1,.5); put(chalk(.2),73.6,1); put(bell(1500,1),74,.4); put(thud(),77.64,.8)
for k in range(5): put(step(),78.5+k*.33,.6)
put(whoosh(.25),80.2,.35); put(block(),81.2,.5); put(bell(1700,.9),81.4,.35); put(whoosh(.2),82.6,.4); put(bell(1300,1),83,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('sfx.wav',SR,o.T.astype(np.float32))
