# overlay captions on the 3D story clips: python3 story_ov.py in.mp4 out.mp4
import sys, subprocess, numpy as np, cairocffi as C, v
from v import txt, pop, rr, rgb, INK
W,H,FPS=1080,1920,30
CAP=[(0.15,3.6,'HE ATE EVERY DAY.',(1,1,1)),(4.5,8.0,'THEY LAUGHED.',(1,.35,.3)),(8.2,10.8,'THAT NIGHT HE DECIDED.',(1,1,1)),
     (10.9,13.6,'DAY 1',(1,.6,.2)),(13.7,16.4,'DAY 30',(1,.6,.2)),(16.5,18.6,'DAY 120',(1,.6,.2)),(18.7,20.8,'DAY 365',(1,.6,.2)),
     (21.0,26.6,'RACE DAY.',(1,1,1)),(26.65,28.0,'1ST.',(1,.85,.2)),(28.0,31.5,'THEY STOPPED LAUGHING.',(1,1,1))]
HAHA=[(4.0,'HAHA',700,620),(4.7,'LOOK AT HIM!',760,760),(5.5,'HAHAHA',640,520),(6.3,'HAHA',820,900)]
def frame(c,t):
    for a,b,s,col in CAP:
        if a<=t<b: pop(c,s,540,300,150 if len(s)<10 else 104,t-a,col,18)
    for a,s,x,y in HAHA:
        u=t-a
        if 0<=u<1.4:
            k=max(.01,min(1,u/.12)); c.save(); c.translate(x,y); c.scale(k,k); c.select_font_face('Anton'); c.set_font_size(54); w=c.text_extents(s)[2]+36
            rr(c,-w/2,-46,w,72,18); rgb(c,(1,1,1)); c.fill_preserve(); rgb(c,INK); c.set_line_width(5); c.stroke(); txt(c,s,0,16,54,INK); c.restore()
    if t>=29.6: pop(c,'FOLLOW FOR PART 2',540,1560,70,t-29.6,(1,1,1),14)
inp,out=sys.argv[1:3]
d=subprocess.Popen(f'ffmpeg -v error -i {inp} -f rawvideo -pix_fmt bgra -'.split(),stdout=subprocess.PIPE)
e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {out}'.split(),stdin=subprocess.PIPE)
i=0
while True:
    buf=d.stdout.read(W*H*4)
    if len(buf)<W*H*4: break
    a=np.frombuffer(buf,np.uint8).reshape(H,W,4).copy()
    su=C.ImageSurface.create_for_data(memoryview(a.reshape(-1)),C.FORMAT_RGB24,W,H); c=C.Context(su); frame(c,i/FPS); su.flush()
    e.stdin.write(a.tobytes()); i+=1
e.stdin.close(); e.wait(); print('frames',i)
