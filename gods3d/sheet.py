import sys,glob
from PIL import Image,ImageDraw
out,cols,*fs=sys.argv[1:];cols=int(cols);ims=[Image.open(f) for f in fs];w,h=ims[0].size
s=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)))
for i,(im,f) in enumerate(zip(ims,fs)):
    s.paste(im,(i%cols*w,i//cols*h));ImageDraw.Draw(s).text((i%cols*w+6,i//cols*h+6),f.split('/')[-1],fill='yellow')
s.save(out,quality=88)
