# usage: python3 mux.py sfx.wav out.mp4 p0.mp4 p1.mp4 ...   -> sfx-only mix at -14 LUFS (numpy gain+limit, AAC 256k)
import sys, subprocess, numpy as np, soundfile as sf, pyloudnorm as pl
wav,out,parts=sys.argv[1],sys.argv[2],sys.argv[3:]
open('list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy vid.mp4'.split(),check=True)
x,sr=sf.read(wav); m=pl.Meter(sr)
for it in range(7):
    g=10**((-14-m.integrated_loudness(x))/20); x=x*g
    pk=.52; a=np.abs(x).max(axis=1); k=np.minimum(1,pk/np.maximum(a,1e-9))
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    k=uniform_filter1d(minimum_filter1d(k,1440),480); x=x*k[:,None]
sf.write('mix.wav',x,sr)
subprocess.run(f'ffmpeg -v error -y -i vid.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest {out}'.split(),check=True)
r=subprocess.run(f'ffmpeg -hide_banner -i {out} -af ebur128=peak=true -f null -'.split(),capture_output=True,text=True).stderr
print([l.strip() for l in r.splitlines() if l.strip().startswith(('I:','Peak:'))][-2:])
