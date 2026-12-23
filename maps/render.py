import sys,json,subprocess,math,cv2,numpy as np
from draw import *
from script import S
T=json.load(open('tts/t.json'));FPS=30;WV=(-300,-900,33800);LEAD=.25
ext=[0]*len(S);GAP=.32
for i,(t,k,d) in enumerate(S):
    ext[i]={'guess':3.0,'morph':3.2,'final':1.0,'rank':2.6}.get(k,GAP)
    if k=='scale':ext[i]=.55
ext[-1]=3.5;ext[1]=.8
D=[LEAD+T[i]['dur']+ext[i] for i in range(len(S))];N=[round(x*FPS) for x in D]
norm=lambda w:''.join(c for c in w.lower() if c.isalnum())
def cue(i,ph,nth=0):
    ws=T[i]['words'];p=[norm(x) for x in ph.split()];W_=[norm(w[2]) for w in ws];h=[j for j in range(len(W_)) if all(j+q<len(W_) and W_[j+q]==p[q] for q in range(len(p)))]
    if not h:
        h=[j for j in range(len(W_)) if W_[j]==p[0]]
        if not h:raise SystemExit(f'cue {i} {ph} {W_}')
    return ws[h[nth]][0]+LEAD
def ease(u):u=min(1,max(0,u));return u*u*(3-2*u)
def back(u):u=min(1,max(0,u))-1;return 1+2.2*u**3+1.2*u*u
def fit(bs,m=1.0,yoff=.05):
    x0=min(b[0] for b in bs);y0=min(b[1] for b in bs);x1=max(b[2] for b in bs);y1=max(b[3] for b in bs)
    w=max((x1-x0)/.66,(y1-y0)/.56*FW/FH)*m;return((x0+x1)/2,(y0+y1)/2-yoff*w*FH/FW*-.35,w)
def box(k,s):
    c=W[k];b=c['bb'] if k not in('NZL','IDN') else c['fb'];a=c['anc'];return[a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s,a[0]+(b[2]-a[0])*s,a[1]+(b[3]-a[1])*s]
def plan(i):
    k,d=S[i][1],S[i][2]
    if k=='scale':
        c=d['c'];s=W[c]['s'];v1=fit([box(c,1)],1.15);nb=box(c,s);bs=[nb];cp=None
        if 'cmp' in d:
            q=d['cmp'];b=box(q,1);qw,qh=b[2]-b[0],b[3]-b[1];gap=.18*max(nb[2]-nb[0],qw);cx_=nb[2]+gap+qw/2;a=W[q]['anc'];cp=(cx_+a[0]-(b[0]+b[2])/2,(nb[1]+nb[3])/2+a[1]-(b[1]+b[3])/2);bs.append([nb[2]+gap,(nb[1]+nb[3])/2-qh/2,nb[2]+gap+qw,(nb[1]+nb[3])/2+qh/2])
        v2=fit(bs,1.12);
        if s<1 and 'cmp' not in d:v2=(v1[0],v1[1],v1[2]*(.62 if s<.5 else .95))
        return v1,v2,cp
    if k=='guess':v=fit([box(d['c'],1)],1.15);return v,v,None
    return WV,WV,None
def state(i):
    sc={}
    for j in range(i):
        if S[j][1]=='scale':sc[S[j][2]['c']]=W[S[j][2]['c']]['s']
    return sc
def lerpv(a,b,u,arc=0):
    w=math.exp(math.log(a[2])*(1-u)+math.log(b[2])*u)*(1+arc*math.sin(math.pi*u))
    if abs(a[2]-b[2])/a[2]>.02:
        p=(a[2]-math.exp(math.log(a[2])*(1-u)+math.log(b[2])*u))/(a[2]-b[2])
    else:p=u
    return(a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p,w)
class Layers:
    def __init__(s):s.l=[]
    def add(s,v,sc,skip,q=1.0,m=1.25):
        w=int(FW*m*q)//2*2;h=int(FH*m*q)//2*2;s.l.append((mapimg((v[0],v[1],v[2]*m),w,h,sc,skip),(v[0],v[1],v[2]*m)))
    def frame(s,v):
        out=None
        for im,iv in sorted(s.l,key=lambda z:-z[1][2]):
            h,w=im.shape[:2];ip=w/iv[2];p=FW/v[2];z=p/ip;M=np.float32([[z,0,FW/2-z*(w/2+(v[0]-iv[0])*ip)],[0,z,FH/2-z*(h/2+(v[1]-iv[1])*ip)]])
            x0,y0=M[0,2],M[1,2];x1,y1=x0+w*z,y0+h*z
            if x1<=0 or y1<=0 or x0>=FW or y0>=FH:continue
            inter=cv2.INTER_AREA if z<.5 else cv2.INTER_LINEAR
            if out is None:out=cv2.warpAffine(im,M,(FW,FH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(204,124,42,255))
            else:
                a=[max(0,int(math.ceil(x0))+2),max(0,int(math.ceil(y0))+2),min(FW,int(x1)-2),min(FH,int(y1)-2)]
                if a[2]>a[0] and a[3]>a[1]:
                    M2=M.copy();M2[0,2]-=a[0];M2[1,2]-=a[1];out[a[1]:a[3],a[0]:a[2]]=cv2.warpAffine(im,M2,(a[2]-a[0],a[3]-a[1]),flags=cv2.INTER_LINEAR)
        return out if out is not None else np.ascontiguousarray(sea(FH,FW))
def fmt(a):
    return f'{a/1e6:.1f}M KM²' if a>=1e6 else f'{a/1e3:.0f}K KM²' if a>=1e4 else f'{a:,.0f} KM²'
RANK=['IND','CHN','USA','IDN','PAK','NGA','BRA','BGD','RUS','ETH'];NM=dict(TUR='TURKEY',USA='UNITED STATES',GBR='UNITED KINGDOM',COD='DR CONGO',PNG='PAPUA NEW GUINEA')
nm=lambda k:NM.get(k,W[k]['name'].upper())
def shot(i,only=None):
    txt,k,d=S[i];n=N[i];sc=state(i);v1,v2,cp=plan(i);prev=plan(i-1)[1] if i and S[i-1][1] not in('pair',) else WV
    if i and S[i-1][1]=='pair':prev=v1
    enc=None
    if only is None:enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{FW}x{FH}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60',f'shots/{i:02d}.mp4'],stdin=subprocess.PIPE)
    L=Layers();fr=only if only is not None else range(n)
    if k in('scale','guess','world'):
        c=d.get('c');skip=(c,) if c else ('IND','CAN') if i==2 else ()
        L.l.append((mapimg((WV[0],WV[1],WV[2]*1.05),4800,2700,sc,skip),(WV[0],WV[1],WV[2]*1.05)))
        if k!='world':
            L.add(v1,sc,skip)
            if v2!=v1:L.add(v2,sc,skip)
            if prev!=WV and i and S[i-1][2].get('c')!=c:L.add(prev,sc,skip,q=.8,m=1.1)
    if k in('morph','final','rank'):order=sorted(W,key=lambda q:-W[q]['new'])
    if k in('final','rank'):
        base=np.ascontiguousarray(sea(FH*3//2,FW*3//2));s=surf(base);cx=cairo.Context(s);p=FW*1.5/WV[2];cx.translate(FW*.75,FH*.75);cx.scale(p,p);cx.translate(-WV[0],-WV[1])
        for q in order:country(cx,q,p,s=W[q]['s'],pos=W[q]['fin'],lw=2.2,shadow=4,face=('smug' if W[q]['s']>1 else 'scared') if W[q]['new']>1.8e6 else None,t=1)
        s.finish()
    go=cue(i,d['go']) if 'go' in d else None;ca=cue(i,d['cmpat']) if 'cmpat' in d else 1e9;gd=d.get('slow',1.35)
    if k=='rank':
        rc=[cue(i,w) for w in('India','China','the United' if 0 else 'three','Indonesia','Pakistan','Nigeria','Brazil','Bangladesh','Russia','Ethiopia')]
    for f in fr:
        t=f/FPS
        if k in('scale','guess','world'):
            tr=.75;v=v1
            if k=='world':v=(WV[0],WV[1],WV[2]*(1-.12*ease(t/D[i]) if i==2 else .88+.12*ease(t/D[i])))
            elif t<tr:
                far=math.hypot(prev[0]-v1[0],prev[1]-v1[1])/max(prev[2],v1[2]);v=lerpv(prev,v1,ease(t/tr),min(2.2,far*1.1))
            u=0
            if go is not None:
                lin=(t-go)/gd;u=(back(lin) if gd<2 else ease(lin));vu=ease((t-go-.05)/max(1.1,gd*.95));vu=min(1,max(0,u)) if W[c]['s']>6 else vu;v=lerpv(v1,v2,vu) if t>=max(go,tr) else v
            drift=1-.03*ease(t/D[i]);v=(v[0],v[1],v[2]*drift);im=L.frame(v)
            s=surf(im);cx=cairo.Context(s);p=FW/v[2]
            def cam():cx.identity_matrix();cx.translate(FW/2,FH/2);cx.scale(p,p);cx.translate(-v[0],-v[1])
            if c:
                cam();S1=W[c]['s'];cs=math.exp(math.log(S1)*u) if S1>1 else 1+(S1-1)*u
                if go is not None and t>go:country(cx,c,p,ghost=True)
                if cp and t>ca-.1:cx.identity_matrix();cx.set_source_rgba(.02,.06,.16,.62*ease((t-ca+.1)/.35));cx.paint();cam()
                face='smug' if S1>=1 else 'scared'
                if k=='guess' or(go is not None and t<go and S1>=1):face='smug' if k!='guess' else 'smug'
                if S1<1 and go is not None and t<go:face='smug'
                country(cx,c,p,s=cs,big=True,lw=4,shadow=9,face=face,t=t+i)
                if cp and t>ca-.1:
                    q=ease((t-ca+.1)/.35);a=W[d['cmp']];b=box(d['cmp'],1);cam();country(cx,d['cmp'],p,pos=cp,s=.3+.7*back((t-ca+.1)/.4),big=True,lw=4,shadow=9,alpha=q)
                    yy=FH/2+(cp[1]+b[3]-a['anc'][1]-v[1])*p;xx=FW/2+(cp[0]+(b[0]+b[2])/2-a['anc'][0]-v[0])*p;cx.identity_matrix();text(cx,nm(d['cmp']),xx,min(yy+48,850),50,alpha=q);text(cx,'TODAY',xx,min(yy+98,900),38,(1,.85,.1),alpha=q)
                cx.identity_matrix();q=back((t-.35)/.35)
                if t>.35:text(cx,nm(c),FW/2,84,112*min(q,1.06))
                if go is not None and t>go+.1:
                    r=(S1**2 if abs(u)>1 or u>.995 else cs*cs);big=S1>=1;val=r if big else 1/max(r,1e-6);tag=f'{val:.0f}' if val>=20 else f'{val:.1f}';w_=760;pill(cx,FW/2,985,w_,112,(.10,.66,.28) if big else (.88,.16,.18));text(cx,f'{tag}× {"BIGGER" if big else "SMALLER"}',FW/2,985,74)
                    text(cx,fmt(W[c]['old']),FW/2-w_/2-40,985,46,(.8,.88,1),al='r');text(cx,fmt(W[c]['old']*r),FW/2+w_/2+40,985,46,(1,.85,.1),al='l')
                if k=='guess':
                    g=t-T[i]['dur']-LEAD;q=back((t-.2)/.35)
                    if t>.2:
                        for xx,tx,co in((FW/2-300,'GROW',(.10,.66,.28)),(FW/2+300,'SHRINK',(.88,.16,.18))):pill(cx,xx,970,460*min(1,q),116,co);text(cx,tx,xx,970,78*min(1,q))
                    if g>0:
                        m=3-int(g);u2=g%1
                        if m>0:text(cx,str(m),FW/2,FH/2,300*(1.25-.25*ease(u2*4)),(1,.85,.1),alpha=1-max(0,(u2-.8)/.2))
            elif i==2:
                g1,g2=cue(2,'grows')-.1,cue(2,'shrinks')-.1;bump=lambda a:min(1,max(0,back((t-a)/.5))) if t>a else 0
                cam();country(cx,'CAN',p,ghost=True) if t>g2 else None
                country(cx,'CAN',p,s=1-.62*bump(g2),big=True,lw=2 if t<g2 else 4,shadow=0 if t<g2 else 8,face='scared' if t>g2 else None,t=t)
                country(cx,'IND',p,s=1+.95*bump(g1),big=True,lw=2 if t<g1 else 4,shadow=0 if t<g1 else 8,face='smug' if t>g1 else None,t=t);cx.identity_matrix()
                for a,b_,tx,co in((cue(2,'one simple'),cue(2,'every'),'ONE SIMPLE RULE',(1,.85,.1)),(cue(2,'same'),g1-1.0,'SAME LAND FOR EVERYONE',(1,.85,.1)),(g1,g2-.75,'MORE PEOPLE = GROW',(.35,.95,.5)),(g2,99,'FEWER PEOPLE = SHRINK',(1,.45,.42))):
                    if a<=t<b_:text(cx,tx,FW/2,975,104*min(1.05,back((t-a)/.3)),co)
            elif d.get('big'):
                cx.identity_matrix();a=T[i]['words'][-1][0]-3.2
                if t<a:text(cx,'8.2 BILLION PEOPLE',FW/2,975,104*min(1.05,back((t-.5)/.3)),(1,1,1)) if t>.5 else None
                else:text(cx,d['big'],FW/2,975,100*min(1.05,back((t-a)/.35)),(1,.85,.1))
            s.finish()
        elif k=='pair':
            im=np.ascontiguousarray(sea(FH,FW));s=surf(im);cx=cairo.Context(s);new=d['state']=='new';A,B=d['a'],d['b'];sa,sb=(W[A]['s'],W[B]['s']) if new else (1,1);ba,bb=box(A,sa),box(B,sb)
            wa,wb=ba[2]-ba[0],bb[2]-bb[0];gap=.16*(wa+wb);tot=wa+wb+gap;p=1560/tot if not new else min(1500/tot,640/max(ba[3]-ba[1],bb[3]-bb[1]));z=1
            if d.get('zoomb'):z=1+6*ease(t/1.8)
            xb=(tot/2-wb/2);fx=xb*p*ease(t/1.8) if d.get('zoomb') else 0;P=p*z
            def at(K_,s_,x,bo,fc,q=1):
                a=W[K_]['anc'];cx.identity_matrix();cx.translate(FW/2,560);cx.scale(P,P);cx.translate(-fx/p,0);country(cx,K_,P,s=s_*q,pos=(x+(a[0]-(bo[0]+bo[2])/2),(a[1]-(bo[1]+bo[3])/2)),big=True,lw=4,shadow=10,face=fc,t=t+.6);return FW/2+(x-fx/p)*P,560+(bo[3]-bo[1])/2*P
            q=1;x,y=at(A,sa,-tot/2+wa/2,ba,'scared' if new else 'smug',q)
            if x>-200:text(cx,'',0,0,1);cx.identity_matrix();text(cx,'RUSSIA',x,y+70,76)
            tb=cue(0,'tiny')-.1 if i==0 else 0
            if t>=tb:
                x,y=at(B,sb,xb,bb,'smug',back((t-tb)/.4) if i==0 else 1);cx.identity_matrix();text(cx,'BANGLADESH',x,y+(70 if i!=1 else 90),76 if new else 90 if i==1 else 50)
            if i==0 and t>cue(0,'more than a'):text(cx,'116× BIGGER',FW/2-120,110,110*min(1.05,back((t-cue(0,'more than a'))/.35)),(1,.85,.1))
            if i==1:text(cx,'WATCH THIS ONE',FW/2,110,110*min(1.05,back((t-.6)/.35)),(1,.85,.1)) if t>.6 else None
            if new:
                text(cx,'BIGGER THAN RUSSIA!',FW/2,110,116*min(1.05,back((t-.5)/.35)),(1,.85,.1)) if t>.5 else None
            s.finish()
        elif k=='morph':
            im=np.ascontiguousarray(sea(FH,FW));s=surf(im);cx=cairo.Context(s);p=FW/WV[2];cx.translate(FW/2,FH/2);cx.scale(p,p);cx.translate(-WV[0],-WV[1]);u=ease((t-1.0)/3.6)
            for q in order:
                a=W[q]['anc'];b=W[q]['fin'];country(cx,q,p,s=math.exp(math.log(W[q]['s'])*u),pos=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),lw=1.5,shadow=3*u,face=('smug' if W[q]['s']>1 else 'scared') if W[q]['new']>1.8e6 and u>.6 else None,t=1)
            s.finish()
        else:
            z=1+.04*ease(t/D[i])
            if k=='rank':z=1.04
            M=np.float32([[z/1.5,0,FW/2*(1-z)],[0,z/1.5,FH/2*(1-z)]]);im=np.ascontiguousarray(cv2.warpAffine(base,M,(FW,FH),flags=cv2.INTER_AREA));s=surf(im);cx=cairo.Context(s);p=FW/WV[2]*z
            xy=lambda q:(FW/2+(W[q]['fin'][0]-WV[0])*p,FH/2+(W[q]['fin'][1]-WV[1])*p)
            if i==31:
                for q,w_ in(('CAN','Canada'),('AUS','Australia'),('MNG','Mongolia')):
                    t0=cue(i,w_)-.15
                    if t>t0:
                        x,y=xy(q);r=max(34,math.sqrt(W[q]['new'])*p*.95)*(2-min(1.0,back((t-t0)/.35)));cx.new_path();cx.arc(x,y,r,0,7);cx.set_source_rgb(.05,.07,.16);cx.set_line_width(15);cx.stroke();cx.arc(x,y,r,0,7);cx.set_source_rgb(1,.85,.1);cx.set_line_width(8);cx.stroke();text(cx,nm(q),x,y+r+40 if q!='MNG' else y-r-34,46,(1,.85,.1))
            if d.get('big'):text(cx,d['big'],FW/2,990,120*min(1.05,back((t-.3)/.35)),(1,.85,.1)) if t>.3 else None
            if k=='rank':
                cx.set_source_rgba(.03,.06,.16,.82);cx.rectangle(40,40,640,1000);cx.fill();text(cx,'NEW TOP 10',360,96,72,(1,.85,.1))
                for j,q in enumerate(RANK):
                    t0=rc[j]-.1;y=182+j*90
                    if t>t0:
                        o=back((t-t0)/.35);cx.save();cx.translate(-420*(1-min(1,o)),0);text(cx,str(j+1),104,y,56,((1,.8,.1),(.85,.88,.95),(.9,.55,.25))[j] if j<3 else (1,1,1));su,fw=flag(W[q]['iso'],False);cx.save();cx.translate(150,y-30);cx.scale(80/fw,80/fw);cx.set_source_surface(su);cx.paint();cx.restore();text(cx,nm(q),252,y,42,al='l');cx.restore()
                        cur=t<t0+1.15
                        if cur:
                            x,yy=xy(q);r=math.sqrt(W[q]['new'])*p*.8*(1.25-.25*min(1,o));cx.new_path();cx.arc(x,yy,r,0,7);cx.set_source_rgb(1,.85,.1);cx.set_line_width(9);cx.stroke()
            s.finish()
        if enc:enc.stdin.write(im.tobytes())
        else:cv2.imwrite(f'st/{i:02d}_{f:04d}.jpg',cv2.resize(im[...,:3],(960,540),interpolation=cv2.INTER_AREA))
    if enc:enc.stdin.close();enc.wait();print(i,k,n,flush=True)
if __name__=='__main__':
    import os,time;os.makedirs('shots',exist_ok=True);os.makedirs('st',exist_ok=True)
    if sys.argv[1]=='st':
        for i in range(len(S)):
            a=time.time();shot(i,[int(N[i]*q) for q in((.55,.95) if S[i][1] in('scale','guess') else (.3,.93))]);print(i,round(time.time()-a,1),flush=True)
    else:
        for i in map(int,sys.argv[2:]):shot(i)
