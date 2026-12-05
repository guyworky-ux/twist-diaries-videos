import soundfile as sf, json
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
Q=["Only true animal lovers can score ten out of ten. First one, easy mode.","Second one.","Third one.",
"Like the video if you got the first three! Fourth one.","Number five.","Number six.","Seven, getting harder.",
"Number eight.","Nine, almost there.","Ready for the impossible one? Comment your score! Number ten."]
A=["Panda.","Parrot.","Gorilla.","Crocodile.","Polar bear.","Cheetah.","Rhino.","Sea otter.","Hedgehog.","Pangolin!"]
E=["Comment your score out of ten."]
out={}
for tag,L in (("q",Q),("a",A),("e",E)):
    out[tag]=[]
    for i,l in enumerate(L):
        s,sr=k.create(l,voice="am_puck",speed=1.12,lang="en-us")
        sf.write(f"vo_{tag}{i}.wav",s,sr); out[tag].append({"text":l,"dur":round(len(s)/sr,3)})
json.dump(out,open("vo.json","w"),indent=1); print(json.dumps(out))
