# sound effects for ESCAPE06 (ice.js), 128 BPM grid, sfx only (his song "That's What It Takes - Instrumental" goes on top in the app)
import sys; sys.argv=[sys.argv[0]]
exec(open('msfx.py').read().split('from mad01')[0])
DUR=33.5; N=int(DUR*SR); o=np.zeros((2,N))
def at(x,sec,g=1,p=0): put(x,sec/B,g,p)
M_OUT,T_FREE,T_FLIP,T_OUT,D_FREE,D_OUT,H_SPLIT=11.12,14.0,15.6,16.6,20.6,21.85,28.6
def tap(): t=T(.08); return (np.sin(2*np.pi*3200*t)+.5*np.sin(2*np.pi*5100*t))*np.exp(-t*60)*.5
def creak(d=1.2): t=T(d); return np.sin(2*np.pi*np.cumsum(90+40*np.sin(2*np.pi*.7*t)+r.normal(size=len(t))*30)/SR)*.25*np.sin(np.pi*t/d)
def icecrack(): t=T(.4); return np.tanh(F(nz(.4),[1500,9000],'band')*np.exp(-t*18)*3)*.8+np.sin(2*np.pi*np.cumsum(3000*np.exp(-t*9)+400)/SR)*np.exp(-t*12)*.3
def shatter(): return np.pad(np.tanh(snap()*1.2)*.9,(0,int(.5*SR)))+sum(np.pad(chime(r.uniform(2600,4200))*.35,(int(i*.03*SR),int(.2*SR)))[:int(.7*SR)] for i in range(6))
def firel(d): t=T(d); return F(nz(d),[300,3000],'band')*(.5+.5*(r.random(len(t))<.01)*4)*.25*np.minimum(1,t/.3)
def splash(d=1.0): t=T(d); return np.tanh((F(nz(d),[300,5000],'band')*np.exp(-t*5)+F(nz(d),[60,300],'band')*np.exp(-t*8)*1.5)*2)*.9
def heart(): t=T(.5); return np.sin(2*np.pi*55*t)*np.exp(-t*18)*1.2+np.sin(2*np.pi*50*np.maximum(t-.18,0))*np.exp(-np.maximum(t-.18,0)*18)*(t>.18)
def windb(d): t=T(d); return F(nz(d),[200,1200],'band')*.22*(1+.4*np.sin(2*np.pi*.25*t))
at(windb(33.5),0,1)
for s in np.arange(0,28,2.4): at(creak(1.4),s,.6,(-1)**int(s)*.3)
for i in range(4): at(chime(1320+i*180),.3+i*B,.5)
at(boom(.6),0,.5)
# Hard Work taps every beat
k=0
while k*B<H_SPLIT: at(tap(),k*B,.45,.5); k+=1
# Money: lighter + fire, slide, fall, splash
at(click(),.9,.6,-.6); at(firel(7.6),1.0,1,-.6)
for s in np.arange(1.2,8.5,.7): at(coin(),s,.25,-.6)
at(whoosh(1.2,300,2500),8.6,.5,-.6); at(fallwh(1.4) if False else whoosh(.6,1500,400),M_OUT,.6,-.6); at(splash(1.2),M_OUT+1.6,.8,-.6)
# Talent: kicks crack, shatter, flip, fall
for s in np.arange(0,T_FREE,2*B): at(punch(.9),s+.15,.35,-.25); at(icecrack(),s+.17,.25,-.25)
at(shatter(),T_FREE,.9,-.25); at(whoosh(.5,500,3000),T_FLIP,.6,-.2); at(icecrack(),T_FLIP+.5,.7,-.2); at(thud(),T_OUT-.05,.6); at(whoosh(.8,2000,300),T_OUT,.5,-.2)
# Madness: headbutts every beat, shatter, running blind, off the edge
for s in np.arange(1,D_FREE,B): at(thud(),s,.3,.25); at(icecrack(),s+.02,.15,.25)
at(shatter(),D_FREE,.9,.25)
for s in np.arange(D_FREE+.1,D_OUT,.15): at(step(),s,.5,.25)
at(whoosh(.8,2000,300),D_OUT,.6,.25); at(splash(1.2),D_OUT+1.7,.7,.25)
# finale
for s in(H_SPLIT-1.4,H_SPLIT-.9,H_SPLIT-.45): at(heart(),s,.9)
at(icecrack(),H_SPLIT,1.0); at(boom(1.2),H_SPLIT,.8); at(whoosh(.8,2000,300),H_SPLIT+.4,.5); at(splash(1.4),H_SPLIT+2.0,.8)
at(bell(1150,1.2),H_SPLIT+.8,.5); at(sparkle(),H_SPLIT+.85,.5)
o=np.tanh(o*.8); o*=.8/np.abs(o).max(); f=int(.2*SR); o[:,-f:]*=np.linspace(1,0,f)
WV.write('isfx6.wav',SR,o.T.astype(np.float32)); print('ok')
