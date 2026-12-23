import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv.pop(1),device="cpu",compute_type="int8",cpu_threads=2)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    try:
        segs=list(m.transcribe(a,word_timestamps=True,language="en",vad_filter=False)[0])
    except Exception as e:
        print("wt fail",f,e,flush=True);segs=list(m.transcribe(a,word_timestamps=False,language="en",vad_filter=False)[0])
    out=[];txt=[]
    for s in segs:
        for w in (s.words or []): out.append([round(w.start,2),round(w.end,2),w.word])
        txt.append(f"[{s.start:.1f}-{s.end:.1f}] {s.text}")
    json.dump(out,open(f[:-4]+".words.json","w"));open(f[:-4]+".txt","w").write("\n".join(txt));print("done",f,flush=True)
