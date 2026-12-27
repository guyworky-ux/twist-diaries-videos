# final mix for the long video: music 12 dB under sfx (cmix rule) + ducking on hits, then narration on top with the bed ducked under the voice
# -> imix.wav at -14 LUFS (numpy gain + limiter, as mux.py)
import numpy as np, soundfile as sf, scipy.signal as S, pyloudnorm as pl
from scipy.ndimage import minimum_filter1d, uniform_filter1d
m,sr=sf.read('iraw.wav'); s,_=sf.read('isfx.wav'); v,_=sf.read('ivoice.wav'); n=len(s)
m=np.pad(m[:n],((0,max(0,n-len(m))),(0,0))); v=v[:n]
rms=lambda x:np.sqrt((x**2).mean())+1e-12
def env(x,fc=4):
    e=np.abs(x if x.ndim==1 else x.max(1)); return S.sosfilt(S.butter(1,fc,'low',fs=sr,output='sos'),e)
act=lambda x:x[np.abs(x if x.ndim==1 else x.max(1))>1e-3]
m*=rms(act(s))/rms(m)*10**(-12/20)                 # music 12 dB under the hits
es=env(s); es/=es.max(); m*=10**((-6*np.clip(es*3,0,1))/20)[:,None]
bed=m+s
ev=env(v,6); ev/=np.percentile(ev[ev>1e-4],90); duck=10**((-8*np.clip(ev*1.5,0,1))/20)   # bed down 8 dB while he talks
bed*=duck[:,None]
vv=np.stack([v,v],1); vv*=rms(act(bed))/rms(act(v))*10**(5/20)   # voice ~5 dB over the (unducked) bed level
x=bed+vv
mt=pl.Meter(sr)
for it in range(7):
    g=10**((-14-mt.integrated_loudness(x))/20); x=x*g
    a=np.abs(x).max(axis=1); k=np.minimum(1,.6/np.maximum(a,1e-9)); k=uniform_filter1d(minimum_filter1d(k,1440),480); x=x*k[:,None]
sf.write('imix.wav',x.astype(np.float32),sr); print('LUFS',round(mt.integrated_loudness(x),2),'peak',round(20*np.log10(np.abs(x).max()),2))
print('music/sfx dB',round(20*np.log10(rms(act(m))/rms(act(s))),1))
