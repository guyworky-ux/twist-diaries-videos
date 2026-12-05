import soundfile as sf, json
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
lines=["Wait for number one, trust me.",
"He filmed his own cannonball, and the pool swallowed him whole.",
"Five friends, one jump, and the whole pool exploded at once.",
"One tiny pin, and this water balloon just detonates in slow motion.",
"This geyser waited all day just to blast water into the sky.",
"But nothing beats the ocean punching a rock this hard."]
out=[]
for i,l in enumerate(lines):
    s,sr=k.create(l,voice="am_puck",speed=1.12,lang="en-us")
    sf.write(f"vo{i}.wav",s,sr); out.append({"text":l,"dur":len(s)/sr})
json.dump(out,open("vo.json","w"),indent=1); print(out)
