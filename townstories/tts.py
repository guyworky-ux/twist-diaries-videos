import json,numpy as np,soundfile as sf,re,sys
from kokoro_onnx import Kokoro
from story import L
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin');out=[]
V=sys.argv[1] if len(sys.argv)>1 else 'am_liam'; SP=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
for i,(t,_) in enumerate(L):
    x,sr=k.create(t,voice=V,speed=SP,lang='en-us');nz=np.where(np.abs(x)>.01)[0];x=x[max(0,nz[0]-300):nz[-1]+900]
    sf.write(f'l{i:02d}.wav',x,sr); d=len(x)/sr
    ws=t.split(); wt=[len(re.sub(r'\W','',w))+1.5+(5 if w[-1] in '.?!' else 2.5 if w[-1] in ',' else 0) for w in ws]; T=sum(wt); a=.06; dd=d-.16; words=[]
    for w,q in zip(ws,wt): words.append((a,a+dd*q/T,w)); a+=dd*q/T
    out.append(dict(dur=d,words=words,text=t))
json.dump(out,open('t.json','w')); print('total voice',round(sum(o['dur'] for o in out),1),'words',sum(len(o['text'].split()) for o in out))
