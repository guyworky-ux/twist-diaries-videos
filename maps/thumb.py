from draw import *
from render import box
W2,H2=1280,720
a=np.zeros((H2,W2,4),np.uint8);s=surf(a);cx=cairo.Context(s)
def burst(x0,x1,c1,c2,px,py):
    cx.save();cx.rectangle(x0,0,x1-x0,H2);cx.clip();cx.set_source_rgb(*c1);cx.paint();cx.set_source_rgb(*c2)
    for i in range(16):
        q=i*math.pi/8;cx.move_to(px,py);cx.line_to(px+1500*math.cos(q),py+1500*math.sin(q));cx.line_to(px+1500*math.cos(q+math.pi/16),py+1500*math.sin(q+math.pi/16));cx.close_path();cx.fill()
    cx.restore()
burst(0,640,(.13,.42,.75),(.16,.48,.82),300,360);burst(640,1280,(.95,.55,.08),(1,.65,.14),960,400)
def put(k,sc,x,y,h=None,w=None,face=None):
    b=box(k,1);p=(h/(b[3]-b[1])) if h else w/(b[2]-b[0]);A=W[k]['anc'];cx.identity_matrix();cx.translate(x,y);cx.scale(p,p);country(cx,k,p,pos=(A[0]-(b[0]+b[2])/2,A[1]-(b[1]+b[3])/2),big=True,lw=7,shadow=14,face=face,t=.9)
rb=box('RUS',1);ib=box('IND',1);k0=590/(rb[2]-rb[0])
put('RUS',1,318,300,w=590,face='smug');put('IND',1,330,560,h=(ib[3]-ib[1])*k0,face='scared')
kk=585/((ib[3]-ib[1])*W['IND']['s'])
put('IND',1,985,415,h=585,face='smug');put('RUS',1,775,628,w=(rb[2]-rb[0])*W['RUS']['s']*kk,face='scared')
cx.identity_matrix();cx.set_source_rgb(1,1,1);cx.rectangle(633,0,14,H2);cx.fill()
text(cx,'TODAY',318,85,118);text(cx,'FAIR MAP',955,72,104,(1,.95,.2));
text(cx,'TINY?!',765,545,74,(1,1,1),(.8,.05,.08),rot=-.06);s.finish();cv2.imwrite('thumb.jpg',a[...,:3],[1,93])
