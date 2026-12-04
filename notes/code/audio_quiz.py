import json,numpy as np,soundfile as sf
from scipy.signal import butter,lfilter
SR=44100; T=json.load(open('timing.json')); vo=json.load(open('vo.json'))
N=int(T['total']*SR)+SR; rng=np.random.default_rng(11)
bpm=124; beat=60/bpm; mus=np.zeros(N)
def add(buf,sig,at):
    i=int(at*SR)
    if i>=len(buf) or i<0: return
    j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]
def env(n,a=0.005,d=0.2):
    x=np.arange(n)/SR; return np.minimum(1,x/a)*np.exp(-x/d)
kick=np.sin(2*np.pi*np.cumsum(np.linspace(150,45,int(0.3*SR)))/SR)*env(int(0.3*SR),0.002,0.12)
hp=butter(2,6000/(SR/2),'high'); bp=butter(2,[900/(SR/2),3000/(SR/2)],'band')
hat=lfilter(*hp,rng.standard_normal(int(0.06*SR)))*env(int(0.06*SR),0.001,0.015)*0.5
clap=lfilter(*bp,rng.standard_normal(int(0.2*SR)))*env(int(0.2*SR),0.002,0.06)*0.9
chords=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]  # C Am F G (happier for quiz)
bassn=[48,45,41,43]; f=lambda m:440*2**((m-69)/12)
for b in range(int(T['total']/beat)+4):
    at=b*beat; bar=(b//4)%4
    add(mus,kick,at)
    if b%2==1: add(mus,clap,at)
    add(mus,hat,at+beat/2)
    if b%2: add(mus,hat*0.6,at+beat*0.75)
    for k in range(2):
        n=int(beat/2*SR*0.9); x=np.arange(n)/SR
        s=np.sign(np.sin(2*np.pi*f(bassn[bar])*x))*0.25+np.sin(2*np.pi*f(bassn[bar])*x)*0.5
        add(mus,s*env(n,0.003,0.12)*0.55,at+k*beat/2)
    n=int(0.18*SR); x=np.arange(n)/SR; st=np.zeros(n)
    for m in chords[bar]:
        for det in (-0.08,0.08): st+=2*((x*f(m+12+det))%1)-1
    st=lfilter(*butter(2,2500/(SR/2),'low'),st)*env(n,0.003,0.07)*0.12
    add(mus,st,at+beat/2)
    # pluck melody on 8ths every other bar
    if (b//4)%2==1:
        n=int(0.15*SR); x=np.arange(n)/SR; m=chords[bar][b%3]+24
        add(mus,np.sin(2*np.pi*f(m)*x)*env(n,0.002,0.06)*0.18,at)
mus/=np.max(np.abs(mus))+1e-9; mus*=0.5
voice=np.zeros(N)
def put(fn,at):
    d,sr=sf.read(fn)
    if d.ndim>1: d=d.mean(1)
    if sr!=SR: d=np.interp(np.arange(int(len(d)*SR/sr))*sr/SR,np.arange(len(d)),d)
    add(voice,d/np.max(np.abs(d))*0.9,at)
for i in range(10):
    put(f'vo_q{i}.wav',T['qst'][i]); put(f'vo_a{i}.wav',T['ast'][i])
put('vo_e0.wav',T['est'])
act=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.05*SR))/int(0.05*SR),'same')>0
g=np.where(act,0.25,1.0); k=int(0.12*SR); g=np.convolve(g,np.ones(k)/k,'same')
sfx=np.zeros(N)
n=int(0.45*SR); x=np.arange(n)/SR; wh=rng.standard_normal(n); out=np.zeros(n)
for seg in range(9):
    a=seg*n//9; b=(seg+1)*n//9; fc=300+4000*(seg/8)
    out[a:b]=lfilter(*butter(2,[fc*0.7/(SR/2),min(fc*1.4,20000)/(SR/2)],'band'),wh)[a:b]
whoosh=out*np.sin(np.pi*x/x[-1])**2*0.6
tn=int(0.07*SR); tx=np.arange(tn)/SR
tick=(np.sin(2*np.pi*1800*tx)+0.5*np.sin(2*np.pi*3600*tx))*env(tn,0.0005,0.012)*0.8
dn=int(0.6*SR); dx=np.arange(dn)/SR
ding=(np.sin(2*np.pi*1318.5*dx)+0.6*np.sin(2*np.pi*1975.5*dx)+0.3*np.sin(2*np.pi*2637*dx))*env(dn,0.002,0.18)*0.45
pn=int(0.12*SR); px=np.arange(pn)/SR
pop=np.sin(2*np.pi*np.cumsum(np.linspace(900,400,pn))/SR)*env(pn,0.001,0.03)*0.7
for i,s0 in enumerate(T['starts']):
    if i>0: add(sfx,whoosh,s0-0.22)
    for k in range(3): add(sfx,tick,T['cds'][i]+0.6*k)
    add(sfx,ding,T['reveals'][i]); add(sfx,pop,T['reveals'][i])
mix=mus*g*0.55+voice+sfx*0.5
mix=mix[:int(T['total']*SR)]; mix/=np.max(np.abs(mix))*1.05
sf.write('mix_raw.wav',np.stack([mix,mix],1),SR)
print('ok')
