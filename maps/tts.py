import json,numpy as np,soundfile as sf,sys
from kokoro_onnx import Kokoro
from script import S
k=Kokoro('tts/kokoro-v1.0.onnx','tts/voices-v1.0.bin');out=[]
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
from scipy.signal import resample_poly
for i,(t,_,_) in enumerate(S):
    x,sr=k.create(t,voice='am_michael',speed=1.08,lang='en-us');nz=np.where(np.abs(x)>.01)[0];x=x[max(0,nz[0]-600):nz[-1]+1500]
    sf.write(f'tts/{i:02d}.wav',x,sr);s,_=m.transcribe(resample_poly(x,2,3).astype('float32'),language='en',word_timestamps=True)
    w=[(a.start,a.end,a.word.strip()) for q in s for a in q.words];out.append(dict(dur=len(x)/sr,words=[(float(a),float(b),c) for a,b,c in w]));print(i,round(len(x)/sr,2),' '.join(c for *_,c in w),flush=True)
json.dump(out,open('tts/t.json','w'));print(sum(o['dur'] for o in out))
