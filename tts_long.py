# Long-form TTS: chaptered script -> voice.wav + timing.json (lines with chapter ids; 1.6s gap before each chapter for its card)
import json, sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
VOICE=sys.argv[1]; SPEED=float(sys.argv[2]); SCRIPT=sys.argv[3] if len(sys.argv)>3 else "script.json"
k=Kokoro("/home/claude/tts/kokoro.onnx","/home/claude/tts/voices.bin")
segs=json.load(open(SCRIPT)); sr=24000
def trim(a,thr=0.01):
    idx=np.where(np.abs(a)>thr)[0]
    return a[max(0,idx[0]-240):idx[-1]+480] if len(idx) else a
pieces=[]; t=0.0; out=[]; chapters=[]
for s in segs:
    if s.get("name"):
        g=1.9; pieces.append(np.zeros(int(g*sr))); chapters.append({"ch":s["ch"],"name":s["name"],"title":s["title"],"card":t+0.15}); t+=g
    for i,l in enumerate(s["lines"]):
        a,sr=k.create(l,voice=VOICE,speed=SPEED,lang="en-us"); a=trim(a)
        gap=0.06 if i else 0.12
        pieces.append(np.zeros(int(gap*sr))); t+=gap
        out.append({"text":l,"start":t,"end":t+len(a)/sr,"ch":s["ch"]}); pieces.append(a); t+=len(a)/sr
    print(s["ch"],round(t,1),flush=True)
pieces.append(np.zeros(int(20.0*sr))); t+=20.0   # end-screen area
sf.write("voice.wav",np.concatenate(pieces).astype(np.float32),sr)
json.dump({"lines":out,"chapters":chapters,"total":t,"voice":VOICE},open("timing.json","w"),indent=1)
print("TOTAL",round(t,2))
