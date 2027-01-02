import sys,json,subprocess,numpy as np,cairocffi as C,math
sys.path.insert(0,'/home/claude/w2'); import v; from v import txt,pop,rgb,rr,INK
W,H,FPS=1080,1920,30; T=json.load(open('timeline.json')); TJ=json.load(open('t.json'))
words=[]; lines=[]
for i,o in enumerate(TJ):
    st=T['shots'][i][0]; lines.append((st-.05,st+o['dur']+T['shots'][i][2]*.6,o['text']))
    for a,b,w in o['words']: words.append((st+a,st+b,w))
ends=[min(words[k+1][0],words[k][1]+.35) if k+1<len(words) else words[k][1]+.5 for k in range(len(words))]
def wrap(c,s,maxw,size):
    c.select_font_face('Arial'); c.set_font_size(size); out=[]; cur=''
    for w in s.split():
        t=(cur+' '+w).strip()
        if c.text_extents(t)[4]>maxw and cur: out.append(cur); cur=w
        else: cur=t
    out.append(cur); return out
def frame(c,t):
    for a,b,s in lines:
        if a<=t<b:
            z=46; ls=wrap(c,s,820,z); c.select_font_face('Arial',0,1); c.set_font_size(z)
            wmax=max(c.text_extents(l)[4] for l in ls); h=len(ls)*z*1.25+26
            rr(c,540-wmax/2-22,228,wmax+44,h,14); rgb(c,(0,0,0),.62); c.fill()
            for k,l in enumerate(ls): e=c.text_extents(l); c.move_to(540-e[4]/2,228+20+z*.95+k*z*1.25); rgb(c,(1,1,1)); c.show_text(l)
            break
    for (a,b,w),en in zip(words,ends):
        if a<=t<en:
            s=w.strip('.,?!').upper(); u=t-a; k=1.18-.18*min(1,u/.09)
            c.select_font_face('Anton'); z=128; c.set_font_size(z); wd=c.text_extents(s)[4]
            if wd>900: z*=900/wd
            c.save(); c.translate(540,1205); c.scale(k,k); txt(c,s,0,0,z,(1,1,1),1,26); c.restore(); break
    if t>=T['total']-2.6: pop(c,'FOLLOW FOR PART 2',540,1520,74,t-(T['total']-2.6),(1,.86,.2),14)
inp,out=sys.argv[1:3]
d=subprocess.Popen(f'ffmpeg -v error -i {inp} -f rawvideo -pix_fmt bgra -'.split(),stdout=subprocess.PIPE)
e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {out}'.split(),stdin=subprocess.PIPE)
i=0
while True:
    buf=d.stdout.read(W*H*4)
    if len(buf)<W*H*4: break
    a=np.frombuffer(buf,np.uint8).reshape(H,W,4).copy(); su=C.ImageSurface.create_for_data(memoryview(a.reshape(-1)),C.FORMAT_RGB24,W,H); cc=C.Context(su); frame(cc,i/FPS); su.flush()
    e.stdin.write(a.tobytes()); i+=1
e.stdin.close(); e.wait(); print('frames',i)
