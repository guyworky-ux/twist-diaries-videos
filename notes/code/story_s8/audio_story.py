import json,numpy as np,soundfile as sf
from scipy.signal import butter,lfilter
SR=44100; T=json.load(open('timeline.json')); vo=json.load(open('vo.json'))
TOT=T['total']; N=int(TOT*SR)+SR; rng=np.random.default_rng(11)
VS=T['vstart']; words=T['words']
def wt(i,j): return [w for w in words if w[3]==i][j][1]
def add(buf,sig,at,g=1.0):
    i=int(at*SR)
    if i<0: sig=sig[-i:]; i=0
    if i>=len(buf): return
    j=min(len(buf),i+len(sig)); buf[i:j]+=g*sig[:j-i]
def env(n,a=0.005,d=0.2):
    x=np.arange(n)/SR; return np.minimum(1,x/a)*np.exp(-x/d)
f=lambda m:440*2**((m-69)/12)
bpm=98; beat=60/bpm
mus=np.zeros(N); pad=np.zeros(N)
kick=np.sin(2*np.pi*np.cumsum(np.linspace(130,42,int(0.35*SR)))/SR)*env(int(0.35*SR),0.002,0.14)
hp=butter(2,7000/(SR/2),'high'); hat=lfilter(*hp,rng.standard_normal(int(0.05*SR)))*env(int(0.05*SR),0.001,0.012)*0.35
prog=[[62,65,69],[58,62,65],[60,64,67],[57,61,64]]  # Dm Bb C A
bass=[38,34,36,33]
QR=[(VS[7]-0.1,wt(7,4)),(VS[10]-0.05,wt(10,9))]
lp=butter(2,1800/(SR/2),'low')
nb=int(TOT/beat)+2
for b in range(nb):
    at=b*beat; bar=(b//4)%4; ch=prog[bar]
    inq=any(a0<=at<a1 for a0,a1 in QR)
    if not inq:
        add(mus,kick,at,0.9 if b%4 in (0,2) else 0.5)
        add(mus,hat,at+beat/2)
        # arp 16ths pluck
        for k in range(4):
            m=ch[(b*4+k)%3]+12+(12 if k==3 else 0); n=int(0.16*SR); x=np.arange(n)/SR
            s=(2*((x*f(m))%1)-1)*0.5+np.sin(2*np.pi*f(m)*x)
            add(mus,lfilter(*lp,s)*env(n,0.002,0.06)*0.16,at+k*beat/4)
        n=int(beat*SR); x=np.arange(n)/SR
        add(mus,np.sin(2*np.pi*f(bass[bar])*x)*env(n,0.01,0.35)*0.5,at)
    # pad always
    if b%4==0:
        n=int(4*beat*SR); x=np.arange(n)/SR; s=np.zeros(n)
        for m in ch:
            for det in (-0.06,0.06): s+=np.sin(2*np.pi*f(m+det)*x)+0.3*np.sin(2*np.pi*2*f(m+det)*x)
        e=np.minimum(1,x/0.4)*np.minimum(1,(x[-1]-x)/0.4)
        add(pad,s*e*0.05,at)
mus=mus/ (np.max(np.abs(mus))+1e-9)*0.55 + pad/(np.max(np.abs(pad))+1e-9)*0.22
voice=np.zeros(N)
for i,v in enumerate(vo):
    d,sr=sf.read(f'vo{i}.wav'); d=d if d.ndim==1 else d.mean(1)
    if sr!=SR: d=np.interp(np.arange(int(len(d)*SR/sr))*sr/SR,np.arange(len(d)),d)
    add(voice,d/np.max(np.abs(d))*0.9,VS[i])
act=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.06*SR)),'same')>0
g=np.where(act,0.22,0.6); k=int(0.15*SR); g=np.convolve(g,np.ones(k)/k,'same')
sfx=np.zeros(N)
# whoosh
n=int(0.35*SR); x=np.arange(n)/SR; wh=rng.standard_normal(n); out=np.zeros(n)
for seg in range(8):
    a=seg*n//8; b=(seg+1)*n//8; fc=400+3500*(seg/7)
    out[a:b]=lfilter(*butter(2,[fc*0.7/(SR/2),min(fc*1.4,20000)/(SR/2)],'band'),wh)[a:b]
whoosh=out*np.sin(np.pi*x/x[-1])**2*0.35
pn=int(0.12*SR); pop=np.sin(2*np.pi*np.cumsum(np.linspace(900,450,pn))/SR)*env(pn,0.001,0.03)*0.5
bn=int(1.2*SR); bx=np.arange(bn)/SR
boom=(np.sin(2*np.pi*np.cumsum(np.linspace(90,30,bn))/SR)*env(bn,0.003,0.35)+lfilter(*butter(2,300/(SR/2),'low'),rng.standard_normal(bn))*env(bn,0.002,0.15)*0.6)*0.9
hn=int(0.18*SR); thump=np.sin(2*np.pi*np.cumsum(np.linspace(70,45,hn))/SR)*env(hn,0.003,0.06)
def heartbeat(at,dur,rate):
    t=at
    while t<at+dur: add(sfx,thump,t,0.9); add(sfx,thump,t+0.16*min(1,60/rate*2),0.6); t+=60/rate
rn=int(1.0*SR); rx=np.arange(rn)/SR
riser=lfilter(*butter(2,[800/(SR/2),6000/(SR/2)],'band'),rng.standard_normal(rn))*(rx/rx[-1])**2*0.35
def thunder(dur=2.5,crack=True):
    n=int(dur*SR); x=np.arange(n)/SR
    r=lfilter(*butter(2,180/(SR/2),'low'),rng.standard_normal(n))
    am=lfilter(*butter(1,6/(SR/2),'low'),np.abs(rng.standard_normal(n)))*4
    out=r*am*np.minimum(1,x/0.08)*np.exp(-x/(dur/3))*3
    if crack:
        cn=int(0.25*SR); out[:cn]+=lfilter(*butter(2,[1500/(SR/2),9000/(SR/2)],'band'),rng.standard_normal(cn))*env(cn,0.001,0.04)*1.2
    return out/np.max(np.abs(out))
def smash(dur=0.9):
    n=int(dur*SR); x=np.arange(n)/SR; out=np.zeros(n)
    for k in range(40):
        at=int(abs(rng.normal(0,0.12))*SR)
        if at>=n-2000: continue
        m=int(0.04*SR); fc=rng.uniform(2500,9000)
        tk=lfilter(*butter(2,[fc*0.8/(SR/2),min(fc*1.3,20000)/(SR/2)],'band'),rng.standard_normal(m))*env(m,0.0005,0.012)*rng.uniform(0.3,1)
        out[at:at+m]+=tk
    out+=lfilter(*butter(2,[1200/(SR/2),8000/(SR/2)],'band'),rng.standard_normal(n))*env(n,0.001,0.08)*0.8
    return out/np.max(np.abs(out))
SH=T['shots']
for i,s in enumerate(SH):
    if i>0: add(sfx,whoosh,s['start']-0.18)
add(sfx,boom,0.0,0.6)
add(sfx,boom,wt(0,10),0.8)
add(sfx,riser,wt(7,2)-1.0); add(sfx,boom,wt(7,2),0.9)
add(sfx,boom,wt(5,5),0.6); add(sfx,boom,wt(7,12),0.5); add(sfx,boom,wt(10,10),0.9); add(sfx,boom,wt(9,13),0.5); add(sfx,boom,wt(3,11),0.45)
for at in [wt(1,2),wt(1,6),wt(1,11),VS[2],wt(2,7),VS[3],wt(3,4),wt(3,9),wt(4,1),wt(4,6),wt(4,11),VS[5],wt(6,3),wt(6,4),wt(6,10),wt(6,12),wt(7,9),wt(7,14),VS[8],wt(8,10),wt(8,12),wt(9,2),wt(9,9),wt(10,2),wt(10,4),wt(10,6),VS[11],wt(11,8),VS[12]]: add(sfx,pop,at)
mix=mus*g+voice+sfx*0.55
mix=mix[:int(TOT*SR)]
fade=int(0.25*SR); mix[-fade:]*=np.linspace(1,0.3,fade)
mix/=np.max(np.abs(mix))*1.05
sf.write('mix_raw.wav',np.stack([mix,mix],1),SR); print('ok',len(mix)/SR)
