# overlay for ESCAPE06 (ice.js): python3 ice_ov.py in.mp4 out.mp4
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles')
from v import txt, pop, rr, rgb, INK, cl, lp, back, out
from math import pi
W,H,FPS=1080,1920,30; B=60/128
M_OUT,T_FREE,T_FLIP,T_OUT,D_FREE,D_OUT,H_SPLIT=11.12,14.0,15.6,16.6,20.6,21.85,28.6
NAMES=[('MONEY',(.22,.88,.48)),('TALENT',(1,.8,.13)),('MADNESS',(1,.16,.23)),('HARD WORK',(1,.48,.13))]
WORDS=[(2.7,4.2,'HE IS BURNING CASH',(.3,1,.55)),(8.6,10.2,'WATER IS SLIPPERY...',(.6,.85,1)),(T_FREE,T_FLIP,'TALENT IS FREE!',(1,.8,.13)),(T_FLIP,T_OUT,'BACKFLIP?',(1,1,1)),
       (D_FREE,D_OUT,'HE CAN\'T SEE',(1,.3,.3)),(24.5,27.8,'HE TAPPED THE SAME SPOT',(1,.6,.2)),(H_SPLIT,H_SPLIT+1.2,'CRACK.',(1,1,1))]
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
    txt(c,'WHO ESCAPES THE ICE?',540,190,70,(1,1,1),1,14)
    d=6.2-.2*min(t,28.8)
    red=d<2
    c.save(); c.translate(540,300); rr(c,-250,-50,500,100,20); rgb(c,INK,.78); c.fill()
    txt(c,'EDGE: %.1f m'%max(0,d),0,30,76,(1,.3,.3) if red else (.75,.9,1),1,0); c.restore()
    if 3<t<H_SPLIT+.3:
        k=int(t/B); c.save(); c.translate(540,1330); rr(c,-210,-38,420,76,20); rgb(c,INK,.7); c.fill(); txt(c,'HARD WORK TAPS: %d'%k,0,20,52,(1,.6,.2),1,0); c.restore()
def stamp(c,s,x,y,u,col):
    if u<0 or u>1.4: return
    k=lp(2.2,1,out(u/.18)); a=cl(u/.08)*(1-cl((u-1.1)/.3))
    c.save(); c.translate(x,y); c.rotate(-.15); c.scale(k,k); c.select_font_face('Anton'); c.set_font_size(110); e=c.text_extents(s)
    rr(c,-e[2]/2-26,-96,e[2]+52,124,12); rgb(c,col,a); c.set_line_width(12); c.stroke(); txt(c,s,0,0,110,col,a,14); c.restore()
def frame(c,t):
    if t<H_SPLIT+.8: head(c,t)
    picks(c,t)
    for a,b,s,col in WORDS:
        if a<=t<b: pop(c,s,540,800,120 if len(s)<10 else 84,t-a,col,20)
    stamp(c,'MONEY OUT',540,1000,t-M_OUT-.2,(1,.2,.2)); stamp(c,'TALENT OUT',540,1000,t-T_OUT-.1,(1,.2,.2)); stamp(c,'MADNESS OUT',540,1000,t-D_OUT-.2,(1,.2,.2))
    if t>=H_SPLIT+.8:
        u=t-H_SPLIT-.8; pop(c,'HARD WORK 100%',540,260,110,u,(1,.55,.15),20)
        if u>.8: pop(c,'%d TAPS. ONE SPOT.'%int(H_SPLIT/B),540,400,80,u-.8,(1,1,1),16)
        if u>1.8: pop(c,'DID YOUR PICK MAKE IT?',540,1430,70,u-1.8,(1,1,1),14)
        if u>2.4: pop(c,'FOLLOW FOR ROUND 2',540,1520,62,u-2.4,(.75,.9,1),12)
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
