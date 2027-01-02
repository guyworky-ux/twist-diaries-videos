# original score + synced sfx + narration mix for the town story
import json,numpy as np,soundfile as sf,scipy.signal as sg
SR=24000; T=json.load(open('timeline.json')); SH=T['shots']; TOT=T['total']; N=int(TOT*SR)+SR
cuts=json.load(open('cuts.json')); rng=np.random.default_rng(3)
def z(): return np.zeros(N)
voice=z()
for i,(st,d,g) in enumerate(SH):
    x,sr=sf.read(f'l{i:02d}.wav'); a=int(st*SR); voice[a:a+len(x)]+=x
def put(buf,y,at,g=1.):
    a=int(at*SR); e=min(N,a+len(y))
    if e>a>=0: buf[a:e]+=y[:e-a]*g
tt=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi): return sg.sosfilt(sg.butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sg.sosfilt(sg.butter(2,f,'low',fs=SR,output='sos'),x)
nz=lambda d:rng.normal(size=int(d*SR))
hz=lambda m:440*2**((m-69)/12)
S=lambda i:SH[i][0]
# ---------- music ----------
mus=z()
def pluck(f,d=.5,a=.2): t=tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t))*np.exp(-t*7)*a
def mar(f,d=.6,a=.2): t=tt(d); return (np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*4*f*t)*np.exp(-t*30))*np.exp(-t*5)*a
def pad(f,d,a=.05): t=tt(d); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.004*t)+.3*np.sin(2*np.pi*f*.5*t))*np.minimum(1,t/.8)*np.minimum(1,(d-t)/.8)*a
# act 1 (0 .. Tuesday): playful marimba + pizzicato, C major, 112 BPM
B1=60/112; end1=S(6)-.2; mel=[72,76,79,76,74,77,81,77,72,76,79,84,83,79,74,71]; bass=[48,53,55,48]
b=0
while b*B1<end1:
    bar=int(b//4)
    for j in range(4):
        m=mel[(int(b)+j)%16]; put(mus,mar(hz(m)),(b+j)*B1,.9 if j%2==0 else .6)
        if j%2==1: put(mus,mar(hz(m+7),.3,.1),(b+j+.5)*B1)
    put(mus,pluck(hz(bass[bar%4]),.9,.35),b*B1); put(mus,pluck(hz(bass[bar%4]+7),.6,.2),(b+2)*B1)
    b+=4
# act 2 (Tuesday .. hill): tension: low drone + ticking + minor pulses, A minor
s2,e2=S(6),S(12)-.2
put(mus,pad(hz(45),e2-s2,.08),s2); put(mus,pad(hz(52),e2-s2,.04),s2)
k=s2
while k<e2:
    t=tt(.05); put(mus,bp(nz(.05),2000,6000)*np.exp(-t*80)*.25,k); k+=.5
B2=60/92; k=S(8)
while k<e2:
    put(mus,pluck(hz(57),.8,.22),k); put(mus,pluck(hz(60),.6,.12),k+B2*2); k+=B2*4
# act 3 (hill .. end): eerie build, choir-like pads rising, then silence at the twist
s3=S(12)-.2; twist=S(20); 
for m,a in ((45,.08),(52,.05),(57,.04),(60,.03)): put(mus,pad(hz(m),twist-s3,a),s3)
t=tt(twist-s3); riser=bp(nz(twist-s3),300,3000)*(t/t[-1])**2*.18; put(mus,riser,s3)
for m in (64,67,71): put(mus,pad(hz(m),S(19)-S(15),.025),S(15))
# ---------- sfx ----------
sfx=z()
whoosh=lambda d=.28:bp(nz(d),400,4000)*np.sin(np.pi*tt(d)/d)**2*.35
for c in cuts[1:]: put(sfx,whoosh(),c-.14,.5)
def boom(d=1.4,f0=110): t=tt(d); return np.sin(2*np.pi*np.cumsum(f0*np.exp(-t*5)+34)/SR)*np.exp(-t*2.5)
def clink(): t=tt(.4); f=rng.uniform(2800,3600); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*1.5*f*t))*np.exp(-t*14)*.25
def swish(): t=tt(.35); return bp(nz(.35),1500,6000)*np.sin(np.pi*t/.35)*.25
def step(): t=tt(.09); return bp(nz(.09),150,1200)*np.exp(-t*50)*.5
def snore(d=1.6): t=tt(d); return bp(nz(d),80,500)*(np.sin(np.pi*t/d)**2)*(1+np.sin(2*np.pi*30*t))*.25
def murmur(d): t=tt(d); return bp(nz(d),250,1400)*(1+.5*np.sin(2*np.pi*1.3*t))*.12*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def crick(d): t=tt(d); return np.sin(2*np.pi*4200*t)*(np.sin(2*np.pi*16*t)>.6)*(np.sin(2*np.pi*.7*t)>0)*.04
def tick(): t=tt(.04); return bp(nz(.04),3000,8000)*np.exp(-t*100)*.5
def bell(f=660,d=2.5): t=tt(d); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,1.5),(2.01,.3,2.5),(2.76,.25,3.5),(5.4,.12,6)))*.35
def gasp(): t=tt(.5); return bp(nz(.5),600,3500)*np.exp(-((t-.15)/.12)**2)*.6
def thud(): t=tt(.3); return lp(nz(.3),300)*np.exp(-t*18)*1.2
def shimmer(d): t=tt(d); return sum(np.sin(2*np.pi*f*t+np.sin(t*3)) for f in (1760,2217,2637,3520))*(t/d)*.03
for k in range(6): put(sfx,swish(),.4+k*.55)
for k in range(5): put(sfx,clink(),S(1)+.2+k*.33)
put(sfx,snore(2.0),S(2)+.1); put(sfx,snore(1.6),S(2)+2.3)
for k in np.arange(S(3),S(4),.16): put(sfx,step(),k,.5)
put(sfx,murmur(S(5)-S(4)),S(4)); put(sfx,crick(S(6)-S(5)),S(5))
put(sfx,boom(1.6,90),S(6)+.1,.8)
for k in np.arange(S(6),S(7)+1.5,.5): put(sfx,tick(),k)
for k in range(4): put(sfx,clink(),S(7)+.6+k*.7,.6)
put(sfx,boom(1.2,140),S(8)+.2,.4)
for k in np.arange(S(9)+.5,S(10),.42): put(sfx,step(),k,.35)
put(sfx,gasp(),S(10)+.3); put(sfx,gasp(),S(11)+.8); put(sfx,murmur(S(12)-S(11)),S(11),.8)
for k in np.arange(S(12),S(13),.55): put(sfx,step(),k,.4)
put(sfx,bell(523,3),S(12)+1.5,.6)
for k in np.arange(S(13)+.3,S(14),.6): put(sfx,thud(),k,.35)
put(sfx,boom(1.0,70),S(14)+1.2,.5); put(sfx,shimmer(S(16)-S(15)+2),S(15))
put(sfx,boom(2.0,60),S(17)+.2,.6)
put(sfx,boom(2.2,50),S(20)+SH[20][1]*.78,1.0)
# ---------- mix ----------
env=np.convolve(np.abs(voice),np.ones(2400)/2400,'same'); duck=1-.55*np.clip(env/(env.max()*.25),0,1)
vp=np.abs(voice).max()
m=mus/np.abs(mus).max()*vp*10**(-13/20)*duck
f=sfx/np.abs(sfx).max()*vp*10**(-9/20)*(1-.35*np.clip(env/(env.max()*.25),0,1))
i0=int((S(20)+SH[20][1]*.74)*SR); m[i0:]*=np.linspace(1,0,min(len(m)-i0,int(.3*SR))).tolist()+[0]*(len(m)-i0-min(len(m)-i0,int(.3*SR)))
out=voice+m+f; sf.write('mix_raw.wav',np.stack([out,out],1),SR); print('mix',len(out)/SR)
