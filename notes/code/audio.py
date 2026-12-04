import json,numpy as np,soundfile as sf
from scipy.signal import butter,lfilter
SR=44100; T=json.load(open('timing.json')); vo=json.load(open('vo.json'))
N=int(T['total']*SR)+SR; rng=np.random.default_rng(7)
bpm=124; beat=60/bpm; t=np.arange(N)/SR
mus=np.zeros(N)
def add(buf,sig,at):
    i=int(at*SR)
    if i>=len(buf): return
    j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]
def env(n,a=0.005,d=0.2):
    x=np.arange(n)/SR; return np.minimum(1,x/a)*np.exp(-x/d)
kick=np.sin(2*np.pi*np.cumsum(np.linspace(150,45,int(0.3*SR)))/SR)*env(int(0.3*SR),0.002,0.12)
hp=butter(2,6000/(SR/2),'high'); bp=butter(2,[900/(SR/2),3000/(SR/2)],'band')
hat=lfilter(*hp,rng.standard_normal(int(0.06*SR)))*env(int(0.06*SR),0.001,0.015)*0.5
clap=lfilter(*bp,rng.standard_normal(int(0.2*SR)))*env(int(0.2*SR),0.002,0.06)*0.9
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bassn=[45,41,48,43]
f=lambda m:440*2**((m-69)/12)
nb=int(T['total']/beat)+4
for b in range(nb):
    at=b*beat; bar=(b//4)%4
    add(mus,kick,at)
    if b%2==1: add(mus,clap,at)
    add(mus,hat,at+beat/2); add(mus,hat*0.6,at+beat/4*3) if b%2 else None
    # bass 8ths
    for k in range(2):
        n=int(beat/2*SR*0.9); x=np.arange(n)/SR
        s=np.sign(np.sin(2*np.pi*f(bassn[bar])*x))*0.25+np.sin(2*np.pi*f(bassn[bar])*x)*0.5
        add(mus,s*env(n,0.003,0.12)*0.55,at+k*beat/2)
    # saw stabs on offbeats
    n=int(0.18*SR); x=np.arange(n)/SR; st=np.zeros(n)
    for m in chords[bar]:
        for det in (-0.08,0.08): st+=2*((x*f(m+12+det))%1)-1
    lp=butter(2,2500/(SR/2),'low'); st=lfilter(*lp,st)*env(n,0.003,0.07)*0.12
    add(mus,st,at+beat/2)
mus/=np.max(np.abs(mus))+1e-9; mus*=0.5
# voice
voice=np.zeros(N)
for i,v in enumerate(vo):
    d,sr=sf.read(f'vo{i}.wav')
    if d.ndim>1: d=d.mean(1)
    if sr!=SR:
        d=np.interp(np.arange(int(len(d)*SR/sr))*sr/SR,np.arange(len(d)),d)
    add(voice,d/np.max(np.abs(d))*0.9,T['vstart'][i])
# duck envelope
act=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.05*SR))/int(0.05*SR),'same')>0
g=np.where(act,0.25,1.0); k=int(0.12*SR); g=np.convolve(g,np.ones(k)/k,'same')
sfx=np.zeros(N)
n=int(0.45*SR); x=np.arange(n)/SR
wh=rng.standard_normal(n); out=np.zeros(n)
for seg in range(9):
    a=seg*n//9; b=(seg+1)*n//9; fc=300+ 4000*(seg/8)
    out[a:b]=lfilter(*butter(2,[fc*0.7/(SR/2),min(fc*1.4,20000)/(SR/2)],'band'),wh)[a:b]
whoosh=out*np.sin(np.pi*x/x[-1])**2*0.6
pn=int(0.12*SR); px=np.arange(pn)/SR
pop=np.sin(2*np.pi*np.cumsum(np.linspace(900,400,pn))/SR)*env(pn,0.001,0.03)*0.7
for i,s0 in enumerate(T['starts']):
    if i>0: add(sfx,whoosh,max(0,s0-0.22))
    if i>0: add(sfx,pop,s0+0.05)
mix=mus*g*0.55+voice+sfx*0.5
mix=mix[:int(T['total']*SR)]
mix/=np.max(np.abs(mix))*1.05
sf.write('mix_raw.wav',np.stack([mix,mix],1),SR)
