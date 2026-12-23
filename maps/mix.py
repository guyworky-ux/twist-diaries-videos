import numpy as np,soundfile as sf,render
from script import S
from scipy.signal import resample_poly,butter,lfilter
SR=48000;N=render.N;tot=sum(N)/30;n=int(tot*SR)+SR;vo=np.zeros(n,'f4');fx=np.zeros(n,'f4');mu=np.zeros(n+SR*3,'f4');rng=np.random.default_rng(2);st=0
def add(b,x,t,g=1):
    i=int(t*SR);m=min(len(x),len(b)-i)
    if m>0:b[i:i+m]+=x[:m]*g
T=lambda d:np.arange(int(d*SR))/SR
def pluck(f,d=.9):t=T(d);return(np.sin(2*np.pi*f*t)*np.exp(-5*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-16*t)+.15*np.sin(2*np.pi*f*2*t)*np.exp(-9*t))*np.minimum(1,t/.003)
def bass(f,d=.5):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-4*t)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)
pop=lambda:np.sin(2*np.pi*np.cumsum(300+500*np.exp(-T(.13)*40))/SR)*np.exp(-28*T(.13))
def sw(up,d):t=T(d);f=np.exp(np.interp(t,[0,d],np.log([220,560] if up else [560,200])));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**1.2
tick=lambda f:np.sin(2*np.pi*f*T(.09))*np.exp(-40*T(.09))
for i,(txt,k,d) in enumerate(S):
    x,sr=sf.read(f'tts/{i:02d}.wav');x=resample_poly(x,2,1);add(vo,x/np.abs(x).max()*.8,st+render.LEAD)
    if 'go' in d:
        g=st+render.cue(i,d['go']);dur=min(d.get('slow',1.2),4);add(fx,sw(render.W[d['c']]['s']>=1,dur),g,.13)
    if 'cmpat' in d:add(fx,pop(),st+render.cue(i,d['cmpat']),.2)
    if k=='guess':
        for q in range(3):add(fx,tick(880),st+render.LEAD+render.T[i]['dur']+q,.22)
    if k=='rank':
        for w in('Ethiopia','Russia','Bangladesh','Brazil','Nigeria','Pakistan','Indonesia','three','China','India'):add(fx,pop(),st+render.cue(i,w)-.1,.16)
    st+=N[i]/30
b=60/108;ch=[(57,60,64,69),(53,57,60,65),(48,55,60,64),(55,59,62,67)];m2=lambda q:440*2**((q-69)/12);t=0;bar=0
pat=[[0,2,1,3,2,1,3,2],[3,1,2,0,2,3,1,2]]
while t<tot-1:
    c=ch[bar%4];p=pat[(bar//4)%2]
    for e in range(8):
        add(mu,pluck(m2(c[p[e]]+12)),t+e*b/2,.5 if e%2==0 else .32)
        if (bar//8)%2:
            h=T(.05);add(mu,lfilter(*butter(2,.35,'high'),rng.standard_normal(len(h)))*np.exp(-90*h),t+e*b/2,.05)
    add(mu,bass(m2(c[0]-12)),t,.8);add(mu,bass(m2(c[0]-12)),t+b*2.5,.55);t+=4*b;bar+=1
mu=mu[:n];env=np.abs(vo);w=int(.12*SR);env=np.convolve(env,np.ones(w)/w,'same');mu*=(.085-.045*np.clip(env/.06,0,1));mu[-SR*3:]*=np.linspace(1,0,SR*3)
x=vo+fx+mu;sf.write('mix.wav',np.clip(x[:int(tot*SR)],-1,1),SR);print(tot)
