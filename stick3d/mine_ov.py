# overlay for ESCAPE08 (mine.js), real video time. python3 stones_ov.py in.mp4 out.mp4
# New style (user 2027-01-01): ONE big question caption at the top, almost no other text, no %, no labels.
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles')
from v import txt, pop, cl, lp
W,H,FPS=1080,1920,30
OR=(1,.6,.18); WH=(1,1,1); GR=(.75,.8,.9)
def frame(c,t):
    if t<20.35:
        a=1-cl((t-20.05)/.3)
        txt(c,'WHY IS HE GOING',540,250,80,WH,a,14); txt(c,'DEEPER?',540,362,120,OR,a,18)
    elif t>20.7:
        u=t-20.7
        pop(c,'HE FOLLOWED',540,250,86,u,WH,14)
        if u>.7: pop(c,'THE AIR.',540,362,116,u-.7,OR,18)
    if 7.0<=t<8.9:
        al=cl((t-7.0)/.2)*(1-cl((t-8.7)/.2)); txt(c,'THE FLAME LEANED INTO THE DARK',540,1330,50,GR,al,10)
    if t>29.2: pop(c,'WILL THEY FOLLOW HIM?',540,1400,72,t-29.2,WH,14)
    if t>30.1: pop(c,'FOLLOW FOR PART 2',540,1480,54,t-30.1,(.75,.9,1),12)
if __name__=='__main__':
    inp,outp=sys.argv[1:3]
    d=subprocess.Popen(f'ffmpeg -v error -i {inp} -f rawvideo -pix_fmt bgra -'.split(),stdout=subprocess.PIPE)
    e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p {outp}'.split(),stdin=subprocess.PIPE)
    i=0
    while True:
        buf=d.stdout.read(W*H*4)
        if len(buf)<W*H*4: break
        a=np.frombuffer(buf,np.uint8).reshape(H,W,4).copy()
        su=C.ImageSurface.create_for_data(memoryview(a.reshape(-1)),C.FORMAT_RGB24,W,H); cx=C.Context(su); frame(cx,i/FPS); su.flush()
        e.stdin.write(a.tobytes()); i+=1
    e.stdin.close(); e.wait(); print('frames',i)
