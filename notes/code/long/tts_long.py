import json,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("../kokoro-v1.0.onnx","../voices-v1.0.bin")
c=json.load(open('long.json'))
items=[('intro',c['intro']['line'])]+[(f"e{e['rank']}",e['line']) for e in c['entries']]+[('outro',c['outro']['line'])]
out={}
for n,l in items:
    s,sr=k.create(l,voice="am_puck",speed=1.12,lang="en-us")
    sf.write(f"vo_{n}.wav",s,sr); out[n]=len(s)/sr
json.dump(out,open('vo_long.json','w'),indent=1); print(out)
