# usage: st.py name W H suf:x:y ...  (tiles 800x600 placed at x,y on a WxH canvas)
import sys,glob
from PIL import Image
D="/root/.claude/projects/-home-claude-twist-diaries-videos/f04e7faa-e824-57ef-912f-7f404e9adb29/tool-results/"
n=sys.argv[1]; Wc,Hc=int(sys.argv[2]),int(sys.argv[3]); out=Image.new("RGB",(Wc,Hc))
for s in sys.argv[4:]:
    suf,x,y=s.split(":"); f=glob.glob(D+"mcp-remote-devices-blob-*-"+suf+".jpg")[0]
    out.paste(Image.open(f).convert("RGB"),(int(x),int(y)))
out.save(f"img/{n}.jpg",quality=93); print(n,out.size)
