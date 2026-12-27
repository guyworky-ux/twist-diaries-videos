# sound effects for esc03 (polar bear cave), 130 BPM grid, sfx only (his song goes on top in the app)
import numpy as np, scipy.signal as S, soundfile as sf
B=60/130; END=86
SR=48000; N=int(END*B*SR); o=np.zeros((2,N)); r=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
def F(x,fc,t): return S.sosfilt(S.butter(2,fc,t,fs=SR,output='sos'),x)
nz=lambda d:r.normal(size=int(d*SR))
def put(x,b,g=1,p=0):
    i=int(b*B*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
sw=lambda t,a,b,k:np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*k))/SR)
def punch(k=1): t=T(.28); return np.tanh((sw(t,240*k,60,30)*np.exp(-t*17)*1.5+F(nz(.28),[700,4500],'band')*np.exp(-t*55)*1.6)*1.6)
def boom(d=1.1): t=T(d); return np.tanh((sw(t,170,38,13)*np.exp(-t*4)*1.6+F(nz(d),[200,6000],'band')*np.exp(-t*8))*1.5)
def whoosh(d=.22,a=500,b=3500): t=T(d); n=nz(d); u=t/d; return (F(n,[a,a*3],'band')*(1-u)+F(n,[b,b*2.2],'band')*u)*np.sin(np.pi*u)**2*1.3
def fall(d=.6): t=T(d); return sw(t,1100,180,4)*np.sin(np.pi*t/d)*.35
def rise(d=.6): t=T(d); return sw(t,200,1200,-3)*np.sin(np.pi*t/d)*.3
def thud(): t=T(.3); return np.tanh((sw(t,130,45,20)*np.exp(-t*14)+F(nz(.3),[100,700],'band')*np.exp(-t*20))*2)
def snore(d=.9):   # low rumbly exhale
    t=T(d); f0=55+8*np.sin(2*np.pi*1.3*t); x=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))*.5+F(nz(d),[80,600],'band')*.8
    return np.tanh(F(x,[60,900],'band')*2)*np.sin(np.pi*t/d)**1.5*.7
def chomp(): t=T(.15); return np.tanh(F(nz(.15),[200,2500],'band')*np.exp(-t*35)*3)
def growl(d=1.0): t=T(d); f0=70+20*np.sin(2*np.pi*5*t); x=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))+F(nz(d),[100,1200],'band'); return np.tanh(F(x,[80,1500],'band')*2.5)*np.minimum(1,t/.1)*np.exp(-t*1.5)*.8
def boing(): t=T(.5); return sw(t,180,520,-6)*np.exp(-t*5)*(1+.5*np.sin(2*np.pi*14*t))*.5
def crack(): t=T(.35); return np.tanh(F(nz(.35),[1500,9000],'band')*np.exp(-t*12)*3)+.4*np.sin(2*np.pi*2600*t)*np.exp(-t*30)
def shatter(): return sum(np.pad(np.sin(2*np.pi*r.uniform(2500,6000)*T(.25))*np.exp(-T(.25)*25),(int(i*.03*SR),int(.7*SR)))[:int(.7*SR)] for i in range(10))*.3+np.pad(crack(),(0,int(.35*SR)))[:int(.7*SR)]
def coin(): t=T(.3); f=r.uniform(.93,1.07); return (np.sin(2*np.pi*3100*f*t)+.6*np.sin(2*np.pi*4700*f*t))*np.exp(-t*20)*.4
def dice_(): return sum(np.pad(F(nz(.04),[1500,5000],'band')*np.exp(-T(.04)*80),(int(i*.09*SR),int(.6*SR)))[:int(.6*SR)] for i in range(5))
def slide(d=1.0): t=T(d); return F(nz(d),[2000,7000],'band')*np.sin(np.pi*t/d)*.5
def drip(): t=T(.25); return sw(t,900,1800,-10)*np.exp(-t*25)*.6
def sniff(): return sum(np.pad(F(nz(.12),[800,4000],'band')*np.sin(np.pi*T(.12)/.12)*.8,(int(i*.22*SR),int(.9*SR)))[:int(.9*SR)] for i in range(3))
def inhale(d=.9): t=T(d); return F(nz(d),[400,3000],'band')*(t/d)**2*.9
def sneeze(): t=T(1.0); return np.tanh((F(nz(1.0),[300,8000],'band')*np.exp(-t*4)*2+sw(t,400,120,8)*np.exp(-t*6))*1.8)
def bell(f=1150,d=1.0): t=T(d); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,4),(2.01,.3,6),(2.76,.3,8)))
def heartbeat(): t=T(.5); return np.tanh(sw(t,90,40,20)*np.exp(-t*18)*2)*.8
def stamp_(): return boom(.6)*.6
def cheer(d=2.0):
    t=T(d); x=sum(F(nz(d),[c*.8,c*1.25],'band')*(1+.6*np.sin(2*np.pi*r.uniform(3,7)*t+r.uniform(0,6))) for c in(500,900,1500,2500)); return x*np.minimum(1,t/.15)*np.exp(-t*1.2)*.8
# snores on every exhale while the bear sleeps
for k in range(14):
    b=4*k+2
    if b<54 and not(4<=b<8): put(snore(),b,.5)
# Money: cash throws + chomps, eyes open, swat, wall splat
for k in range(3): put(whoosh(.2,800,4000),k-.2,.3); put(coin(),k,.3); put(chomp(),k+.9,.6)
put(growl(.8),4,.7); put(whoosh(.3,300,2000),4.5,.6); put(boom(.9),5,.9); put(thud(),5.6,.7); put(stamp_(),5.8,.6)
# Talent: run, flip, belly boing, ceiling crack
put(whoosh(.4,400,3000),10,.5); put(boing(),11,.9); put(rise(),11.1,.5); put(crack(),12.2,.8); put(shatter(),12.2,.5); put(stamp_(),12.6,.5)
# Luck: dice, sprint steps, slip, slide, hug
put(dice_(),16.2,.6); put(bell(1800,.4),18,.4)
for k in range(9): put(F(nz(.06),[150,900],'band')*np.exp(-T(.06)*50)*1.2,18+k*.33,.35)
put(whoosh(.3,600,3000),21,.6); put(slide(.9),21.2,.6); put(thud(),23,.6); put(stamp_(),24.4,.5)
# Hard Work: tiny step sounds on each move
for k in range(13):
    b=4*k+2
    for j in(0,1): put(F(nz(.05),[200,1200],'band')*np.exp(-T(.05)*60)*.8,b+.5+j,.3)
put(whoosh(.5,300,2500),36,.4); put(thud(),37.4,.3)
put(crack(),44,.8); put(shatter(),44,.6); put(heartbeat(),45,.6); put(heartbeat(),45.6,.6)
put(drip(),53.6,.8)
for k in range(4): put(heartbeat(),55.2+k*.9,.8)   # sound drop + heartbeat while the eye is open
put(sniff(),57,.7); put(inhale(.9),59,.6); put(inhale(.9),60,.8)
put(sneeze(),61,1.0); put(whoosh(.6,200,3000),61.1,.8); put(fall(.8),61.3,.5)
put(slide(1.4),63,.6); put(thud(),66,.5); put(cheer(),66,.6); put(bell(1320,1.2),66.2,.35)
put(growl(1.2),73.6,.8); put(boom(.8),73.6,.5)
put(whoosh(.3),78,.4)
mx=o.T; mx=mx/np.abs(mx).max()*.9; sf.write('esfx3.wav',mx.astype(np.float32),SR); print('ok',N/SR)
