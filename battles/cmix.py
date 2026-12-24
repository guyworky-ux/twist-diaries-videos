# Mix for country battles: music stays clearly UNDER the hits.
# usage: python3 cmix.py raw.wav sfx.wav seconds out.wav
# - music sits MUSIC_DB below the sound effects (RMS), measured, not guessed
# - extra ducking: every hit pushes the music down DUCK_DB for a moment
# The user said on 2026-12-24 that the music was too loud (old mix: music*0.42, about 3 dB under the hits).
import sys, subprocess, numpy as np, scipy.io.wavfile as WV, scipy.signal as S
MUSIC_DB=-12.0   # music RMS relative to sfx RMS
DUCK_DB=-6.0     # extra cut while a hit rings
raw,sfx,sec,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
def rd(f):
    sr,a=WV.read(f); a=a.astype(np.float64)
    if a.ndim==1: a=np.stack([a,a],1)
    return sr,a
sr,m=rd(raw); sr2,s=rd(sfx); assert sr==sr2
n=int(sec*sr); m=np.pad(m[:n],((0,max(0,n-len(m[:n]))),(0,0))); s=np.pad(s[:n],((0,max(0,n-len(s[:n]))),(0,0)))
rms=lambda x:np.sqrt((x**2).mean())+1e-12
m*=rms(s)/rms(m)*10**(MUSIC_DB/20)
# envelope follower on the sfx (fast attack, ~250 ms release) -> ducking gain
e=np.abs(s).max(1); sos=S.butter(1,4,'low',fs=sr,output='sos'); env=S.sosfilt(sos,e); env/=env.max()+1e-12
duck=10**((DUCK_DB*np.clip(env*3,0,1))/20)
mix=m*duck[:,None]+s
mix=np.tanh(mix/np.abs(mix).max()*1.2)*.9
WV.write('premix.wav',sr,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i','premix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',out],check=True)
print('music vs sfx RMS after gain: %.1f dB, with ducking at hits: up to %.1f dB more'%(20*np.log10(rms(m)/rms(s)),DUCK_DB))
