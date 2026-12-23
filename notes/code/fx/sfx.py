"""Our own free comedy sound kit (synthesised here, no samples, no copyright). python3 sfx.py OUTDIR -> wav files."""
import numpy as np,sys,os
from scipy.signal import butter,lfilter,fftconvolve
from scipy.io import wavfile
SR=48000;rng=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,f,o=2):return lfilter(*butter(o,f/(SR/2)),x)
def bp(x,a,b):return lfilter(*butter(2,[a/(SR/2),b/(SR/2)],'band'),x)
def verb(x,d,mix):
    t=T(d);ir=rng.standard_normal(len(t))*np.exp(-5*t/d);ir=lp(ir,2500);ir/=np.sqrt((ir**2).sum())
    y=fftconvolve(np.r_[x,np.zeros(len(t))],ir)[:len(x)+len(t)];return np.r_[x,np.zeros(len(t))]*(1-mix)+y*mix
def norm(x,p=.9):
    n=int(.01*SR);x=x.copy();x[-n:]*=np.linspace(1,0,n);return x/np.abs(x).max()*p
def boom():
    t=T(1.1);f=48+75*np.exp(-t*22);b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-3.2*t)
    b=.75*np.tanh(3.2*b)+sum(a*np.sin(2*np.pi*np.cumsum(f*k)/SR)*np.exp(-d*t) for k,a,d in((3,.55,4),(5,.5,5),(7,.35,7),(10,.2,10)))      # harmonics: audible on phones
    k=bp(rng.standard_normal(len(t)),200,2500)*np.exp(-45*t)
    return norm(verb(lp(b,1600)+1.0*k,.9,.28))
def whoosh():
    t=T(.38);n=rng.standard_normal(len(t));e=np.sin(np.pi*(t/t[-1])**1.5)**2
    return norm(sum(bp(n,f,f*1.8)*np.exp(-((t/t[-1]-c)/.22)**2) for f,c in((400,.3),(1000,.55),(2400,.75)))*e,.7)
def hit():
    t=T(.35);return norm(np.tanh(4*np.sin(2*np.pi*np.cumsum(140*np.exp(-t*9)+50)/SR)*np.exp(-14*t))+3.2*bp(rng.standard_normal(len(t)),500,4500)*np.exp(-28*t))
def brass(f,d,vib=0,bend=0):
    t=T(d);ph=2*np.pi*np.cumsum(f*(1+vib*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*3))*2**(bend*t/d/12))/SR
    x=sum(np.sin(k*ph)/k**1.05 for k in range(1,13));e=np.minimum(1,t/.04)*np.minimum(1,(d-t)/.06)
    wah=.5+.5*np.sin(np.pi*np.minimum(1,t/d*1.3));return (lp(x,700)*(1-wah)+lp(x,2300)*wah)*e
def trombone():
    return norm(verb(np.r_[brass(233.1,.38,.004),brass(220,.38,.004),brass(207.7,.38,.004),brass(196,1.25,.022,-1.2)],.5,.15),.75)
def ding():
    t=T(.9);return norm(sum(a*np.sin(2*np.pi*f*t)*np.exp(-d*t) for f,a,d in((1318.5,1,5),(2637,.5,8),(3951,.25,12),(1975.5,.4,6))),.6)
def scratch():
    t=T(.5);p=np.interp(t,[0,.09,.18,.32,.5],[300,2600,500,3200,150]);n=lp(rng.standard_normal(len(t)),6000)
    return norm((np.sin(2*np.pi*np.cumsum(p)/SR)*.5+n*.6)*np.abs(np.sin(2*np.pi*4.2*t))**.5*np.minimum(1,(.5-t)/.05),.65)
def riser():
    t=T(1.2);u=t/1.2;n=rng.standard_normal(len(t))
    return norm((np.sin(2*np.pi*np.cumsum(180*2**(u*2.6))/SR)*.4+bp(n,800,5000)*u)*u**2,.6)
def pop():
    t=T(.09);return norm(np.sin(2*np.pi*np.cumsum(380+1500*np.exp(-t*60))/SR)*np.exp(-45*t),.55)
KIT=dict(boom=boom,whoosh=whoosh,hit=hit,trombone=trombone,ding=ding,scratch=scratch,riser=riser,pop=pop)
if __name__=="__main__":
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for k,f in KIT.items():
        x=f();wavfile.write(f"{o}/{k}.wav",SR,(x*32767).astype(np.int16));S=np.abs(np.fft.rfft(x));fr=np.fft.rfftfreq(len(x),1/SR)
        print(k,round(len(x)/SR,2),'peak',round(np.abs(x).max(),2),'centroid',int((S*fr).sum()/S.sum()),'energy>200Hz %',int(100*(S[fr>200]**2).sum()/(S**2).sum()))
