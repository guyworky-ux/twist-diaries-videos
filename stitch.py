# usage: python3 stitch.py name [cols rows]  -> takes newest cols*rows screenshots (row-major order) and writes img/name.jpg (black borders trimmed)
import sys,glob,os,numpy as np
from PIL import Image
D="/root/.claude/projects/-home-claude-twist-diaries-videos/4247dfed-21f3-56d5-8ddf-a159b9556090/tool-results/"
# usage: stitch.py name suf1 suf2 suf3 suf4  (suffixes of blob files in tile order); 9 suffixes = 3x3
name=sys.argv[1]; c=int(sys.argv[2]); sufs=sys.argv[3:]; r=len(sufs)//c
fs=[glob.glob(D+"mcp-remote-devices-blob-*-"+s+".jpg")[0] for s in sufs]
ims=[Image.open(f).convert("RGB") for f in fs]; w,h=ims[0].size
out=Image.new("RGB",(w*c,h*r))
for i,im in enumerate(ims): out.paste(im,((i%c)*w,(i//c)*h))
a=np.asarray(out).astype(int).sum(2); ys=np.where(a.max(1)>60)[0]; xs=np.where(a.max(0)>60)[0]
out=out.crop((xs[0]+2,ys[0]+2,xs[-1]-1,ys[-1]-1))
out.save(f"/home/claude/long/img/{name}.jpg",quality=93); print(name,out.size)
