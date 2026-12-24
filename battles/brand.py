from v import *
import v
def surf(w,h): s=C.ImageSurface(C.FORMAT_RGB24,w,h); return s,C.Context(s)
def save(s,w,h,n):
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[:,:,:3].copy(); cv2.imwrite(n,a); return a
# profile
s,c=surf(800,800); 
for i,n in enumerate(('talent','work','money','luck')):
    a=-pi/2+i*pi/2; c.move_to(400,400); c.arc(400,400,600,a,a+pi/2); c.close_path(); rgb(c,mix(COL[n],INK,.12)); c.fill()
rgb(c,(1,1,1)); c.set_line_width(14)
for q in((400,0,400,800),(0,400,800,400)): c.move_to(*q[:2]); c.line_to(*q[2:]); c.stroke()
c.arc(400,400,268,0,2*pi); rgb(c,INK); c.fill_preserve(); rgb(c,(1,1,1)); c.set_line_width(14); c.stroke()
c.save(); c.translate(400,440); c.scale(3.9,3.9); c.arc(0,0,48,0,2*pi); fs(c,COL['work']); face(c,'angry',0,0); c.translate(0,-14); helmet(c); c.restore()
save(s,800,800,'profile.png')
# banner: safe area x 507..2053, y 508..931
w,h=2560,1440; s,c=surf(w,h); xs=[0,800,1280,1760,2560]
for i,n in enumerate(WHO):
    k=COL[n]; g=C.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*mix(k,INK,.75)); g.add_color_stop_rgb(1,*mix(k,INK,.45)); c.rectangle(xs[i],0,xs[i+1]-xs[i],h); c.set_source(g); c.fill()
    c.rectangle(xs[i],905,xs[i+1]-xs[i],h-905); rgb(c,mix(k,INK,.12)); c.fill()
    if i: c.rectangle(xs[i]-6,0,12,h); rgb(c,(1,1,1)); c.fill()
rr(c,858,528,844,350,40); rgb(c,INK,.94); c.fill_preserve(); rgb(c,(1,1,1)); c.set_line_width(10); c.stroke()
txt(c,'WHO GETS',1280,665,118); txt(c,'100%?',1280,848,178,COL['talent'])
for n,x,d in(('luck',590,1),('money',755,1),('talent',1805,-1),('work',1968,-1)): fig(c,n,x,900,G,d,1.12)
a=save(s,w,h,'banner.png')
p=cv2.imread('profile.png'); m=np.zeros((800,800),np.uint8); cv2.circle(m,(400,400),400,255,-1); p[m==0]=245
sm_=cv2.resize(p,(98,98),interpolation=cv2.INTER_AREA)
o=np.full((900,1546,3),245,np.uint8); o[:423]=a[508:931,507:2053]; o[450:850,40:440]=cv2.resize(p,(400,400),interpolation=cv2.INTER_AREA); o[600:698,520:618]=sm_; o[500:905-5,700:1411]=cv2.resize(a,(711,400),interpolation=cv2.INTER_AREA)
cv2.imwrite('bprev.png',o)
