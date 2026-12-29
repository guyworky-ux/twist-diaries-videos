import numpy as np, scipy.signal as S, scipy.io.wavfile as W
SR=48000; BPM=128; B=60/BPM; ST=B/4; BARS=18
N=int((BARS*4*B+1.6)*SR); r=np.random.default_rng(77)
f=lambda m:440*2**((m-69)/12)
def flt(x,fc,t,o=2): return S.sosfilt(S.butter(o,fc,t,fs=SR,output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def new(): return np.zeros((2,N))
def put(b,x,t,g=1,p=0):
    i=int(round(t*SR)); x=x[...,:max(0,N-i)]
    if x.shape[-1]==0: return
    if x.ndim==1: x=np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)])*1.2
    b[:,i:i+x.shape[1]]+=g*x
def edge(x,a=.002,z=.006):
    n=int(a*SR);m=int(z*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def kick():
    t=T(.36); fr=47+230*np.exp(-t*42)+900*np.exp(-t*260)
    x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*7.5)
    x=np.tanh(x*5)*.75+.25*np.tanh(flt(x,180,'high')*14)*np.exp(-t*14)
    x[:200]+=r.normal(size=200)*np.linspace(.5,0,200)
    return edge(x,.0005,.04)
def saw(fr,t,ph=0):
    p=(fr*t+ph)%1; d=float(np.mean(fr))/SR; y=2*p-1
    a=p<d; y[a]-= (2*p[a]/d-(p[a]/d)**2-1); c=p>1-d; q=(p[c]-1)/d; y[c]-=(q*q+2*q+1); return y
def sq(fr,t): return saw(fr,t)-saw(fr,t,.5)
def bass(m,d):
    t=T(d); x=saw(f(m),t)+saw(f(m)*1.006,t,.3)+.8*np.sin(2*np.pi*f(m)*t)
    lo=flt(x,320,'low'); hi=flt(x,2200,'low'); e=np.exp(-t*16)
    return edge(np.tanh((lo+hi*e)*2.4)*np.exp(-t*2.5),.003,.02)
def bell(m,d=.42):
    t=T(d); a=f(m); x=.6*sq(a,t)+.45*sq(a*1.4983,t)+.3*np.sin(2*np.pi*a*2.76*t)*np.exp(-t*30)
    x=flt(x,[380,6500],'band'); e=.7*np.exp(-t*22)+.45*np.exp(-t*6.5)
    return edge(np.tanh(x*e*3)*.7,.001,.03)
def stab(ms,d):
    t=T(d); o=np.zeros((2,len(t)))
    for m in ms:
        for k in range(7):
            dt=1+(k-3)*.0042; y=saw(f(m)*dt,t,r.random()); p=(k-3)/3
            o+=np.stack([y*(1-p)/2,y*(1+p)/2])
    o=flt(o,[180,7500],'band'); return np.tanh(o*.5)*np.exp(-t*3.2)*np.minimum(1,(len(t)-np.arange(len(t)))/900)
def hat(d,k): t=T(d); return flt(r.normal(size=len(t)),7500,'high')*np.exp(-t*k)
def clap():
    t=T(.26); e=np.exp(-t*17)
    for o in(.0,.011,.022): e=e+(t>=o)*np.exp(-np.maximum(t-o,0)*190)*.8
    return np.tanh(flt(r.normal(size=len(t)),[850,6800],'band')*e*1.6)
def vox(m,d=.2,v=((730,1),(1090,.7),(2500,.35))):
    t=T(d); s=saw(f(m)*(1+.05*np.exp(-t*40)),t); y=sum(g*flt(s,[c*.86,c*1.14],'band') for c,g in v)
    return edge(np.tanh(y*4)*np.exp(-t*7),.004,.03)

def fold(x,g): return np.sin(np.clip(x*g,-6,6))
def kick2():
    t=T(.40); fr=50+260*np.exp(-t*38)+1500*np.exp(-t*300)
    x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*5.5)
    d=np.tanh(x*9); g=np.tanh(flt(d,[250,3800],'band')*5)*np.exp(-t*11)
    x=d*.7+g*.55; x[:260]+=r.normal(size=260)*np.linspace(.9,0,260); return edge(x,.0004,.05)
def rage(m,d,sl=0):     # low, detuned, torn-up bell
    t=T(d); a=f(m)*2**((sl*(t/d)**2)/12); ph=np.cumsum(a)/SR
    q=lambda k:np.sign(np.sin(2*np.pi*ph*k))
    x=.6*q(1)+.5*q(1.4983)+.45*q(.5)+.25*q(2.03)
    x=flt(x,[220,5200],'band')*(.75*np.exp(-t*14)+.5*np.exp(-t*4))
    y=np.tanh(fold(x,2.3)*2.6); y=flt(y,[260,7000],'band')
    return edge(y*np.exp(-t*3.5),.0008,.02)
def reese(m,d):
    t=T(d); x=sum(saw(f(m)*k,t,r.random()) for k in(1,1.011,.989,2.004))
    w=.5+.5*np.sin(2*np.pi*(4/B)*t-1.5)
    lo=np.tanh(flt(x,170,'low')*2); g=np.tanh(flt(np.tanh(x*3),[260,2600],'band')*3)*(.45+.55*w)
    return edge(lo*.7+g*.6,.002,.015)
def screech(m,d):
    t=T(d); a=f(m)*(1+.5*np.exp(-t*30))*2**(.35*np.sin(2*np.pi*13*t)/12); ph=np.cumsum(a)/SR
    x=np.sin(2*np.pi*ph+5*np.exp(-t*5)*np.sin(2*np.pi*ph*1.5)); return edge(np.tanh(flt(x,[500,6500],'band')*5)*np.exp(-t*3),.002,.02)
def shout(m,d=.2):      # wordless "HEY" from noise + formants
    t=T(d); s=sum(saw(f(m)*k*(1+.12*np.exp(-t*25)),t,r.random()) for k in(1,1.02,.975))+r.normal(size=len(t))*1.1
    y=sum(g*flt(s,[c*.85,c*1.15],'band') for c,g in((620,1),(1750,.9),(2600,.5)))
    return edge(np.tanh(y*3)*np.exp(-t*9),.003,.03)
def crash(d=1.1): t=T(d); return np.tanh(flt(r.normal(size=(2,len(t))),2800,'high')*1.5)*np.exp(-t*4)
K,CL=kick2(),clap(); dr,bs,ld,fx=new(),new(),new(),new(); kt=[]
# Discipline01 riff (new, key down 2, hammered fifths + minor-6 fall, original): new notes; two-bar riff: hammered root, flat-2 and tritone (original)
A=[(0,51,0),(1,51,0),(3,58,0),(6,51,0),(8,57,0),(9,56,0),(11,51,0),(12,54,-2),(16,51,0),(17,51,0),(19,58,0),(21,59,0),(22,58,0),(24,56,0),(27,54,-3),(30,51,-7)]
A0=[(0,55,0),(1,55,0),(3,58,0),(5,55,0),(6,56,0),(8,55,0),(11,61,-3),(12,58,0),(14,56,0),(16,55,0),(17,55,0),(19,58,0),(21,60,0),(22,61,0),(24,58,0),(27,56,-2),(30,55,-7)]
C=[(0,63,0),(2,58,0),(3,63,0),(6,66,0),(8,63,0),(10,70,-3),(12,66,0),(14,63,0),(16,63,0),(18,58,0),(19,63,0),(22,68,0),(24,70,0),(26,66,-2),(28,63,0),(30,58,-7)]
C_OLD=[(0, 67, 0), (1, 55, 0), (3, 67, 0), (4, 56, 0), (6, 69, 0), (7, 55, 0), (9, 55, 0), (10, 73, -3), (12, 67, 0), (14, 69, 0), (15, 56, 0), (16, 67, 0), (17, 55, 0), (19, 67, 0), (20, 56, 0), (22, 70, 0), (24, 73, 0), (25, 61, 0), (27, 72, 0), (28, 68, -2), (30, 67, -7)]
ro=[27,27,23,25]
for b in range(BARS):
    t0=b*4*B; half=b in(10,11); hot=b>=12
    if half:
        ks=[0,3,6,10] if b<10 else [0,2,4,6,8,10,12,13,14,15]
    else: ks=[0,4,8,12]+([14] if b%2 else [])+([10] if hot and b%4==3 else [])
    for k in ks: put(dr,K,t0+k*ST,1.0 if k%4==0 else .8); kt.append(t0+k*ST)
    for k in ([8] if b==9 else [4,12]): put(dr,CL,t0+k*ST,.6 if half else .5); put(dr,np.tanh(flt(CL,1500,'high')*4),t0+k*ST,.18)
    for k in range(16): put(dr,hat(.045,80),t0+k*ST,.13+.08*(k%4==2),.4*(-1)**k)
    for q in range(4): put(dr,hat(.2,13),t0+(q+.5)*B,.27)
    for k in range(16):
        if k in ks: continue
        put(bs,reese(ro[b%4]+(12 if k%4!=3 else 24),ST*.97),t0+k*ST,.6)
    if b%2: put(fx,shout(53),t0+14*ST,.55)
    if hot or b in(4,6,8,10): put(fx,shout(56),t0+6*ST,.4,.4)
    if b in(5,9,13,15,17,19): put(fx,screech(83,.34),t0+12*ST,.34,-.3)
    if hot: put(fx,screech(77,.2),t0+7*ST,.24,.4)
    if b in(0,5,9,11,14,15,19,21): put(fx,crash(),t0,.38)
for b in range(0,BARS,2):
    for st,m,sl in (C if hot else A):
        bb=b+st//16; g=.62 if bb<4 else .7
        put(ld,rage(m,ST*(2.6 if st in(10,28,30) else 1.7),sl),(b*16+st)*ST,g,.1*(-1)**st)
end=BARS*4*B; put(dr,K,end,1); put(fx,crash(1.5),end,.6); put(ld,rage(51,.9,-12),end,.9); put(fx,shout(53,.3),end,.6)
sc=np.ones(N); L=int(.2*SR); c=.1+.9*(np.arange(L)/L)**.8
for t in kt:
    i=int(round(t*SR)); m=min(L,N-i); sc[i:i+m]=np.minimum(sc[i:i+m],c[:m])
t=T(.35); ir=flt(r.normal(size=(2,len(t))),[500,6000],'band')*np.exp(-t*16); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
wet=S.fftconvolve(ld*.4+fx*.4,ir,axes=1)[:,:N]*.35
mx=.66*flt(dr,150,'low')+.95*flt(dr,150,'high')+.75*bs*sc+1.15*ld*(.5+.5*sc)+.95*fx+wet*sc
mx=flt(mx,32,'high'); mx+=.55*flt(mx,3500,'high'); mx=np.tanh(mx*1.15)
mx[:,-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
W.write('draw.wav',SR,(mx/np.abs(mx).max()*.95).T.astype(np.float32))
for n,x in dict(drums=dr,bass=bs*sc,lead=ld,fx=fx).items(): print(n,round(20*np.log10(np.sqrt((x**2).mean())),1))
