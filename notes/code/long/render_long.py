import json,subprocess,numpy as np,re,sys
from PIL import Image,ImageDraw,ImageFont
c=json.load(open('long.json')); plan=json.load(open('plan.json')); vo=json.load(open('vo_long.json'))
W,H,FPS=1920,1080,30
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def mont(sz,w=800):
    f=ImageFont.truetype(MONT,sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
efont=ImageFont.truetype(EMO,109); ecache={}
def emoji(e,h):
    k=(e,h)
    if k not in ecache:
        im=Image.new('RGBA',(160,160),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.text((10,10),e,font=efont,embedded_color=True)
        bb=im.getbbox(); im=im.crop(bb); r=h/im.height
        ecache[k]=im.resize((max(1,int(im.width*r)),h),Image.LANCZOS)
    return ecache[k]
def A(sz): return ImageFont.truetype(ANTON,sz)
# ---- timeline
t=0; T={}
for n,f,d in plan:
    T[n]=(t,t+d); t+=d
TOTAL=t
ents=c['entries']; byrank={e['rank']:e for e in ents}
estart={}; eend={}; rstart={}
for e in ents:
    r=e['rank']; ms=[k for k in T if k.startswith(f"e{r}_")]
    estart[r]=min(T[k][0] for k in ms); eend[r]=max(T[k][1] for k in ms); rstart[r]=T[f"e{r}_r"][0]
vstart={'intro':0.3,'outro':T['outro'][0]+1.2}
for e in ents: vstart[f"e{e['rank']}"]=estart[e['rank']]+1.0
json.dump({'T':T,'vstart':vstart,'total':TOTAL,'estart':estart,'rstart':rstart},open('timing_long.json','w'))
# ---- captions
lines={'intro':c['intro']['line'],'outro':c['outro']['line']}
keys={'intro':['unreal','thirty'],'outro':['subscribe','comments']}
for e in ents: lines[f"e{e['rank']}"]=e['line']; keys[f"e{e['rank']}"]=e['key']
chunks=[]
for n,l in lines.items():
    words=l.split(); groups=[]; cur=[]
    for w in words:
        cur.append(w)
        if len(cur)==3 or (len(cur)>=2 and re.search(r'[,.!?]$',w)): groups.append(cur); cur=[]
    if cur:
        if len(cur)==1 and groups: groups[-1]+=cur
        else: groups.append(cur)
    tot=sum(len(w)+2 for w in words); t0=vstart[n]; d=vo[n]-0.1
    ks=set(k.lower() for k in keys[n])
    for g in groups:
        gd=d*sum(len(w)+2 for w in g)/tot; chunks.append((t0,t0+gd,tuple(g),tuple(ks))); t0+=gd
# ---- layers: each returns (np rgba array, x, y)
def to_layer(im):
    bb=im.getbbox()
    if not bb: return None
    a=np.asarray(im.crop(bb)).astype(np.uint16); return (a,bb[0],bb[1])
LC={}
def cached(key,fn):
    if key not in LC: LC[key]=to_layer(fn())
    return LC[key]
def new(): return Image.new('RGBA',(W,H),(0,0,0,0))
def outlined(d,xy,txt,font,fill,sw=8,anchor='la'):
    d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill='black',anchor=anchor)
def badge(r):
    e=byrank[r]; im=new(); d=ImageDraw.Draw(im)
    col='#FFD400'
    fN=A(96); fL=mont(50,800)
    num=f"#{r}"; nw=d.textlength(num,font=fN); lw=d.textlength(e['label'].upper(),font=fL); em=emoji(e['emoji'],54)
    bw=40+nw+26+lw+16+em.width+36
    d.rounded_rectangle((36,30,36+bw,30+130),radius=24,fill=(0,0,0,150))
    outlined(d,(36+40,30+65),num,fN,col,6,'lm')
    outlined(d,(36+40+nw+26,30+68),e['label'].upper(),fL,'white',5,'lm')
    im.alpha_composite(em,(int(36+40+nw+26+lw+16),30+38))
    return im
def progress(r):
    im=new(); d=ImageDraw.Draw(im)
    n=31-r; x0,x1,y=300,W-300,1040; gap=6; sw=(x1-x0-gap*29)/30
    for k in range(30):
        xa=x0+k*(sw+gap); filled=k<n
        colr=('#FFD400' if k==29 else '#E8212E') if filled else (255,255,255,90)
        d.rounded_rectangle((xa,y,xa+sw,y+16),radius=6,fill=colr)
    f=mont(30,800); outlined(d,(x0-20,y+8),"30",f,'white',4,'rm'); outlined(d,(x1+20,y+8),"#1",f,'#FFD400',4,'lm')
    return im
def card(r,sc):
    e=byrank[r]; im=new(); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,H),fill=(0,0,0,110))
    col='#FFD400' if r<=3 else 'white'
    f=A(int(330*sc)); outlined(d,(W/2,H/2-70),f"#{r}",f,col,14,'mm')
    fl=A(110); lab=e['label'].upper(); lw=d.textlength(lab,font=fl); em=emoji(e['emoji'],100)
    x=(W-(lw+24+em.width))/2; outlined(d,(x,H/2+150),lab,fl,'white',9,'lm'); im.alpha_composite(em,(int(x+lw+24),int(H/2+100)))
    return im
def slowtag():
    im=new(); d=ImageDraw.Draw(im); f=mont(46,800); txt="SLOW-MO REPLAY"
    tw=d.textlength(txt,font=f); em=emoji('⏪',46); bw=tw+em.width+80
    x0=W-36-bw; d.rounded_rectangle((x0,40,x0+bw,40+90),radius=24,fill='#E8212E')
    d.text((x0+34,85),txt,font=f,fill='white',anchor='lm'); im.alpha_composite(em,(int(x0+34+tw+14),62))
    return im
def likepill():
    im=new(); d=ImageDraw.Draw(im); f=mont(52,800); txt="LIKE & SUBSCRIBE"
    tw=d.textlength(txt,font=f); em=emoji('👍',56); bw=tw+em.width+90; x0=(W-bw)/2; y0=700
    d.rounded_rectangle((x0,y0,x0+bw,y0+110),radius=30,fill='#E8212E')
    im.alpha_composite(em,(int(x0+36),y0+27)); d.text((x0+36+em.width+18,y0+55),txt,font=f,fill='white',anchor='lm')
    return im
def caption(g,ks):
    im=new(); d=ImageDraw.Draw(im); f=A(92)
    parts=[(w,'#FFD400' if re.sub(r'[^a-z]','',w.lower()) in ks else 'white') for w in g]
    txt=' '.join(w for w,_ in parts).upper(); tw=d.textlength(txt,font=f)
    if tw>W-120: f=A(int(92*(W-120)/tw)); tw=d.textlength(txt,font=f)
    x=(W-tw)/2
    for w,col in parts:
        ww=w.upper(); outlined(d,(x,900),ww,f,col,9,'ls'); x+=d.textlength(ww+' ',font=f)
    return im
def intro_title():
    im=new(); d=ImageDraw.Draw(im); f=A(150); txt=c['title']
    tw=d.textlength(txt,font=f); em=emoji('💦',130); x=(W-tw-20-em.width)/2
    outlined(d,(x,300),txt,f,'white',12,'lm'); im.alpha_composite(em,(int(x+tw+20),235))
    f2=A(90); outlined(d,(W/2,470),"#1 IS UNREAL",f2,'#FFD400',9,'mm')
    return im
def outro_layer():
    im=new(); d=ImageDraw.Draw(im)
    outlined(d,(W/2,230),"SUBSCRIBE FOR THE",A(120),'white',10,'mm')
    outlined(d,(W/2,370),"NEXT RANKING",A(140),'#FFD400',11,'mm')
    f=mont(56,800); txt="SUBSCRIBE"; tw=d.textlength(txt,font=f); bw=tw+130; x0=(W-bw)/2; y0=480
    d.rounded_rectangle((x0,y0,x0+bw,y0+110),radius=20,fill='#E8212E')
    d.polygon([(x0+38,y0+33),(x0+38,y0+77),(x0+76,y0+55)],fill='white')
    d.text((x0+96,y0+55),txt,font=f,fill='white',anchor='lm')
    return im
def layers_at(t):
    L=[]
    if t<T['intro'][1]:
        L.append(cached('intro',intro_title))
    elif t>=T['outro'][0]:
        L.append(cached('outro',outro_layer))
    else:
        r=next(e['rank'] for e in ents if estart[e['rank']]<=t<eend[e['rank']]+1e-6)
        lt=t-estart[r]
        L.append(cached(('prog',r),lambda:progress(r)))
        if lt<1.4:
            sc=round(1.0+0.3*max(0,(0.2-lt)/0.2),2)
            L.append(cached(('card',r,sc),lambda:card(r,sc)))
        else:
            L.append(cached(('badge',r),lambda:badge(r)))
        if t>=rstart[r]: L.append(cached('slow',slowtag))
        if byrank[r].get('like') and vstart[f"e{r}"]+1.8<=t<vstart[f"e{r}"]+vo[f"e{r}"]+1.0:
            L.append(cached('like',likepill))
    for a,b,g,ks in chunks:
        if a<=t<b: L.append(cached(('cap',g,ks),lambda:caption(g,ks)))
    return [l for l in L if l]
def blend(fr,layer):
    a,x,y=layer; h,w=a.shape[:2]; reg=fr[y:y+h,x:x+w]
    al=a[:,:,3:4]; reg[:]=((reg.astype(np.uint16)*(255-al)+a[:,:,:3]*al)//255).astype(np.uint8)
if __name__=='__main__':
    dec=subprocess.Popen(['ffmpeg','-v','error','-i','base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',(sys.argv[1] if len(sys.argv)>1 else 'video_ov.mp4')],stdin=subprocess.PIPE)
    n=0
    while True:
        buf=dec.stdout.read(W*H*3)
        if len(buf)<W*H*3 or (len(sys.argv)>2 and n>=int(sys.argv[2])): break
        fr=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
        for l in layers_at(n/FPS): blend(fr,l)
        enc.stdin.write(fr.tobytes()); n+=1
        if n%1800==0: print('frame',n,flush=True)
    enc.stdin.close(); enc.wait(); print('frames',n,'total',TOTAL)
