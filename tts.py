# Gods TTS v2: faster, no long gaps. usage: python3 tts.py <voice> <speed>
import json, sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
VOICE=sys.argv[1] if len(sys.argv)>1 else "am_onyx"; SPEED=float(sys.argv[2]) if len(sys.argv)>2 else 1.1
k = Kokoro("/home/claude/tts/kokoro.onnx", "/home/claude/tts/voices.bin")
lines = json.load(open("script.json"))
out=[]; t=0.0; pieces=[]; sr=24000
def trim(a,thr=0.01):
    idx=np.where(np.abs(a)>thr)[0]
    return a[max(0,idx[0]-240):idx[-1]+480] if len(idx) else a
for i,l in enumerate(lines):
    a,sr = k.create(l, voice=VOICE, speed=SPEED, lang="en-gb" if VOICE.startswith("b") else "en-us")
    a=trim(a); gap = 0.12 if i else 0.05
    pieces.append(np.zeros(int(gap*sr))); t+=gap
    out.append({"text":l,"start":t,"end":t+len(a)/sr}); pieces.append(a); t+=len(a)/sr
pieces.append(np.zeros(int(3.0*sr))); t+=3.0
sf.write("voice.wav", np.concatenate(pieces).astype(np.float32), sr)
json.dump({"lines":out,"total":t,"voice":VOICE}, open("timing.json","w"), indent=1)
print(round(t,2)); [print(i,round(o["start"],2),round(o["end"],2)) for i,o in enumerate(out)]
