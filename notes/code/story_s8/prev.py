import sys,subprocess,overlay as o
from PIL import Image
ts=[float(x) for x in sys.argv[2:]]; ims=[]
for t in ts:
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i','base.mp4','-frames:v','1','/tmp/claude-0/prev_p.png'])
    f=Image.open('/tmp/claude-0/prev_p.png').convert('RGBA'); f.alpha_composite(o.frame(t)); ims.append(f.convert('RGB').resize((360,640)))
n=len(ims); c=min(n,6); r=(n+c-1)//c
M=Image.new('RGB',(360*c,640*r))
for i,im in enumerate(ims): M.paste(im,(360*(i%c),640*(i//c)))
M.save(sys.argv[1])
