import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, lfilter
SR=48000; D=34.5; N=int(SR*D); t=np.arange(N)/SR
def note(f,start,dur,amp,kind="pad"):
    i0=int(start*SR); n=int(dur*SR); tt=np.arange(n)/SR
    if kind=="pad":
        w=sum(np.sin(2*np.pi*f*k*tt+k)/k**1.6 for k in (1,2,3))*0.5+0.3*np.sin(2*np.pi*f*1.003*tt)
        env=np.minimum(1,tt/0.8)*np.minimum(1,(dur-tt)/1.0)
    else:  # music box
        w=np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*f*3*tt)*np.exp(-tt*8)+0.2*np.sin(2*np.pi*f*4.2*tt)*np.exp(-tt*12)
        env=np.exp(-tt*2.2)*np.minimum(1,tt/0.004)
    seg=w*env*amp; k=min(n,N-i0); out[i0:i0+k]+=seg[:k]
out=np.zeros(N)
m=lambda n: 440*2**((n-69)/12)
chords=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]]   # Am7 Fmaj7 Cmaj7 G7 - dreamy
bar=3.2
for b in range(int(D/bar)+1):
    for n_ in chords[b%4]: note(m(n_),b*bar,bar+1.2,0.05,"pad")
    note(m(chords[b%4][0]-12),b*bar,bar+1.0,0.06,"pad")
mel=[76,72,74,71, 72,69,71,67, 72,76,79,76, 74,71,72,74]
for i in range(int(D/0.4)):
    if i%2==0 or i%7==3:
        note(m(mel[i%16]),i*0.4,1.8,0.09,"box")
# reverb
ir=np.random.default_rng(1).standard_normal(int(SR*2.5))*np.exp(-np.arange(int(SR*2.5))/SR*2.2)
ir=lfilter(*butter(2,4000/(SR/2)),ir); ir/=np.sqrt((ir**2).sum())
wet=fftconvolve(out,ir)[:N]; mix=0.55*out+0.8*wet
mix=lfilter(*butter(2,[120/(SR/2),7000/(SR/2)],btype="band"),mix)
# lofi wobble
mix*=1+0.03*np.sin(2*np.pi*0.4*t)
mix=mix/np.abs(mix).max()*0.9
fade=np.minimum(1,np.minimum(t/0.3,(D-t)/1.0)); mix*=fade
sf.write("dream34.wav",mix.astype(np.float32),SR)
