import soundfile as sf, json
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
lines=["Wait for number one, trust me.","This dunk got soaked instantly.",
"Perfect dive form, then the pool just completely explodes.",
"This jet ski turned the whole lake into a wall of spray.",
"He ran full speed and hit that pond like a meteor.",
"But nothing beats a thirty ton whale doing a belly flop."]
out=[]
for i,l in enumerate(lines):
    s,sr=k.create(l,voice="am_puck",speed=1.12,lang="en-us")
    sf.write(f"vo{i}.wav",s,sr); out.append({"text":l,"dur":len(s)/sr})
json.dump(out,open("vo.json","w"),indent=1); print(out)
