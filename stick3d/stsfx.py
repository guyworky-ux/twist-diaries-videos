# sound for esc06.py (Who Escapes The Frozen Lake?), 130 BPM grid, sfx only (his song "Murder In My Mind" goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
END=31.5/(60/130)
B=60/130; N=int(END*B*SR); o=np.zeros((2,N))
def put(x,b,g=1,p=0):
    i=int(b*B*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; o[0,i:i+len(x)]+=x*g*(1-max(p,0)*.6); o[1,i:i+len(x)]+=x*g*(1+min(p,0)*.6)
def icecrack(): t=T(.4); return np.tanh(F(nz(.4),[1500,9000],'band')*np.exp(-t*18)*3)*.8+np.sin(2*np.pi*np.cumsum(3000*np.exp(-t*9)+400)/SR)*np.exp(-t*12)*.3
def splashs(d=.8): t=T(d); return np.tanh((F(nz(d),[300,5000],'band')*np.exp(-t*6)+F(nz(d),[60,300],'band')*np.exp(-t*10)*1.5)*2)*.9
def step_s(): t=T(.16); return F(nz(.16),[400,4000],'band')*np.exp(-t*25)*1.1
def glub(): t=T(.5); return sum(np.sin(2*np.pi*np.cumsum(300+500*((t*6+k/3)%1))/SR)*(((t*6+k/3)%1)<.3) for k in range(3))*np.exp(-t*3)*.25
def wind_(d): t=T(d); return F(nz(d),[300,1500],'band')*(1+.5*np.sin(2*np.pi*.3*t))*.18
def beat_(): t=T(.35); return np.tanh(sw(t,70,40,20)*np.exp(-t*12)*2)


B=60/130; Q=lambda sec: sec/B
def munch(): t=T(.18); return F(nz(.18),[800,5000],'band')*(r.random(len(t))<.3)*np.exp(-t*14)*1.5
def laughs(d=.6,f=260):
    t=T(d); g=(np.sin(2*np.pi*6*t)>0)*1.0; return np.sin(2*np.pi*np.cumsum(f*(1+.15*np.sin(2*np.pi*3*t)))/SR)*g*np.exp(-t*1.5)*.35+F(nz(d),[600,3000],'band')*g*.15
def rainn(d): t=T(d); return F(nz(d),[1500,9000],'band')*.25
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def crowd(d): t=T(d); return F(nz(d),[300,2500],'band')*.45*np.minimum(1,t/.3)
put(beat_(),0,.6)
for k in np.arange(.1,3.6,.38): put(munch(),Q(k),.6)
for a,f in((4.0,260),(4.7,300),(5.5,230),(6.3,280),(6.9,250)): put(laughs(.8,f),Q(a),.7,.3)
for k in(8.2,8.9,9.6,10.3): put(heart(),Q(k),.8)
put(rainn(5.6),Q(10.8),1)
for a in(10.8,13.6,16.4,18.6,20.8): put(boom(.6),Q(a),.55); put(whoosh(.3,300,2600),Q(a)-.6,.4)
for k in np.arange(10.8,26.6,.36): put(step_s(),Q(k),.4,(-.3,.3)[int(k/.36)%2])
put(thud(),Q(14.9),.8)
put(crowd(10.7),Q(20.8),.9); put(snap_ if False else icecrack(),Q(26.65),.6); put(boom(1.0),Q(26.65),.9); put(bell(),Q(26.7),.6); put(bell(1500,.8),Q(27),.45)
put(bell(1300,1),Q(29.6),.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('stsfx.wav',SR,o.T.astype(np.float32))
