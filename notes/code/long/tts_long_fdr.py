"""python3 tts_long.py spec.json  -> writes <spec.tts>/NNN.wav for every card (Kokoro am_michael, calm)."""
import json,sys,os,numpy as np
import espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path());EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from kokoro import KPipeline
from misaki import espeak
import soundfile as sf
S=json.load(open(sys.argv[1]));os.makedirs(S["tts"],exist_ok=True)
p=KPipeline(lang_code='a');p.g2p.fallback=espeak.EspeakFallback(british=False)
for i,it in enumerate(S["items"]):
    if it["type"]!="card":continue
    o=f"{S['tts']}/{i:03d}.wav"
    if os.path.exists(o) and not "--force" in sys.argv:continue
    a=np.concatenate([x[2] for x in p(it["narr"],voice='am_michael',speed=float(S.get("speed",1.0)))])
    a=a/np.abs(a).max()*0.6;sf.write(o,a,24000);print(i,round(len(a)/24000,1),flush=True)
