import json,numpy as np,soundfile as sf,re
from kokoro_onnx import Kokoro
from script import S
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin');out=[]
for i,(t,_) in enumerate(S):
    x,sr=k.create(t,voice='am_liam',speed=.92,lang='en-us');nz=np.where(np.abs(x)>.01)[0];x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'l{i:02d}.wav',x,sr); d=len(x)/sr
    ws=t.split(); wt=[len(re.sub(r'\W','',w))+2+(6 if w[-1] in '.?!' else 3 if w[-1] in ',' else 0)+(8 if '...' in w else 0) for w in ws]; T=sum(wt); a=.08; dd=d-.2; words=[]
    for w,q in zip(ws,wt): words.append((a,a+dd*q/T,w)); a+=dd*q/T
    out.append(dict(dur=d,words=words)); print(i,round(d,2),t)
json.dump(out,open('t.json','w')); print('total',sum(o['dur'] for o in out))
