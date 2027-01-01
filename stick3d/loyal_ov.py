# overlay for LOYAL01 (loyal.js): python3 loyal_ov.py in.mp4 out.mp4   (times are REAL video time; freeze 20.0-20.35 shifts later warped keys by +.35)
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles')
from v import txt, pop, rr, rgb, INK, cl, lp, back, out
from math import pi
W,H,FPS=1080,1920,30; B=60/128; FZ=.35
R=lambda t: t if t<20.0 else t+FZ
M_OUT,T_OUT,D_OUT,CATCH,WIN=3.6,12.9,R(21.85),R(20.8),R(26.6)
HITS=[2.8,3.75,14.9,15.8,16.7,17.6]
NAMES=[('MONEY',(.22,.88,.48)),('TALENT',(1,.8,.13)),('MADNESS',(1,.16,.23)),('LOYALTY',(.62,.5,1))]
PUR=(.7,.6,1)
WORDS=[(3.0,4.5,"HE WON'T PUT HIM DOWN",PUR),(5.45,6.6,'FLYING KICK!',(1,.8,.13)),(8.1,9.3,'ALMOST...',(1,1,1)),(9.85,10.9,'GROUND POUND',(1,.3,.3)),
       (10.95,12.3,'WAVE!!',(.55,.8,1)),(18.2,19.95,"HE'S AT 3%...",PUR),(R(20.45),CATCH,'EVERYTHING FELL',(1,1,1)),(CATCH+.05,CATCH+1.6,'HE WOKE UP.',(1,.55,.15))]
def picks(c,t):
    if t>2.6: return
    a=1-cl((t-2.2)/.4); pop(c,'WHO DO YOU PICK?',540,470,96,t,(1,1,1),18)
    for i,(nm,col) in enumerate(NAMES):
        u=t-.3-i*B
        if u<0: continue
        x=290+500*(i%2); y=600+100*(i//2); s=lp(1.4,1,back(cl(u/.2)))
        c.save(); c.translate(x,y); c.scale(s,s); rr(c,-230,-40,460,80,40); rgb(c,INK,.85*a); c.fill_preserve(); rgb(c,col,a); c.set_line_width(6); c.stroke()
        c.arc(-190,0,30,0,2*pi); rgb(c,col,a); c.fill(); txt(c,str(i+1),-190,15,44,INK,a); txt(c,nm,25,17,46,col,a); c.restore()
def head(c,t):
    txt(c,'WHO GETS 100%?',540,190,82,(1,1,1),1,14)
    if 2.6<t<R(20.45):
        k=sum(1 for h in HITS if t>=h); a=cl((t-2.6)/.2)
        c.save(); c.translate(500,1330); rr(c,-380,-58,760,124,24); rgb(c,INK,.8*a); c.fill()
        txt(c,'HE CARRIES HIS HURT FRIEND',0,-6,52,PUR,a,0); txt(c,'HITS TAKEN: %d'%k,0,48,46,(1,1,1),a,0); c.restore()
def stamp(c,s,x,y,u,col):
    if u<0 or u>1.4: return
    k=lp(2.2,1,out(u/.18)); a=cl(u/.08)*(1-cl((u-1.1)/.3))
    c.save(); c.translate(x,y); c.rotate(-.15); c.scale(k,k); c.select_font_face('Anton'); c.set_font_size(110); e=c.text_extents(s)
    rr(c,-e[2]/2-26,-96,e[2]+52,124,12); rgb(c,col,a); c.set_line_width(12); c.stroke(); txt(c,s,0,0,110,col,a,14); c.restore()
def frame(c,t):
    if t<WIN: head(c,t)
    picks(c,t)
    for a,b,s,col in WORDS:
        if a<=t<b: pop(c,s,540,1100,120 if len(s)<10 else 86,t-a,col,20)
    stamp(c,'MONEY OUT',540,960,t-M_OUT-.1,(1,.2,.2)); stamp(c,'TALENT OUT',540,960,t-T_OUT,(1,.2,.2)); stamp(c,'MADNESS OUT',540,960,t-D_OUT-.1,(1,.2,.2))
    if t>=WIN:
        u=t-WIN; pop(c,'LOYALTY 100%',540,230,112,u,PUR,20)
        if u>.9: pop(c,'HE CARRIED HIM THE WHOLE FIGHT',540,370,62,u-.9,(1,1,1),14)
        if u>2.2: pop(c,'THEN HE GOT CARRIED.',540,460,74,u-2.2,(1,.55,.15),16)
        if u>3.5: pop(c,'DID YOUR PICK MAKE IT?',540,1430,70,u-3.5,(1,1,1),14)
        if u>4.1: pop(c,'FOLLOW FOR ROUND 2',540,1520,62,u-4.1,(.75,.9,1),12)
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
