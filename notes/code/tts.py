import soundfile as sf, json
from kokoro_onnx import Kokoro
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")]
from fdr_voice import voice as _v, SPEED
VOICE=_v()
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
lines=["Wait for number one, trust me.",
"This soap bar hit the water and built a whole crown.",
"He picked the highest rock, and the lake fired right back.",
"Jungle jump, perfect form, and the pool absolutely exploded around him.",
"This ocean wave curled up and blew apart like a bomb.",
"But nothing beats a giant bucket dumping a tsunami on everyone."]
out=[]
for i,l in enumerate(lines):
    s,sr=k.create(l,voice=VOICE,speed=SPEED,lang="en-us")
    sf.write(f"vo{i}.wav",s,sr); out.append({"text":l,"dur":len(s)/sr})
json.dump(out,open("vo.json","w"),indent=1); print(out)
