import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from isl_script import S
k=Kokoro('tts/kokoro-v1.0.onnx','tts/voices-v1.0.bin'); out=json.load(open('tts/dur.json'))
for key,t in S:
    if key not in sys.argv[1:]: continue
    x,sr=k.create(t,voice='am_michael',speed=1.08,lang='en-us'); nz=np.where(np.abs(x)>.01)[0]; x=x[max(0,nz[0]-600):nz[-1]+1500]
    sf.write(f'tts/{key}.wav',x,sr); out[key]=len(x)/sr; print(key,round(len(x)/sr,2),flush=True)
json.dump(out,open('tts/dur.json','w'))
