# sound effects for STONES01 (stick3d/stones.js), sfx only (Saturday: the user adds X-COOL! Ultra Slowed in the app). Real time; freeze 19.55-19.90 = silence.
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
DUR=32.0; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0): put(x,sec/B,g,p)
def laughs(d=.7,f=260):
    t=T(d); g=(np.sin(2*np.pi*6*t)>0)*1.0; return np.sin(2*np.pi*np.cumsum(f*(1+.15*np.sin(2*np.pi*3*t)))/SR)*g*np.exp(-t*1.5)*.35+F(nz(d),[600,3000],'band')*g*.15
def rainb(d,g=1): return (F(nz(d),[1500,9000],'band')*.13+F(nz(d),[200,900],'band')*.08)*g
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def thunder(d=2.8): t=T(d); return np.tanh((F(nz(d),[30,400],'band')*np.exp(-t*1.5)*(1+2*np.exp(-t*12))+F(nz(d),[800,5000],'band')*np.exp(-t*9)*.6)*2.2)*.9
def splash(d=1.0): t=T(d); return np.tanh((F(nz(d),[300,5000],'band')*np.exp(-t*5)+F(nz(d),[60,300],'band')*np.exp(-t*8)*1.5)*2)*.9
def heavy(): t=T(.3); return np.tanh((sw(t,90,40,22)*np.exp(-t*16)*1.4+F(nz(.3),[150,1200],'band')*np.exp(-t*30))*1.8)*.8
def stoneset(): t=T(.5); return np.tanh((sw(t,120,45,14)*np.exp(-t*10)*1.6+F(nz(.5),[300,3000],'band')*np.exp(-t*25)*.8)*2)
def wood(): t=T(.5); return np.tanh(F(nz(.5),[400,4000],'band')*np.exp(-t*12)*3)*.7+np.sin(2*np.pi*np.cumsum(700*np.exp(-t*8)+120)/SR)*np.exp(-t*10)*.4
def roar(d): t=T(d); return F(nz(d),[60,1200],'band')*np.minimum(1,t/1.2)*.55
def crowd(d): t=T(d); return F(nz(d),[300,2500],'band')*.35*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.4)
def stonestep(): t=T(.15); return F(nz(.15),[250,2500],'band')*np.exp(-t*30)*1.0
at(rainb(5.6,.55),0); at(rainb(7.0,1),5.6); at(rainb(DUR-12.6,1.5),12.6)
at(wind(DUR),0,.35)
at(boom(1.3),0,.5); at(thunder(),0.05,.35)
for s in np.arange(.15,4.5,.6): at(heavy(),s,.8,-.2)
for a,f in((3.25,260),(3.7,310),(4.2,230),(4.7,290),(5.2,250)): at(laughs(.8,f),a,.6,.4)
at(whoosh(.35,400,2500),4.75,.6); at(splash(1.2),5.1,.9); at(stoneset(),5.12,.5)
for s in np.arange(5.6,6.2,.75): at(heavy(),s,.7)
at(stoneset(),6.22,.9); at(thud(),6.3,.8)
for s in(6.55,7.15): at(heart(),s,.8)
at(whoosh(.5,300,1200),7.2,.35)
at(laughs(.9,280),8.7,.45,.6); at(stoneset(),9.0,1.0); at(splash(.6),9.0,.45)
at(laughs(.9,240),10.6,.3,.7); at(stoneset(),11.2,1.0); at(splash(.6),11.2,.45)
at(thunder(3.2),12.7,1.2); at(roar(DUR-13),13.0,.9)
for i in range(5): at(wood(),14.0+i*.09,.8,(-1)**i*.5)
at(splash(1.5),14.5,.8,.5); at(crowd(2.9),14.1,1.0,.3)
for s in np.arange(17.0,19.0,.45): at(stonestep(),s,.9)
for s in(18.5,19.05): at(heart(),s,1.0)
at(thunder(2.6),19.92,1.0); at(boom(1.4),20.05,1.1); at(stoneset(),20.05,1.0); at(splash(1.1),20.06,.9)
for s in np.arange(20.55,21.5,.45): at(stonestep(),s,.8)
at(bell(880,2.2),22.3,.25)
for k in range(7):
    t0=23.6+k*.75
    for s in np.arange(t0+.3,t0+3.6,.5): at(stonestep(),s,.35,.3*((k%3)-1))
for s in(27.0,27.55): at(heart(),s,.7)
at(grip(),27.95,.9); at(whoosh(.4,300,1500),28.0,.5); at(thud(),28.6,.6)
at(bell(1150,2.5),28.9,.35); at(sparkle(),28.95,.5); at(thunder(3.0),30.0,.35)
i0,i1=int(19.55*SR),int(19.9*SR); o[:,i0:i1]=0
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.5*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('stones_sfx.wav',SR,o.T.astype(np.float32)); print('ok')
