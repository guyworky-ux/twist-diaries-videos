import json, sys, os, numpy as np
from kokoro_onnx import Kokoro
VOICE=sys.argv[1]; SPEED=float(sys.argv[2]); chs=set(int(x) for x in sys.argv[3].split(","))
k=Kokoro("/home/claude/tts/kokoro.onnx","/home/claude/tts/voices.bin")
segs=json.load(open("script.json")); os.makedirs("lines",exist_ok=True)
def trim(a,thr=0.01):
    idx=np.where(np.abs(a)>thr)[0]
    return a[max(0,idx[0]-240):idx[-1]+480] if len(idx) else a
for s in segs:
    if s["ch"] not in chs: continue
    for i,l in enumerate(s["lines"]):
        fn=f"lines/{s['ch']:02d}_{i:02d}.npy"
        if os.path.exists(fn): continue
        a,sr=k.create(l,voice=VOICE,speed=SPEED,lang="en-us"); np.save(fn,trim(a).astype(np.float32))
    print("done",s["ch"],flush=True)
