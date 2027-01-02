# overlay for STONES01 (stones.js), real video time. python3 stones_ov.py in.mp4 out.mp4
# New style (user 2027-01-01): ONE big question caption at the top, almost no other text, no %, no labels.
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles')
from v import txt, pop, cl, lp
W,H,FPS=1080,1920,30
OR=(1,.6,.18); WH=(1,1,1); GR=(.75,.8,.9)
DAYS=[(3.15,5.5,'DAY 1'),(5.75,7.8,'DAY 47'),(8.05,10.1,'DAY 180'),(10.35,12.5,'DAY 364')]
def frame(c,t):
    if t<20.2:
        a=1-cl((t-19.9)/.3)
        txt(c,'WHY IS HE CARRYING',540,250,78,WH,a,14); txt(c,'STONES?',540,360,118,OR,a,18)
    else:
        u=t-20.2
        pop(c,'HE WAS BUILDING',540,250,84,u,WH,14)
        if u>.7: pop(c,'A WAY ACROSS.',540,360,108,u-.7,OR,18)
    for a,b,s in DAYS:
        if a<=t<b:
            al=cl((t-a)/.15)*(1-cl((t-b+.2)/.2)); txt(c,s,540,1330,64,GR,al,10)
    if t>28.9: pop(c,'WOULD YOU HAVE LAUGHED?',540,1240,70,t-28.9,WH,14)
    if t>29.8: pop(c,'FOLLOW FOR PART 2',540,1340,58,t-29.8,(.75,.9,1),12)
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
