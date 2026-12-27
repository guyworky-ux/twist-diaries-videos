# sound for Country04 long video: sfx from isl.py events + narration track. Writes isfx.wav (sfx) and ivoice.wav (narration)
import numpy as np, scipy.signal as S, soundfile as sf, json
import isl
from isl import BAT, SEG, AUD, END, B, DUR
SR=48000; N=int((END+.5)*SR); o=np.zeros((2,N)); r=np.random.default_rng(1)
T=lambda d:np.arange(int(d*SR))/SR
def F(x,fc,t): return S.sosfilt(S.butter(2,fc,t,fs=SR,output='sos'),x)
nz=lambda d:r.normal(size=int(d*SR))
def put(x,t,g=1,p=0,buf=None):
    buf=o if buf is None else buf; i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,buf.shape[1]-i)]; buf[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); buf[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
sw=lambda t,a,b,k:np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*k))/SR)
def punch(k=1):
    t=T(.28); return np.tanh((sw(t,240*k,60,30)*np.exp(-t*17)*1.5+F(nz(.28),[700,4500],'band')*np.exp(-t*55)*1.6+F(nz(.28),[180,900],'band')*np.exp(-t*28))*1.6)
def boom(d=1.1):
    t=T(d); return np.tanh((sw(t,170,38,13)*np.exp(-t*4)*1.6+F(nz(d),[200,6000],'band')*np.exp(-t*8))*1.5)
def whoosh(d=.22,a=500,b=3500):
    t=T(d); n=nz(d); u=t/d; return (F(n,[a,a*3],'band')*(1-u)+F(n,[b,b*2.2],'band')*u)*np.sin(np.pi*u)**2*1.3
def fall(d=.6): t=T(d); return sw(t,1100,180,4)*np.sin(np.pi*t/d)*.35
def bell(f=1150,d=1.0): t=T(d); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,4),(2.01,.3,6),(2.76,.3,8),(5.4,.15,14)))
def coin(): t=T(.3); f=r.uniform(.93,1.07); return (np.sin(2*np.pi*3100*f*t)+.6*np.sin(2*np.pi*4700*f*t))*np.exp(-t*20)*.4
def block(): t=T(.2); return np.tanh(F(nz(.2),[300,1800],'band')*np.exp(-t*32)*2)+.3*np.sin(2*np.pi*620*t)*np.exp(-t*30)
def step(): t=T(.07); return F(nz(.07),[150,900],'band')*np.exp(-t*50)*1.2
def thud(): t=T(.3); return np.tanh((sw(t,130,45,20)*np.exp(-t*14)+F(nz(.3),[100,700],'band')*np.exp(-t*20))*2)
def zapsnd(d=.5):
    t=T(d); n=nz(d); cr=(r.random(len(t))<.08)*r.normal(size=len(t))*3
    return np.tanh((F(n,[1500,7000],'band')*(.6+.4*np.sign(np.sin(2*np.pi*60*t)))+F(cr,[800,6000],'band')+sw(t,1800,90,9)*.6)*np.exp(-t*5)*1.6)
def chime(f=1320): t=T(.6); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,6),(2,.25,9),(3,.12,12)))
def wind(d=1.4): t=T(d); return F(nz(d),[300,1400],'band')*np.sin(np.pi*t/d)**2*(1+.5*np.sin(2*np.pi*3*t))*1.2
def cheer(d=2.0):
    t=T(d); x=sum(F(nz(d),[c*.8,c*1.25],'band')*(1+.6*np.sin(2*np.pi*r.uniform(3,7)*t+r.uniform(0,6))) for c in(500,900,1500,2500))
    return x*np.minimum(1,t/.15)*np.exp(-t*1.2)*.8
# hits + knockouts (0.3 s silence before every KO comes from the gap in hits)
for b in BAT:
    for i,e in enumerate(b['ev']):
        t=b['t0']+e[0]*B; p=-.4 if i%2 else .4
        big=len(e)>5 and e[5]>1.5
        put(whoosh(.18),t-.15,.3,p)
        if big: put(boom(1.1),t,.95); put(punch(),t,.6); put(fall(),t+.1,.5); put(bell(1500,.6),t+.25,.25)
        elif e[3]=='b': put(block(),t,.6,p)
        else: put(punch(1.15 if e[3]=='p' else .9),t,.55,p)
    put(whoosh(.35,300,2500),b['t0']-.1,.6); put(boom(.8),b['t0']+.05,.55); put(bell(),b['t0']+.1,.35)
    # specials (same times as isl.scene_battle)
    for rd in b['rounds']:
        ns=max(2,int((rd['tko']-rd['t0'])/3.2))
        for j in range(ns):
            t=rd['t0']+1.0+j*3.0; sp=rd['spec']
            if sp=='zap': put(zapsnd(),t,.45)
            elif sp=='money': [put(coin(),t+k*.06,.35,r.uniform(-.6,.6)) for k in range(12)]
            elif sp=='crowd': [put(step(),t+k*.07,.35,r.uniform(-.6,.6)) for k in range(18)]
            elif sp=='city': [put(thud(),t+k*.07,.3,r.uniform(-.5,.5)) for k in range(9)]
            elif sp=='gust': put(wind(),t,.5)
            elif sp in('sun','green'): [put(chime(r.uniform(1200,2600)),t+k*.08,.22) for k in range(5)]
    tw=b['rounds'][-1]['tko']; put(cheer(),tw+.4,.45); put(bell(1320,1.4),tw+.5,.3)
for a,b_,k,info in SEG:
    if k=='recap': put(whoosh(.3,400,3000),a,.5); put(thud(),a+.55,.5)
    if k=='outro': put(cheer(3.0),a+.2,.5); put(bell(1100,1.6),a+.2,.35)
    if k=='intro': [put(punch(),a+.5+i*.65,.3,(-1)**i*.5) for i in range(20)]
# countdown ticks
for a,b_,k,info in SEG:
    if k=='recap' and info[1] is not None:
        for w,_ in isl.WORDS['p0'][-3:]: put(bell(1800,.3),info[1]+w,.35)
# Singapore zaps in the outro
for a,b_,k,info in SEG:
    if k=='outro':
        tw1=info[0]; put(fall(),tw1+.3,.5); put(thud(),tw1+1.1,.6); put(zapsnd(.6),tw1+2.2,.6); put(zapsnd(.6),tw1+4.0,.55)
sf.write('isfx.wav',o.T.astype(np.float32),SR)
# narration
vo=np.zeros(N)
for t,k in AUD:
    x,sr=sf.read(f'tts/{k}.wav'); assert sr==24000
    x=S.resample_poly(x,2,1); i=int(t*SR); x=x[:N-i]; vo[i:i+len(x)]+=x
sf.write('ivoice.wav',vo.astype(np.float32),SR)
print('ok',N/SR)
