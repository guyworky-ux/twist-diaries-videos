# Free procedural score + SFX for Gods Shorts (no copyrighted audio).
# usage: python3 gods_audio.py  -> reads timing.json + cuts.json, writes mix.wav
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000
def lp(x,f): return sosfilt(butter(4,f,'low',fs=SR,output='sos'),x)
def bp(x,f1,f2): return sosfilt(butter(2,[f1,f2],'band',fs=SR,output='sos'),x)
rng=np.random.default_rng(7)
def env(n,a=0.01,r=0.5):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/r); return e
def boom(dur=1.4,f0=70,f1=32,amp=1.0):
    n=int(dur*SR); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*6)
    ph=2*np.pi*np.cumsum(f)/SR; s=np.sin(ph)*env(n,0.003,0.45)
    s+=lp(rng.standard_normal(n),900)*env(n,0.001,0.08)*0.6
    return s*amp
def whoosh(dur=0.45,amp=0.5):
    n=int(dur*SR); x=rng.standard_normal(n); out=np.zeros(n); seg=n//12
    for i in range(12):
        fc=300+i*450; y=bp(x[i*seg:(i+1)*seg+1],fc*0.7,fc*1.3); out[i*seg:i*seg+len(y)]=y[:len(out[i*seg:i*seg+len(y)])]
    w=np.sin(np.linspace(0,np.pi,n))**2; return out*w*amp
def riser(dur=2.0,amp=0.5):
    n=int(dur*SR); t=np.arange(n)/SR; f=200+1800*(t/dur)**2
    tone=np.sin(2*np.pi*np.cumsum(f)/SR)*0.3+bp(rng.standard_normal(n),400,6000)*0.8
    return tone*(t/dur)**2*amp
def kick(amp=0.5):
    n=int(0.35*SR); t=np.arange(n)/SR; f=40+80*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.12)*amp
def score(total,hits):
    n=int(total*SR); t=np.arange(n)/SR; m=np.zeros(n)
    prog=[(55.0,(1,1.19,1.5)),(43.65,(1,1.26,1.5)),(36.7,(1,1.19,1.5)),(41.2,(1,1.26,1.5))]  # Am F Dm E
    bar=4.0
    for i in range(int(total/bar)+1):
        root,ch=prog[i%4]; s=int(i*bar*SR); e=min(n,int((i+1)*bar*SR)+SR//2)
        if s>=n: break
        tt=np.arange(e-s)/SR; seg=np.zeros(e-s)
        for r in ch:
            for o,a in [(1,0.5),(2,0.25),(4,0.08)]:
                f=root*r*o; seg+=a*(2*((tt*f)%1)-1)*0.5 + a*np.sin(2*np.pi*f*tt)
        fade=np.minimum(1,np.minimum(tt/0.6,(tt[-1]-tt+1e-9)/0.6))
        m[s:e]+=lp(seg,700)*fade*0.18
    # heartbeat pulse at 100 bpm, after hook
    beat=0.6
    for k_ in np.arange(1.0,total-3.0,beat):
        s=int(k_*SR); kk=kick(0.35); m[s:s+len(kk)]+=kk[:len(m[s:s+len(kk)])]
    # wind
    m+=lp(rng.standard_normal(n),400)*0.03
    for (ht,kind) in hits:
        s=int(ht*SR)
        if kind=="boom": x=boom()
        elif kind=="whoosh": x=whoosh(); s-=int(0.3*SR)
        elif kind=="riser": x=riser(); s-=len(x)
        else: x=boom(2.2,90,28,1.3)
        s=max(0,s); m[s:s+len(x)]+=x[:len(m[s:s+len(x)])]
    return m
if __name__=="__main__":
    import sys
    from scipy.signal import resample_poly
    tm=json.load(open("timing.json")); total=tm["total"]; hits=json.load(open("cuts.json"))
    v,vsr=sf.read("voice.wav"); v=resample_poly(v,SR,vsr)
    m=score(total,hits); n=max(len(m),len(v)); v=np.pad(v,(0,n-len(v))); m=np.pad(m,(0,n-len(m)))
    # duck music under voice
    e=np.sqrt(np.abs(lp(v**2,8))); e=e/(e.max()+1e-9); duck=1-0.55*np.clip(e*4,0,1)
    m=m*duck; m=m/ (np.abs(m).max()+1e-9)*0.32
    mix=v/(np.abs(v).max()+1e-9)*0.9+m
    mix[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))
    sf.write("mix.wav",(mix/np.abs(mix).max()*0.95).astype(np.float32),SR); print("mix ok",n/SR)
