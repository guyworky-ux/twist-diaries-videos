# sound for esc06.py (Who Escapes The Frozen Lake?), 130 BPM grid, sfx only (his song "Murder In My Mind" goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
END=60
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

def chime_(f): t=T(.5); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.5,6),(2,.25,9)))
put(wind_(END*B),0,1)
for k in np.arange(0,52,.5): put(step_s(),k,.45,(-.3,.3)[int(k*2)%2])
for k in np.arange(0,52,1): put(icecrack(),k+.25,.25,-.6)      # the breaking front behind them
for i in range(4): put(chime_(1200+200*i),.2+i*.4,.4)
put(icecrack(),8,.8); put(splashs(),9.6,1.0); put(glub(),10.2,.6); put(boom(.6),9.6,.5)
put(whoosh(.5,300,2500),6.5,.5); put(icecrack(),8.6,.8); put(splashs(),8.7,.9)
for k in(10,23.5): put(thud(),k+1.8,.6)
put(whoosh(.6,300,2500),19.5,.5); put(icecrack(),21.8,1.0); put(splashs(),22.2,1.0); put(glub(),22.8,.6)
put(rumble(1.5),28.5,.5); put(splashs(1.2),30,1.1); put(boom(.8),30,.7); put(cackle(),30.4,.7)
for k in np.arange(30.6,48,.3): put(splashs(.25),k,.25,.4)
put(punch(.8),46,.4)
put(bell(),48,.6); put(bell(1500,.8),48.3,.45); put(bell(1100,.8),52,.5)
put(bell(1500,.6),54,.35); put(bell(1800,.6),54.5,.35); put(bell(1300,1),56.5,.3)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.15*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('lsfx.wav',SR,o.T.astype(np.float32))
