# sound for esc06.py (Who Escapes The Frozen Lake?), 130 BPM grid, sfx only (his song "Murder In My Mind" goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
END=9/ (60/130)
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


B=60/130
def rumb(d): t=T(d); return F(nz(d),[30,180],'band')*2.2*(1+.3*np.sin(2*np.pi*1.2*t))
put(rumb(9),0,.9)
for k in np.arange(0,9/B,.45): put(step_s(),k,.5,(-.4,.4)[int(k/.45)%2])
put(thud(),6.2/B,.9); put(boom(.8),6.6/B,.8); put(cackle(),1.5/B,.5)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('tsfx.wav',SR,o.T.astype(np.float32))
