import sys,glob
from PIL import Image
D="/root/.claude/projects/-home-claude-twist-diaries-videos/f1a208d9-854d-57b6-a2a0-9d2c87bfcbb3/tool-results/"
n=sys.argv[1]; Wc,Hc=int(sys.argv[2]),int(sys.argv[3]); out=Image.new("RGB",(Wc,Hc))
for s in sys.argv[4:]:
    suf,x,y=s.split(":"); f=glob.glob(D+"*-"+suf+".jpg")[0]
    out.paste(Image.open(f).convert("RGB"),(int(x),int(y)))
out.save(f"img/{n}.jpg",quality=93); print(n,out.size)
