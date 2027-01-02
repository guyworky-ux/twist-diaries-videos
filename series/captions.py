import sys,json,subprocess,numpy as np,cairocffi as C
sys.path.insert(0,'/home/claude/w2'); import v; from v import txt,pop,rgb,INK
W,H,FPS=1080,1920,30; T=json.load(open('timeline.json')); TJ=json.load(open('t.json'))
HL={'zero.':(1,.25,.25),'Ninety':(1,.82,.2),'eight':(1,.82,.2),'percent.':(1,.82,.2),'seven?':(1,.55,.2),'wrong.':(1,.35,.35)}
groups=[]
for i,o in enumerate(TJ):
    st=T['shots'][i][0]; g=[]
    for a,b,w in o['words']:
        g.append((st+a,st+b,w))
        if len(g)==3 or w[-1] in '.?,!' or '...' in w: groups.append(g); g=[]
    if g: groups.append(g)
ENDS=[min(g[-1][1]+.12,groups[k+1][0][0]) if k+1<len(groups) else g[-1][1]+.3 for k,g in enumerate(groups)]
def frame(c,t):
    for g,en in zip(groups,ENDS):
        if g[0][0]<=t<en:
            c.select_font_face('Anton'); z=104; c.set_font_size(z); s=' '.join(w[2].upper() for w in g); wt=c.text_extents(s)[4]
            if wt>980: z*=980/wt; c.set_font_size(z); wt=980
            x=540-wt/2
            for a,b,w in g:
                on=t>=a; col=HL.get(w,(1,1,1)) if on else (1,1,1); c.set_font_size(z); adv=c.text_extents(w.upper()+' ')[4]
                k=1.08 if a<=t<a+.12 else 1.0
                c.save(); c.translate(x,1260); c.scale(k,k); txt(c,w.upper(),0,0,z,col,1 if on else .5,16,0); c.restore(); x+=adv
    if t<3.0: txt(c,'ZERO PERCENT  |  EP 1',540,150,52,(1,1,1),min(1,t*3),10)
    if t>=T['total']-1.9: pop(c,'FOLLOW FOR EP 2',540,1520,78,t-(T['total']-1.9),(1,1,1),14)
inp,out=sys.argv[1:3]
d=subprocess.Popen(f'ffmpeg -v error -i {inp} -f rawvideo -pix_fmt bgra -'.split(),stdout=subprocess.PIPE)
e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {out}'.split(),stdin=subprocess.PIPE)
i=0
while True:
    buf=d.stdout.read(W*H*4)
    if len(buf)<W*H*4: break
    a=np.frombuffer(buf,np.uint8).reshape(H,W,4).copy(); su=C.ImageSurface.create_for_data(memoryview(a.reshape(-1)),C.FORMAT_RGB24,W,H); c=C.Context(su); frame(c,i/FPS); su.flush()
    e.stdin.write(a.tobytes()); i+=1
e.stdin.close(); e.wait(); print('frames',i)
