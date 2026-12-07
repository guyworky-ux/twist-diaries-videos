import json,soundfile as sf
from kokoro_onnx import Kokoro
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")]
from fdr_voice import voice as _v, SPEED
VOICE=_v()
k=Kokoro("../kokoro-v1.0.onnx","../voices-v1.0.bin")
c=json.load(open('long.json'))
items=[('intro',c['intro']['line'])]+[(f"e{e['rank']}",e['line']) for e in c['entries']]+[('outro',c['outro']['line'])]
out={}
for n,l in items:
    s,sr=k.create(l,voice=VOICE,speed=SPEED,lang="en-us")
    sf.write(f"vo_{n}.wav",s,sr); out[n]=len(s)/sr
json.dump(out,open('vo_long.json','w'),indent=1); print(out)
