import sys,subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,info=m.transcribe(a,word_timestamps=True)
    segs=list(segs);print("==",f,info.language)
    out=[]
    for s in segs:
        print(f"[{s.start:.1f}-{s.end:.1f}] {s.text}")
        out+=[[round(w.start,2),round(w.end,2),w.word] for w in s.words]
    json.dump(out,open(f[:-4]+".words.json","w"))
