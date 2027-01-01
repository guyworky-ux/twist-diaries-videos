# overlay for ESCAPE07 (quick.js): python3 quick_ov.py in.mp4 out.mp4
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles'); sys.path.insert(0,'/home/claude/g3')
from v import txt, pop, rr, rgb, INK, cl, lp, back, out
from loyal_ov import stamp
from math import pi
W,H,FPS=1080,1920,30; B=60/87
M_OUT,D_OUT,T_OUT,PAD0,EDGE,STAND=10.6,12.4,18.2,18.6,27.0,28.4
MINT=(.31,.88,.69)
NAMES=[('MONEY',(.22,.88,.48)),('MADNESS',(1,.16,.23)),('TALENT',(1,.8,.13)),('KNOWLEDGE',MINT)]
WORDS=[(3.35,4.8,'BUYING A FLOOR?',(.3,1,.55)),(5.0,6.2,'THE MORE HE FIGHTS...',(1,.3,.3)),(6.3,7.9,'HE STOPPED MOVING?',MINT),(8.0,9.0,'HE LAID DOWN??',MINT),
       (9.0,10.0,"HE'S BACK!",(1,.3,.3)),(10.0,11.4,"HE WOULDN'T LET GO",(.3,1,.55)),(14.0,15.4,'A VINE!',(1,.8,.13)),(16.6,17.6,'SNAP.',(1,1,1)),
       (19.3,21.8,'STAY FLAT.',MINT),(22.0,24.4,'MOVE SLOW.',MINT),(24.6,26.9,'NEVER FIGHT IT.',MINT)]
def picks(c,t):
    if t>2.9: return
    a=1-cl((t-2.5)/.4); pop(c,'WHO DO YOU PICK?',540,470,96,t,(1,1,1),18)
    for i,(nm,col) in enumerate(NAMES):
        u=t-.3-i*B
        if u<0: continue
        x=290+500*(i%2); y=600+100*(i//2); s=lp(1.4,1,back(cl(u/.2)))
        c.save(); c.translate(x,y); c.scale(s,s); rr(c,-230,-40,460,80,40); rgb(c,INK,.85*a); c.fill_preserve(); rgb(c,col,a); c.set_line_width(6); c.stroke()
        c.arc(-190,0,30,0,2*pi); rgb(c,col,a); c.fill(); txt(c,str(i+1),-190,15,44,INK,a); txt(c,nm,25,17,40 if len(nm)>8 else 46,col,a); c.restore()
def pad(t):
    if t<PAD0: return 0
    tot=(EDGE-PAD0)/B; n=min((t-PAD0)/B,tot); k=int(n); f=min(1,max(0,(n-k)/.6)); f=f*f*(3-2*f)
    return min(1,(k+f)/tot)
def frame(c,t):
    if t<STAND: txt(c,'WHO ESCAPES THE QUICKSAND?',540,190,70,(1,1,1),1,14)
    picks(c,t)
    for a,b,s,col in WORDS:
        if a<=t<b: pop(c,s,540,1100,120 if len(s)<10 else 86,t-a,col,20)
    stamp(c,'MONEY OUT',540,960,t-M_OUT,(1,.2,.2)); stamp(c,'MADNESS OUT',540,960,t-D_OUT,(1,.2,.2)); stamp(c,'TALENT OUT',540,960,t-T_OUT,(1,.2,.2))
    if PAD0-.3<t<EDGE+.5:
        d=2.75*(1-pad(t)); a=cl((t-PAD0+.3)/.3)
        c.save(); c.translate(500,1330); rr(c,-300,-50,600,100,24); rgb(c,INK,.8*a); c.fill(); txt(c,'EDGE: %.1f m'%d,0,26,70,MINT,a,0); c.restore()
    if t>=STAND:
        u=t-STAND; pop(c,'KNOWLEDGE 100%',540,230,112,u,MINT,20)
        if u>.9: pop(c,'HE KNEW THE RULE',540,370,74,u-.9,(1,1,1),16)
        if u>2.0: pop(c,'DID YOUR PICK MAKE IT?',540,1430,70,u-2.0,(1,1,1),14)
        if u>2.6: pop(c,'FOLLOW FOR ROUND 2',540,1520,62,u-2.6,(.75,.9,1),12)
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
