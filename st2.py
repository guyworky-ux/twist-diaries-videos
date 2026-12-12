import sys,glob
from PIL import Image
D="/root/.claude/projects/-home-claude-twist-diaries-videos/67b8efaf-9215-58b1-83ea-a2a7dc15ca31/tool-results/"
n=sys.argv[1]; Wc,Hc=int(sys.argv[2]),int(sys.argv[3]); out=Image.new("RGB",(Wc,Hc))
for s in sys.argv[4:]:
    suf,x,y=s.split(":"); f=glob.glob(D+"*-"+suf+".jpg")[0]
    out.paste(Image.open(f).convert("RGB"),(int(x),int(y)))
out.save(f"img/{n}.jpg",quality=93); print(n,out.size)
