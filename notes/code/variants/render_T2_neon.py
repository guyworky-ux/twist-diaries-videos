import json,subprocess,numpy as np,re
from PIL import Image,ImageDraw,ImageFont
c=json.load(open('cfg.json')); vo=json.load(open('vo.json'))
W,H,FPS=1080,1920,30
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def mont(sz,w=800):
    f=ImageFont.truetype(MONT,sz)
    try: f.set_variation_by_axes([w])
    except Exception as e: pass
    return f
fT=ImageFont.truetype(ANTON,84); fL=mont(58,800); fN=ImageFont.truetype(ANTON,64)
fC=ImageFont.truetype(ANTON,92); fF=ImageFont.truetype(ANTON,120); fCTA=mont(58,800)
efont=ImageFont.truetype(EMO,109)
ecache={}
def emoji(e,h):
    k=(e,h)
    if k not in ecache:
        im=Image.new('RGBA',(160,160),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.text((10,10),e,font=efont,embedded_color=True)
        bb=im.getbbox(); im=im.crop(bb); r=h/im.height
        ecache[k]=im.resize((max(1,int(im.width*r)),h),Image.LANCZOS)
    return ecache[k]
scenes=c['scenes']; starts=[]; t=0
for s in scenes: starts.append(t); t+=s['dur']
TOTAL=t
# voice timings
vstart=[0.1]; 
vstart.append(max(starts[1]+0.15,vstart[0]+vo[0]['dur']+0.12))
for i in range(2,len(vo)): vstart.append(starts[i]+0.15)
json.dump({'starts':starts,'vstart':vstart,'total':TOTAL},open('timing.json','w'))
# caption chunks
keys=set(k.lower() for s in scenes for k in s['key'])
chunks=[]
for i,v in enumerate(vo):
    words=v['text'].split()
    groups=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)==3 or (len(cur)>=2 and re.search(r'[,.]$',w)): groups.append(cur);cur=[]
    if cur:
        if len(cur)==1 and groups: groups[-1]+=cur
        else: groups.append(cur)
    tot=sum(len(w)+2 for w in words); t0=vstart[i]; d=v['dur']-0.15
    for g in groups:
        gd=d*sum(len(w)+2 for w in g)/tot
        chunks.append((t0,t0+gd,g)); t0+=gd
def outlined(d,xy,txt,font,fill,sw=8,anchor='la'):
    d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill='black',anchor=anchor)
# static title layer
def title_layer():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    a=c['screen_title']; b=c['part'].upper(); sz=96
    while True:
        f=ImageFont.truetype(ANTON,sz); ta=d.textlength(a,font=f); tb=d.textlength(' '+b,font=f); e=emoji(c['title_emoji'],int(sz*0.8))
        tot=ta+16+e.width+tb
        if tot<=W-70: break
        sz-=2
    x=(W-tot)/2; y=120
    outlined(d,(x,y),a,f,'#00E5FF',9); im.alpha_composite(e,(int(x+ta+8),int(y+sz*0.2)))
    outlined(d,(x+ta+16+e.width,y),' '+b,f,'white',9)
    return im
TITLE=title_layer()
ranks=sorted([s for s in scenes if s['rank']>0],key=lambda s:s['rank'])
ROW0,ROWH=500,118
def list_layer(revealed):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    pw=max(118+d.textlength(x['label'],font=fL)+80 for x in ranks)
    d.rounded_rectangle((22,ROW0-14,22+pw,ROW0+5*ROWH-14),radius=28,fill=(8,10,30,105),outline=(0,229,255,190),width=4)
    for s in ranks:
        r=s['rank']; y=ROW0+(r-1)*ROWH; col='#FF2BD6' if r==1 else 'white'
        outlined(d,(40,y),f"{r}.",fN,col,7)
        if r in revealed:
            outlined(d,(118,y+12),s['label'],fL,col,7)
            tw=d.textlength(s['label'],font=fL); e=emoji(s['emoji'],56)
            im.alpha_composite(e,(int(118+tw+14),y+14))
    return im
LCACHE={}
def frame_overlay(t):
    im=TITLE.copy()
    si=max(i for i,s0 in enumerate(starts) if s0<=t+1e-6); s=scenes[si]
    revealed=frozenset(scenes[j]['rank'] for j in range(1,si+1))
    if revealed not in LCACHE: LCACHE[revealed]=list_layer(revealed)
    im.alpha_composite(LCACHE[revealed])
    d=ImageDraw.Draw(im)
    lt=t-starts[si]
    if s['flash'] and lt<0.5:
        sc=1.0+0.25*max(0,(0.12-lt)/0.12)
        f=ImageFont.truetype(ANTON,int(120*sc)); tw=d.textlength(s['flash'],font=f)
        bw,bh=tw+80,int(170*sc); cx,cy=W/2,1200
        d.rounded_rectangle((cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),radius=26,fill='#00E5FF',outline='black',width=6)
        d.text((cx,cy),s['flash'],font=f,fill='black',anchor='mm')
    for a,b,g in chunks:
        if a<=t<b:
            parts=[(w,'#FFD400' if re.sub(r'[^a-z]','',w.lower()) in keys else 'white') for w in g]
            txt=' '.join(w for w,_ in parts).upper(); tw=d.textlength(txt,font=fC); x=(W-tw)/2
            if tw>W-60:
                f=ImageFont.truetype(ANTON,int(92*(W-60)/tw)); tw=d.textlength(txt,font=f); x=(W-tw)/2
            else: f=fC
            for w,col in parts:
                ww=w.upper()+' '; outlined(d,(x,1380),ww.strip(),f,col,9); x+=d.textlength(ww,font=f)
    if t>=TOTAL-1.6:
        txt=c['cta']; tw=d.textlength(txt,font=fCTA); e=emoji(c['cta_emoji'],60)
        bw=tw+e.width+90; x0=(W-bw)/2; y0=1545
        d.rounded_rectangle((x0,y0,x0+bw,y0+110),radius=28,fill='#FF2BD6',outline='white',width=4)
        d.text((x0+40,y0+55),txt,font=fCTA,fill='white',anchor='lm')
        im.alpha_composite(e,(int(x0+40+tw+14),y0+25))
    return im
if __name__=='__main__':
    dec=subprocess.Popen(['ffmpeg','-v','error','-i','base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','video_ov.mp4'],stdin=subprocess.PIPE)
    n=0
    while True:
        buf=dec.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        fr=Image.frombuffer('RGB',(W,H),buf).convert('RGBA')
        fr.alpha_composite(frame_overlay(n/FPS))
        enc.stdin.write(fr.convert('RGB').tobytes()); n+=1
    enc.stdin.close(); enc.wait(); print('frames',n)
