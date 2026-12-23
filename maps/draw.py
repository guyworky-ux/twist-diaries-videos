import cairocffi as cairo,cairosvg,io,math,numpy as np,cv2,os
from world import W
FW,FH=1920,1080
FF=cairo.ImageSurface
_f={}
def flag(iso,big):
    k=(iso,big)
    if k not in _f:
        w=1600 if big else 400;p=cairosvg.svg2png(url=f'flags/{iso}.svg',output_width=w,output_height=w*3//4);_f[k]=(cairo.ImageSurface.create_from_png(io.BytesIO(p)),w)
    return _f[k]
def path(cx,c):
    for poly in c['polys']:
        for ring in poly:
            cx.move_to(*ring[0])
            for q in ring[1:]:cx.line_to(*q)
            cx.close_path()
SEA=(.16,.50,.82)
def country(cx,k,ppk,s=1,pos=None,big=False,ghost=False,lw=2.2,shadow=0,alpha=1,face=None,t=0):
    """cx transform: km->px. s linear scale about anchor, pos new anchor."""
    c=W[k];ax,ay=c['anc'];px,py=pos or (ax,ay);cx.save();cx.translate(px,py);cx.scale(s,s);cx.translate(-ax,-ay);u=1/(ppk*s)
    if ghost:
        path(cx,c);cx.set_source_rgba(1,1,1,.16);cx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);cx.fill_preserve();cx.set_source_rgba(1,1,1,.65);cx.set_line_width(2.5*u);cx.set_dash([10*u,8*u]);cx.stroke();cx.restore();return
    cx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);cx.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        cx.save();cx.translate(shadow*.5*u,shadow*u);path(cx,c);cx.set_source_rgba(0,.05,.15,.45*alpha);cx.fill_preserve();cx.set_line_width(lw*2.4*u);cx.stroke();cx.restore()
    path(cx,c);cx.save();cx.clip_preserve();su,w=flag(c['iso'],big);x0,y0,x1,y1=c['bb'];bw,bh=x1-x0,y1-y0;z=max(bw/w,bh/(w*.75));p=cairo.SurfacePattern(su);p.set_extend(cairo.EXTEND_PAD);p.set_filter(cairo.FILTER_GOOD)
    q=bw/bh/1.333;zx=zy=z
    if q>1.2 or q<.55:zx,zy=bw/w,bh/(w*.75)
    m=cairo.Matrix();m.scale(1/zx,1/zy);m.translate(-(x0+bw/2-w*zx/2),-(y0+bh/2-w*.75*zy/2));p.set_matrix(m);cx.set_source(p);cx.paint_with_alpha(alpha);cx.restore()
    cx.set_source_rgba(1,1,1,alpha);cx.set_line_width(lw*u);cx.stroke()
    if face:
        fx,fy,r=c['face'];er=min(r*.40,.16*max(bw,bh))
        if er*ppk*s>6:
            bl=1 if (t%3.1)>.13 else .12;scared=face=='scared';wob=(math.sin(t*38)*.05*er if scared else 0)
            for sgn in(-1,1):
                ex,ey=fx+sgn*er*1.08+wob,fy-er*.15
                cx.save();cx.translate(ex,ey);cx.scale(1,bl*(1.12 if scared else 1));cx.arc(0,0,er,0,7);cx.restore();cx.set_source_rgb(1,1,1);cx.fill_preserve();cx.set_source_rgb(.05,.05,.08);cx.set_line_width(er*.13);cx.stroke()
                if bl==1:
                    lk=math.sin(t*1.3)*.25;pr=er*(.34 if scared else .52);cx.arc(ex+lk*er,ey+(-.1 if scared else .12)*er,pr,0,7);cx.set_source_rgb(.05,.05,.08);cx.fill();cx.arc(ex+lk*er-pr*.3,ey-pr*.4,pr*.3,0,7);cx.set_source_rgb(1,1,1);cx.fill()
                cx.set_line_cap(cairo.LINE_CAP_ROUND);cx.set_line_width(er*.26);cx.set_source_rgb(.05,.05,.08);i=ex-sgn*er*.75;o=ex+sgn*er*.85
                a,b=(ey-er*1.75,ey-er*1.35) if scared else (ey-er*1.02,ey-er*1.5)
                cx.move_to(i,a);cx.line_to(o,b);cx.stroke()
            my=fy+er*1.35
            if scared:cx.save();cx.translate(fx,my+er*.15);cx.scale(1,1.25);cx.arc(0,0,er*.36,0,7);cx.restore();cx.set_source_rgb(.25,.03,.05);cx.fill_preserve();cx.set_line_width(er*.12);cx.set_source_rgb(.05,.05,.08);cx.stroke()
            else:cx.arc(fx,my-er*.25,er*.8,.12*math.pi,.88*math.pi);cx.close_path();cx.set_source_rgb(1,1,1);cx.fill_preserve();cx.set_line_width(er*.14);cx.set_source_rgb(.05,.05,.08);cx.stroke()
    cx.restore()
import freetype_font as ftf
def text(cx,t,x,y,size,fill=(1,1,1),stroke=(.05,.07,.16),sw=.16,al='c',alpha=1,rot=0):
    cx.save();cx.set_font_face(ftf.face('LuckiestGuy-Regular.ttf'));cx.set_font_size(size);e=cx.text_extents(t);w=e[2];cx.translate(x,y)
    if rot:cx.rotate(rot)
    cx.move_to(-w/2 if al=='c' else 0 if al=='l' else -w,size*.36);cx.text_path(t);cx.set_line_join(cairo.LINE_JOIN_ROUND);cx.set_source_rgba(*stroke,alpha);cx.set_line_width(size*sw*2*.75);cx.stroke_preserve();cx.set_source_rgba(*fill,alpha);cx.fill();cx.restore();return w
def pill(cx,x,y,w,h,col,al=1):
    r=h/2;cx.new_path();cx.arc(x-w/2+r,y,r,math.pi/2,1.5*math.pi);cx.arc(x+w/2-r,y,r,-math.pi/2,math.pi/2);cx.close_path();cx.set_source_rgba(*col,al);cx.fill_preserve();cx.set_source_rgba(1,1,1,al);cx.set_line_width(6);cx.stroke()
def sea(h,w):
    y,x=np.mgrid[0:h:8,0:w:8].astype('f4');d=np.sqrt(((x-w/2)/w)**2+((y-h/2)/h)**2);g=(1.06-.42*d)[...,None]*np.array([.82,.50,.16])*255
    g=cv2.resize(g.clip(0,255).astype(np.uint8),(w,h));return np.dstack([g,np.full((h,w),255,np.uint8)]).copy()
def surf(a):return cairo.ImageSurface.create_for_data(memoryview(a.data).cast('B') if False else a,cairo.FORMAT_ARGB32,a.shape[1],a.shape[0],a.shape[1]*4)
def mapimg(v,w,h,sc,skip=(),fin=False):
    """v=(cx,cy,width km)"""
    a=np.empty((h,w,4),np.uint8);a[:]=(204,124,42,255);s=surf(a);cx=cairo.Context(s);ppk=w/v[2];cx.translate(w/2,h/2);cx.scale(ppk,ppk);cx.translate(-v[0],-v[1])
    cx.set_source_rgba(1,1,1,.07);cx.set_line_width(1.5/ppk)
    for i in range(-20,21):cx.move_to(i*1500,-9000);cx.line_to(i*1500,9000);cx.move_to(-19000,i*1500);cx.line_to(19000,i*1500)
    cx.stroke();hw,hh=v[2]/2,v[2]*h/w/2
    ks=sorted((k for k in W if k not in skip),key=lambda k:-W[k]['old']*sc.get(k,1)**2)
    def vis(k,z):
        c=W[k];b=c['fb'];A=c['anc'];return not(A[0]+(b[2]-A[0])*z<v[0]-hw or A[0]+(b[0]-A[0])*z>v[0]+hw or A[1]+(b[3]-A[1])*z<v[1]-hh or A[1]+(b[1]-A[1])*z>v[1]+hh)
    for k in ks:
        if sc.get(k,1)<1 and not fin and vis(k,1):country(cx,k,ppk,ghost=True)
    for k in ks:
        z=sc.get(k,1)
        if vis(k,z):country(cx,k,ppk,s=z,big=W[k]['fb'][2]-W[k]['fb'][0]>.3*v[2],lw=1.3 if v[2]>15000 else 2.2)
    s.finish();return a
