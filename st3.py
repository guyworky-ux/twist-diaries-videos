import glob
from PIL import Image
D="/root/.claude/projects/-home-claude-twist-diaries-videos/698c795a-fe0f-5f7d-af2f-8981aa110bdd/tool-results/"
def g(s): return Image.open(glob.glob(D+"*-"+s+".jpg")[0]).convert("RGB")
def mk(n,W,H,parts,crop=None):
    o=Image.new("RGB",(W,H))
    for s,x,y in parts: o.paste(g(s),(x,y))
    if crop: o=o.crop(crop)
    o.save(f"img/{n}.jpg",quality=93); print(n,o.size)
Q=lambda a,b,c,d:[(a,0,0),(b,800,0),(c,0,300),(d,800,300)]
mk("ursa",1600,900,Q("b7awlp","cjhwkj","6iknlh","xketem"))
mk("gemini",1600,900,Q("w2g3i6","rylvg5","v3ncim","5bdcca"))
mk("perc",1600,900,Q("r4ehw3","1suwdo","k4g98c","ecb88t"))
mk("cerberus",800,600,[("s2g8pi",0,0)])
mk("flax",1600,900,Q("2kgyv7","6msnb3","lt5k72","6m9e48"))
mk("icarus",1600,900,Q("oox7ax","wztkdf","flxec8","zt7pmm"))
mk("niobe",1600,600,[("rst4q7",0,0),("iwir60",800,0)])
mk("minos",800,600,[("achrbn",0,0)])
mk("minos2",800,600,[("qbqfzc",0,0)])
mk("k_akimov",800,993,[("rfr4fj",0,0),("yrxq9v",0,393)])
mk("pyre",800,600,[("9dvr7o",0,0)])
mk("nessus",800,600,[("lb6l7l",0,0)])
mk("scott",800,600,[("ujlf4i",0,0)])
mk("amphion",1090,600,[("erk1bs",0,0),("e7s27f",290,0)],(40,30,1060,540))
mk("ants",800,600,[("up5vki",0,0)],(120,110,660,520))
mk("cellini",800,600,[("0jb87s",0,0)],(0,0,800,430))
