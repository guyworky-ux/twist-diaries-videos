import sys,subprocess,os
from PIL import Image,ImageDraw
ids=sys.argv[2:]; rows=[]
for id in ids:
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'clips/{id}.mp4']))
    fr=[]
    for k in range(10):
        t=d*k/10
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f'clips/{id}.mp4','-frames:v','1','-vf','scale=-2:150','/tmp/claude-0/mkf.jpg'])
        im=Image.open('/tmp/claude-0/mkf.jpg'); ImageDraw.Draw(im).text((3,3),f"{id} {t:.1f}",fill='yellow'); fr.append(im)
    W=sum(i.width for i in fr); r=Image.new('RGB',(W,150)); x=0
    for i in fr: r.paste(i,(x,0)); x+=i.width
    rows.append(r)
M=Image.new('RGB',(max(r.width for r in rows),150*len(rows)))
for k,r in enumerate(rows): M.paste(r,(0,150*k))
M.save(sys.argv[1])
