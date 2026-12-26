# MADNESS vs EVERYONE  (stick-figure arena Short, 1080x1920, 128 BPM like Battle01 -> fits ELECTROSOULS)
# Madness wipes out Money (blood), Luck (dodges twice, then out), Talent (fights back, dies). Hard Work is knocked down 3 times,
# drops to 3%, gets up, ONE MORE x3, final punch: Madness flies out. Hard Work 100%. Last beat: Madness's spiral eyes open again.
import v; from v import *
v.WHO=WHO=['money','luck','madness','talent','work']; v.B=B=60/128; END=78
SC=dict(scl={n:.82 for n in WHO}); v.arena.__defaults__=(None,WHO)
def hits(b0,b1,pairs,a,bb,kinds='ppkpup'):
    n=len(pairs); ev=[]
    for i,(x,y) in enumerate(pairs):
        u=(i+1)/n; q=[lp(p,q_,1-(1-u)**1.6) for p,q_ in zip(a,bb)]; ev.append((lp(b0,b1,i/max(1,n-1)),x,y,kinds[i%len(kinds)],tuple(q),.7+.5*(i==n-1)))
    return ev
P0=(20,20,20,20,20)
R1=(4,22,30,22,22); R1b=(0,24,32,22,22)
E1=hits(0,6,[('madness','money'),('money','madness'),('madness','money'),('madness','luck'),('madness','money'),('madness','money')],P0,R1,'ppkpuk')
KO1=(8,'madness','money','u',R1b,1.9)
R2=(0,4,52,22,22); R2b=(0,0,56,22,22)
E2=[(13,'madness','luck','b',R1b),(14.5,'madness','luck','b',R1b)]+hits(16,19,[('madness','luck'),('madness','luck'),('madness','luck')],R1b,R2,'pkp')
KO2=(20.5,'madness','luck','k',R2b,1.9)
R3a=(0,0,44,34,22); R3=(0,0,68,3,29); R3b=(0,0,70,0,30)
E3=hits(24,26,[('talent','madness'),('talent','madness'),('talent','madness')],R2b,R3a,'pkp')+hits(27,30,[('madness','talent'),('madness','talent'),('madness','talent')],R3a,R3,'kpu')
KO3=(31.5,'madness','talent','u',R3b,1.9)
KD=[36,41,46]   # Hard Work knocked down
E4=[]; p=R3b
for k,q in zip(KD,[(0,0,82,0,18),(0,0,91,0,9),(0,0,97,0,3)]):
    E4+=hits(k-2,k,[('madness','work'),('madness','work'),('madness','work')],p,q,'pku'); p=q
E5=[(52,'work','madness','p',(0,0,90,0,10),.9),(53,'work','madness','p',(0,0,75,0,25),1.0),(54,'work','madness','k',(0,0,55,0,45),1.1)]
KO5=(56,'work','madness','u',(0,0,0,0,100),2.4)
EV=E1+[KO1]+E2+[KO2]+E3+[KO3]+E4+E5+[KO5]
GONE={'money':KO1[0],'luck':KO2[0],'talent':KO3[0],'madness':KO5[0]}
DOWN=lambda b:any(k<=b<k+2.6 for k in KD)
def pool(c,x,b,b0,s=1.4,seed=0): splat(c,x,FL+8,(b-b0)*B,s,seed)
XK={}   # x of each victim at its KO (filled on first frame)
def xat(n,b0):
    if n not in XK:
        su=C.ImageSurface(C.FORMAT_RGB24,10,10); cc=C.Context(su); X,_=fight(cc,EV,b0*B-.01,P0,**SC); XK[n]=X[n]
    return XK[n]
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su); b=t/B
    if b<58:
        bg(c,t,(.16,.05,.08) if b<33 else (.09,.06,.14)); c.save()
        shake(c,t,[(e[0]*B,(30 if len(e)>5 and e[5]>1.15 else 8)) for e in EV]+[(k*B,26) for k in KD])
        skip=[]
        if 31.5<=b: skip.append('talent')
        if DOWN(b) or 48<b<51.6: skip.append('work')
        X,pc=fight(c,EV,t,P0,skip=tuple(skip),gone=GONE,exo={'madness':'happy'} if (b%2)<.6 else {},**SC)
        for n,b0 in(('money',KO1[0]),('luck',KO2[0])):
            if b>b0: pool(c,xat(n,b0),b,b0,1.3,len(n)); flyout(c,n,t-b0*B,xat(n,b0),-1 if n=='money' else -1,s=S0*.82)
        if b>=KO3[0]:   # Talent collapses: X eyes, blood, soul
            x=xat('talent',KO3[0]); pool(c,x,b,KO3[0],1.6,3)
            fig(c,'talent',x,FL,keys([(0,REC),(.3,SLEEP)],(b-KO3[0])*B),1,S0*.82,'dead'); ghost(c,x,FL-250,(b-KO3[0]-1)*B,1.1)
        if b>=KO5[0]: x=xat('madness',KO5[0]); pool(c,x,b,KO5[0],1.8,5); flyout(c,'madness',t-KO5[0]*B,x,-1,s=S0*.82)
        if DOWN(b) or 48<b<51.6:   # Hard Work on the floor, then up
            k=max([k for k in KD if k<=b] or [KD[-1]]); u=(b-k)
            xw=min(X.get('work',780),760)
            if 48<b<51.6: p=SLEEP if b<50 else keys([(0,SLEEP),(.8,CROUCH),(1.4,G)],(b-50)*B*1.3); ex='sleep' if b<50 else 'angry'
            else: p=keys([(0,REC),(.25,SLEEP),(1.4,SLEEP),(2.1,CROUCH),(2.6,G)],u*B); ex='hurt' if u<1.6 else 'angry'
            fig(c,'work',xw,FL,p,-1,S0*.82,ex,thick=1+.12*KD.index(k) if k in KD else 1.3)
            if u<.6: pool(c,xw,b,k,.7,int(k))
        c.restore()
        if b<KO1[0]:
            txt(c,'WHO GETS',540,200,110,ol=18); k=1+.06*math.exp(-((b)%1)*5); c.save(); c.translate(540,390); c.scale(k,k); txt(c,'100%?',0,0,200,COL['madness'],1,24); c.restore()
        elif b<12.5: lab(c,'MONEY: OUT',(b-KO1[0])*B,330,170,COL['money'])
        elif b<20.5: lab(c,'LUCKY DODGE!' if b<16 else 'LUCK RAN OUT...',(b-(12.8 if b<16 else 16))*B,330,140,COL['luck'])
        elif b<23.5: lab(c,'LUCK: OUT',(b-KO2[0])*B,330,170,COL['luck'])
        elif b<27: lab(c,'TALENT FIGHTS BACK!',(b-23.7)*B,330,120,COL['talent'])
        elif b<31.5: lab(c,'MADNESS: 68%',(b-27)*B,330,140,COL['madness'])
        elif b<34: lab(c,'TALENT: DEAD',(b-KO3[0])*B,330,160,COL['talent'])
        elif b<48:
            n=sum(1 for k in KD if b>=k+.3); lab(c,['ONLY HARD WORK LEFT','DOWN: 1','DOWN: 2','DOWN: 3'][n],(b-(34 if n==0 else KD[n-1]+.3))*B,330,130 if n==0 else 170,COL['work'] if n==0 else (1,1,1))
        elif b<50: lab(c,'3%.',(b-48)*B,330,240,(1,.3,.3))
        elif b<52: lab(c,'GET UP.',(b-50)*B,330,200,COL['work'])
        elif b<56: pop(c,['ONE MORE','ONE MORE','ONE MORE!','!!!'][min(3,int(b-52))],540,330,180,((b-52)%1)*B,COL['work'])
        else: lab(c,'MADNESS: OUT',(b-56)*B,330,170,COL['madness'])
        if 49<b<50: rgb(c,INK,.35); c.paint()
        if 56<=b<56.2: rgb(c,(1,1,1),.7*(1-(b-56)/.2)); c.paint()
    else:   # victory + cliffhanger
        bg(c,t,(.08,.16,.3)); v.arena(c,(0,0,0,0,100),t)
        fig(c,'work',540,FL,bob(UP,t,12),1,S0*1.1,'happy',thick=1.3,cr=b>58.6)
        if b<58.6: u=(b-58)/.6; c.save(); c.translate(545,lp(300,FL-420,u*u)); crown(c); c.restore()
        r=np.random.default_rng(2)
        for i in range(60):
            w=(b-58)*B; c.save(); c.translate(r.uniform(0,W),-100+r.uniform(-700,0)+w*r.uniform(500,1000)); c.rotate(w*7+i); rgb(c,[(1,.85,.1),(1,.4,.14),(1,1,1)][i%3]); c.rectangle(-12,-7,24,14); c.fill(); c.restore()
        if b<63: lab(c,'HARD WORK',(b-58)*B,210,120); pop(c,'100%',540,400,230,(b-58.5)*B,(1,.85,.1))
        elif b<68: pop(c,'MADNESS HITS HARD.',540,220,110,(b-63)*B,COL['madness']); pop(c,'HARD WORK GETS UP.',540,370,110,(b-64)*B,COL['work'])
        else:
            # cliffhanger: Madness's eyes open in the dark corner
            a=sm((b-68)/1.5); rgb(c,INK,.75*a); c.paint()
            c.save(); c.translate(250,760); c.scale(2.6,2.6); u=(b-70)
            if u>0:
                for e in(-1,1):
                    x=e*26; c.arc(x,0,20*min(1,u*3),0,2*pi); rgb(c,(1,1,.85)); c.fill(); rgb(c,INK); c.set_line_width(4)
                    for k in range(18): an=k*.7*e+t*6*e; rr_=1+k*.9*min(1,u*3); c.line_to(x+rr_*cos(an),rr_*sin(an))
                    c.stroke()
            c.restore()
            if b>=70.5: pop(c,"HE'S NOT DONE.",540,300,150,(b-70.5)*B,COL['madness'])
            if b>=74: pop(c,'FOLLOW FOR ROUND 2',540,1440,72,(b-74)*B,(1,1,1),14)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3].copy()
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),8); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(W,H)),alpha=.4))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ims=[cv2.resize(draw(float(x)*B),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=6
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
