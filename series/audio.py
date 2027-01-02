import json,numpy as np,soundfile as sf,scipy.signal as S
SR=24000; T=json.load(open('timeline.json')); N=int(T['total']*SR)+SR
voice=np.zeros(N)
for i,(st,d,g) in enumerate(T['shots']):
    x,sr=sf.read(f'l{i:02d}.wav'); assert sr==SR; a=int(st*SR); voice[a:a+len(x)]+=x
# own music-box melody, A minor, 84 BPM (original composition)
B=60/84; t=np.arange(N)/SR; mus=np.zeros(N)
def note(f,start,dur,amp=.2,kind='box'):
    a=int(start*SR); n=int(dur*SR); tt=np.arange(n)/SR
    if kind=='box': y=(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*2*f*tt)+.15*np.sin(2*np.pi*3.01*f*tt))*np.exp(-tt*3.2)
    elif kind=='pad': y=(np.sin(2*np.pi*f*tt)+.5*np.sin(2*np.pi*f*1.003*tt)+.3*np.sin(2*np.pi*f*2*tt))*np.minimum(1,tt/.6)*np.minimum(1,(dur-tt)/.6)
    else: y=np.sin(2*np.pi*f*tt)*np.exp(-tt*5)
    e=min(N,a+n)
    if e>a: mus[a:e]+=y[:e-a]*amp
hz=lambda m:440*2**((m-69)/12)
mel=[69,72,76,74,72,71,72,76, 69,72,76,79,77,76,74,72, 65,69,72,71,69,67,69,72, 64,68,71,74,72,71,68,64]
chords=[(57,60,64),(53,57,60),(48,52,55),(52,56,59)]
k=0; b=0
while b*B<T['total']:
    for j in range(8):
        note(hz(mel[(k*8+j)%32]),(b+j*.5)*B,1.2,.16,'box')
    ch=chords[k%4]; [note(hz(m),b*B,4*B+.2,.045,'pad') for m in ch]; note(hz(ch[0]-12),b*B,2.5,.18,'bass')
    b+=4; k+=1
# drop-outs: 'zero' line, 'she was wrong', and the final reveal
def duck(a,b_,lvl): i,j=int(a*SR),int(b_*SR); mus[i:j]*=lvl
sh=T['shots']
duck(sh[4][0]-.2,sh[4][0]+sh[4][1]+.5,.15); duck(sh[14][0]+sh[14][1]*.55,T['total'],.0)
def boom(at,amp=.6):
    a=int(at*SR); n=int(1.2*SR); tt=np.arange(n)/SR; y=np.sin(2*np.pi*np.cumsum(120*np.exp(-tt*6)+38)/SR)*np.exp(-tt*3); e=min(N,a+n); mus[a:e]+=y[:max(0,e-a)]*amp
boom(sh[4][0]+sh[4][1]*.6,.5); boom(sh[11][0]+.3,.35); boom(sh[14][0]+sh[14][1]*.62,.8)
# sparkle chime at 0 -> 1
for q in range(6): note(hz(88+q*2),sh[11][0]+.2+q*.05,.8,.05,'box')
# mix: music 14 dB under the voice, ducked under speech
env=np.convolve(np.abs(voice),np.ones(2400)/2400,'same'); d=1-.5*np.clip(env/ (env.max()*.3),0,1)
m=mus/np.abs(mus).max()*10**(-14/20)*np.abs(voice).max()*d
out=voice+m; out=np.stack([out,out],1)
sf.write('ep_mix_raw.wav',out,SR)
print('ok',len(out)/SR)
