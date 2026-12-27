import json,soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
from isl_script import S
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2); out={}
for k,t in S:
    x,sr=sf.read(f'tts/{k}.wav'); s,_=m.transcribe(resample_poly(x,2,3).astype('float32'),language='en',word_timestamps=True)
    w=[(round(a.start,2),a.word.strip()) for q in s for a in q.words]; out[k]=w
    print(k,' '.join(f'{b}@{a}' for a,b in w),flush=True)
json.dump(out,open('tts/words.json','w'))
