import json,subprocess,re,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
C=json.load(open('code/quiz.json')); vo=json.load(open('vo.json'))
W,H,FPS=1080,1920,30
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def mont(sz,w=800):
    f=ImageFont.truetype(MONT,sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
anton=lambda s:ImageFont.truetype(ANTON,s)
efont=ImageFont.truetype(EMO,109); ecache={}
def emoji(e,h):
    k=(e,h)
    if k not in ecache:
        im=Image.new('RGBA',(160,160),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.text((10,10),e,font=efont,embedded_color=True)
        im=im.crop(im.getbbox()); r=h/im.height
        ecache[k]=im.resize((max(1,int(im.width*r)),h),Image.LANCZOS)
    return ecache[k]
BX0,BY0,BW,BH=0,260,1080,900
R=C['rounds']
# ---- timeline
starts=[];cds=[];reveals=[];qst=[];ast=[];t=0.0
for i,r in enumerate(R):
    q=vo['q'][i]['dur']; a=vo['a'][i]['dur']
    starts.append(t); qst.append(t+0.1)
    cs=t+0.1+max(0.35,q-0.8); cds.append(cs)
    rv=cs+1.8; reveals.append(rv); ast.append(rv+0.05)
    t=rv+a+0.45
endst=t; est=t+0.05; TOTAL=round(t+vo['e'][0]['dur']+0.7,2)
r['dur'] if False else None
durs=[(starts[i+1] if i+1<len(R) else TOTAL)-starts[i] for i in range(len(R))]
json.dump({'starts':starts,'cds':cds,'reveals':reveals,'qst':qst,'ast':ast,'est':est,'total':TOTAL},open('timing.json','w'),indent=1)
print('TOTAL',TOTAL,[round(d,2) for d in durs])
# ---- captions (word-proportional)
def chunks_for(text,t0,dur,maxw=3):
    words=text.split(); groups=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)==maxw or re.search(r'[,.!?]$',w): groups.append(cur);cur=[]
    if cur: groups.append(cur)
    tot=sum(len(w)+2 for w in words); d=dur-0.12; out=[]
    for g in groups:
        gd=d*sum(len(w)+2 for w in g)/tot; out.append((t0,t0+gd,g)); t0+=gd
    return out
CH=[]
for i in range(len(R)): CH+=chunks_for(vo['q'][i]['text'],qst[i],vo['q'][i]['dur'])
CH+=chunks_for(vo['e'][0]['text'],est,vo['e'][0]['dur'])
for i in range(len(R)):
    at=vo['a'][i]['text']
    if 'fact' in at.lower():
        rest=at.split('.',1)[1].strip(); d0=vo['a'][i]['dur']; f0=d0*0.22
        CH+=chunks_for(rest,ast[i]+f0,d0-f0)
KEY={'hearts,','blue','blood!','fact:','only','true','ten','easy','like','three!','impossible','score!','score','harder.','comment','ten.'}
def ol(d,xy,txt,font,fill,sw=8,anchor='la'):
    d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill='black',anchor=anchor)
# ---- static background
bg=Image.new('RGBA',(W,H)); g=np.linspace(0,1,H)[:,None]
arr=np.zeros((H,W,4),np.uint8); arr[...,0]=(8+10*g); arr[...,1]=(40+35*g); arr[...,2]=(38+20*g); arr[...,3]=255
bg=Image.fromarray(arr,'RGBA'); d=ImageDraw.Draw(bg)
# title
a='ANIMAL QUIZ'; b=' '+C['part']; sz=104; f=anton(sz)
ta=d.textlength(a,font=f); e=emoji('🐾',int(sz*0.75)); tb=d.textlength(b,font=f); tot=ta+18+e.width+tb; x=(W-tot)/2
ol(d,(x,40),a,f,'white',9); bg.alpha_composite(e,(int(x+ta+9),40+int(sz*0.32))); ol(d,(x+ta+18+e.width,40),b,f,'#FFD400',9)
f2=mont(44,800); ol(d,(W/2,205),'ONLY TRUE ANIMAL LOVERS SCORE 10/10',f2,'white',5,'mm')
LX=[40,560]; LY0,LSTEP=1195,86
fN=anton(66); fL=mont(50,800)
def list_layer(n):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k in range(10):
        x=LX[k//5]; y=LY0+(k%5)*LSTEP; col='#FFD400' if k==9 else 'white'
        ol(d,(x,y),f"{k+1})",fN,col,7)
        if k<n:
            nm=R[k]['name'].title(); ff=fL
            while d.textlength(nm,font=ff)>330: ff=mont(ff.size-2,800)
            ol(d,(x+(92 if k<9 else 108),y+12),nm,ff,col,6)
            tw=d.textlength(nm,font=ff); im.alpha_composite(emoji(R[k]['emoji'],50),(int(x+(92 if k<9 else 108)+tw+12),y+16))
    return im
LC={}
mask=Image.new('L',(BW,BH),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,BW-1,BH-1),radius=0,fill=255)
def overlay(t,fr):
    ri=max(i for i,s in enumerate(starts) if s<=t+1e-6)
    n=sum(1 for rv in reveals if rv<=t)
    if n not in LC: LC[n]=list_layer(n)
    fr.alpha_composite(LC[n]); d=ImageDraw.Draw(fr)
    lt=t-starts[ri]
    # flash card at round start
    if lt<0.5 and t<endst:
        txt='IMPOSSIBLE' if ri==9 else f'ROUND {ri+1}'
        sc=1.0+0.25*max(0,(0.12-lt)/0.12); ff=anton(int(110*sc)); tw=d.textlength(txt,font=ff)
        bw,bh=tw+80,int(160*sc); cx,cy=W/2,BY0+BH*0.42
        d.rounded_rectangle((cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),radius=26,fill='#18E39B' if ri<9 else 'white',outline='black',width=6)
        d.text((cx,cy),txt,font=ff,fill='#E8212E' if ri==9 else 'black',anchor='mm')
    # countdown
    cs=cds[ri]; rv=reveals[ri]
    if cs<=t<rv:
        k=int((t-cs)/0.6); num=str(3-k); ph=(t-cs)-0.6*k
        cx,cy,rr=W-110,BY0+110,78
        d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=(0,0,0,200),outline='white',width=6)
        d.arc((cx-rr+8,cy-rr+8,cx+rr-8,cy+rr-8),-90,-90+360*(1-ph/0.6),fill='#FFD400',width=10)
        ff=anton(int(96*(1+0.3*max(0,(0.1-ph)/0.1)))); d.text((cx,cy),num,font=ff,fill='white',anchor='mm')
    # answer card
    if rv<=t<(starts[ri+1] if ri+1<len(R) else endst):
        p=t-rv; sc=min(1,0.6+p/0.12*0.4) if p<0.12 else 1+0.06*max(0,1-(p-0.12)/0.15)
        nm=R[ri]['name']; ff=anton(int(130*sc)); tw=d.textlength(nm,font=ff); e=emoji(R[ri]['emoji'],int(110*sc))
        bw=tw+e.width+90; bh=int(180*sc); cx,cy=W/2,BY0+BH*0.5
        d.rounded_rectangle((cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),radius=30,fill='#FFD400',outline='black',width=7)
        d.text((cx-bw/2+35,cy),nm,font=ff,fill='black',anchor='lm')
        fr.alpha_composite(e,(int(cx-bw/2+35+tw+20),int(cy-e.height/2)))
    # captions
    for a0,a1,gg in CH:
        if a0<=t<a1:
            txt=' '.join(gg).upper(); ff=anton(88); tw=d.textlength(txt,font=ff)
            if tw>W-60: ff=anton(int(88*(W-60)/tw)); tw=d.textlength(txt,font=ff)
            x=(W-tw)/2
            for w in gg:
                col='#FFD400' if w.lower() in KEY else 'white'
                ol(d,(x,BY0+BH-150),w.upper(),ff,col,9); x+=d.textlength(w.upper()+' ',font=ff)
    if t>=TOTAL-1.6:
        txt='Follow for Part 6'; ff=mont(54,800); tw=d.textlength(txt,font=ff); e=emoji('👉',58)
        bw=tw+e.width+90; x0=(W-bw)/2; y0=1650
        d.rounded_rectangle((x0,y0,x0+bw,y0+108),radius=28,fill='#7B2FF7',outline='white',width=4)
        d.text((x0+40,y0+54),txt,font=ff,fill='white',anchor='lm'); fr.alpha_composite(e,(int(x0+40+tw+14),y0+25))
def clip_reader(i):
    r=R[i]; src=f"clips/{r['id']}.mp4"
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().split(','))
    z=r.get('zoom',1.0); ch=int(h/z)//2*2; cw=int(ch*BW/BH)//2*2
    if cw>w: cw=w//2*2; ch=int(cw*BH/BW)//2*2
    x=int(min(max(r['cx']*w-cw/2,0),w-cw)); y=int(min(max(r.get('cy',0.5)*h-ch/2,0),h-ch))
    nfr=int(round(durs[i]*FPS))+2
    vf=f"crop={cw}:{ch}:{x}:{y},scale={BW}:{BH}:flags=lanczos,fps={FPS},eq=saturation=1.12:contrast=1.04"
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(r['ss']),'-i',src,'-t',str(durs[i]+0.2),'-an','-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    return p
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'video_ov.mp4'
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    N=int(round(TOTAL*FPS)); cur=-1; p=None; last=None
    for n in range(N):
        t=n/FPS; ri=max(i for i,s in enumerate(starts) if s<=t+1e-6)
        if ri!=cur:
            if p: p.kill()
            p=clip_reader(ri); cur=ri
        buf=p.stdout.read(BW*BH*3)
        if len(buf)==BW*BH*3: last=Image.frombuffer('RGB',(BW,BH),buf)
        fr=bg.copy(); fr.paste(last,(BX0,BY0))
        dd=ImageDraw.Draw(fr); dd.rectangle((0,BY0-4,W,BY0),fill='white'); dd.rectangle((0,BY0+BH,W,BY0+BH+4),fill='white')
        overlay(t,fr); enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); print('frames',N)
