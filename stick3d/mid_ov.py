# overlay for MIDNIGHT01 (mid.js): python3 mid_ov.py in.mp4 out.mp4
import sys, subprocess, numpy as np, cairocffi as C
sys.path.insert(0,'/home/claude/eng/battles')
import v
from v import txt, pop, rr, rgb, INK, cl, lp, back, out
from math import pi
W,H,FPS=1080,1920,30; B=60/128; MID=30.0
NAMES=[('MONEY',(.22,.88,.48)),('TALENT',(1,.8,.13)),('MADNESS',(1,.16,.23)),('CONSISTENCY',(.16,.88,1))]
WORDS=[(3.9,5.0,'ICICLES!',(.75,.9,1)),(7.55,8.9,'BOOM.',(1,.6,.2)),(12.2,13.5,'HE KICKED IT DOWN',(1,.3,.3)),(17.3,18.6,'WIND!',(.85,.92,1)),(28.6,29.8,'HE GRABBED THE BELL...',(1,.8,.2))]
def picks(c,t):
    if t>2.6: return
    a=1-cl((t-2.2)/.4)
    pop(c,'WHO DO YOU PICK?',540,470,96,t,(1,1,1),18)
    for i,(nm,col) in enumerate(NAMES):
        u=t-.3-i*B
        if u<0: continue
        x=290+500*(i%2); y=600+100*(i//2); s=lp(1.4,1,back(cl(u/.2)))
        c.save(); c.translate(x,y); c.scale(s,s); rr(c,-230,-40,460,80,40); rgb(c,INK,.85*a); c.fill_preserve(); rgb(c,col,a); c.set_line_width(6); c.stroke()
        c.arc(-190,0,30,0,2*pi); rgb(c,col,a); c.fill(); txt(c,str(i+1),-190,15,44,INK,a); txt(c,nm,25,17,46 if len(nm)<9 else 40,col,a); c.restore()
def clock(c,t):
    left=max(0.0,MID-t); s=int(np.ceil(left)) if left>0 else 0
    s_txt='23:59:%02d'%(60-s) if s>0 else '00:00:00'
    if s==60: s_txt='23:59:00'
    txt(c,'WHO REACHES MIDNIGHT?',540,190,62,(1,1,1),1,14)
    red=left<10 and left>0
    pulse=1+(.08*(1-((MID-t)%1)) if red else 0)
    c.save(); c.translate(540,305); c.scale(pulse,pulse)
    rr(c,-230,-62,460,124,22); rgb(c,INK,.8); c.fill()
    txt(c,s_txt,0,38,104,(1,.25,.25) if red else (1,1,1),1,0); c.restore()
def stamp(c,s,x,y,u,col):
    if u<0 or u>1.4: return
    k=lp(2.2,1,out(u/.18)); a=cl(u/.08)*(1-cl((u-1.1)/.3))
    c.save(); c.translate(x,y); c.rotate(-.15); c.scale(k,k); c.select_font_face('Anton'); c.set_font_size(110); e=c.text_extents(s)
    rr(c,-e[2]/2-26,-96,e[2]+52,124,12); rgb(c,col,a); c.set_line_width(12); c.stroke(); txt(c,s,0,0,110,col,a,14); c.restore()
def frame(c,t):
    if t<MID+.2: clock(c,t)
    picks(c,t)
    for a,b,s,col in WORDS:
        if a<=t<b: pop(c,s,540,800,120 if len(s)<10 else 86,t-a,col,20)
    stamp(c,'MONEY OUT',540,980,t-7.95,(1,.2,.2)); stamp(c,'TALENT OUT',540,980,t-17.75,(1,.2,.2)); stamp(c,'MADNESS OUT',540,980,t-30.5,(1,.2,.2))
    if t>=MID:
        u=t-MID; pop(c,'MIDNIGHT.',540,250,150,u,(1,1,1),22)
        if u>.9: pop(c,'CONSISTENCY 100%',540,420,96,u-.9,(.16,.88,1),18)
        if u>1.9: pop(c,'HAPPY 2027',540,560,110,u-1.9,(1,.85,.25),18)
        if u>2.6: pop(c,'DID YOUR PICK MAKE IT?',540,1460,70,u-2.6,(1,1,1),14)
        if u>3.0: pop(c,'FOLLOW FOR ROUND 2',540,1550,62,u-3.0,(1,.85,.25),12)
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
