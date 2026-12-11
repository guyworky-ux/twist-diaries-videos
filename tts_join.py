import json, numpy as np, soundfile as sf
segs=json.load(open("script.json")); sr=24000; pieces=[]; t=0.0; out=[]; chapters=[]
for s in segs:
    if s.get("name"):
        g=1.9; pieces.append(np.zeros(int(g*sr))); chapters.append({"ch":s["ch"],"name":s["name"],"title":s["title"],"card":t+0.15}); t+=g
    for i,l in enumerate(s["lines"]):
        a=np.load(f"lines/{s['ch']:02d}_{i:02d}.npy"); gap=0.06 if i else 0.12
        pieces.append(np.zeros(int(gap*sr))); t+=gap
        out.append({"text":l,"start":t,"end":t+len(a)/sr,"ch":s["ch"]}); pieces.append(a); t+=len(a)/sr
pieces.append(np.zeros(int(20.0*sr))); t+=20.0
sf.write("voice.wav",np.concatenate(pieces).astype(np.float32),sr)
json.dump({"lines":out,"chapters":chapters,"total":t,"voice":"am_fenrir"},open("timing.json","w"),indent=1)
print("TOTAL",round(t,2),"lines",len(out))
