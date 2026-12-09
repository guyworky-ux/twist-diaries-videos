import soundfile as sf, json, sys, numpy as np
from kokoro_onnx import Kokoro
from fdr_voice import voice, SPEED
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines=json.load(open('lines.json')); V=voice(); out=[]
only=[int(a) for a in sys.argv[1:]]
old=json.load(open('vo.json')) if only else None
for i,l in enumerate(lines):
    if only and i not in only: out.append(old[i]); continue
    ph=k.tokenizer.phonemize(l,"en-us").replace("mˌæɹɐkˈeɪboʊ","mˌæɹəkˈaɪboʊ")
    s,sr=k.create(ph,voice=V,speed=SPEED,lang="en-us",is_phonemes=True)
    # trim silence
    a=np.where(np.abs(s)>0.01)[0]; s=s[max(0,a[0]-200):a[-1]+800]
    sf.write(f"vo{i}.wav",s,sr); out.append({"text":l,"dur":round(len(s)/sr,3)})
json.dump(out,open("vo.json","w"),indent=1)
for o in out: print(o['dur'],o['text'])
print('total',sum(o['dur'] for o in out))
