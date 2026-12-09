import json,subprocess,re,sys,math
from PIL import Image,ImageDraw,ImageFont
T=json.load(open('timeline.json')); vo=json.load(open('vo.json'))
W,H,FPS=1080,1920,30
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
FC={}
def F(sz):
    sz=int(sz)
    if sz not in FC: FC[sz]=ImageFont.truetype(ANTON,sz)
    return FC[sz]
efont=ImageFont.truetype(EMO,109); EC={}
def emoji(e,h):
    k=(e,int(h))
    if k not in EC:
        im=Image.new('RGBA',(200,160),(0,0,0,0)); ImageDraw.Draw(im).text((10,10),e,font=efont,embedded_color=True)
        im=im.crop(im.getbbox()); r=h/im.height
        EC[k]=im.resize((max(1,int(im.width*r)),int(h)),Image.LANCZOS)
    return EC[k]
VS=T['vstart']; TOTAL=T['total']
def L(i): return VS[i]
def Lend(i): return VS[i]+vo[i]['dur']
def wt(i,j): return [w for w in T['words'] if w[3]==i][j][1]
YEL='#FFD400'; ORG='#FF8A1F'; ICE='#3FE3FF'; RED='#FF3B3B'; TEAL='#2EE6C5'
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(lt): # scale for pop-in
    if lt<0: return 0
    if lt<0.12: return 0.6+0.55*lt/0.12
    if lt<0.22: return 1.15-0.15*(lt-0.12)/0.1
    return 1.0
def text_line(im,d,cx,y,parts,size,sw=10,scale=1.0):
    if scale<=0.05: return
    # parts: list of (text,color) or ('<emoji>',None)
    f=F(size*scale); tot=0; segs=[]
    for t,c in parts:
        if c is None: e=emoji(t,size*scale*0.85); segs.append((t,c,e.width+12)); tot+=e.width+12
        else: w=d.textlength(t,font=f); segs.append((t,c,w)); tot+=w
    x=cx-tot/2
    for t,c,w in segs:
        if c is None: im.alpha_composite(emoji(t,size*scale*0.85),(int(x+6),int(y+size*scale*0.2)))
        else: d.text((x,y),t,font=f,fill=c,stroke_width=int(sw*scale),stroke_fill='black')
        x+=w
def box(im,d,cx,cy,txt,size,fg,bg,scale=1.0,em=None,pad=36,radius=24):
    if scale<=0.05: return
    f=F(size*scale); tw=d.textlength(txt,font=f); ew=0
    if em: e=emoji(em,size*scale*0.9); ew=e.width+14
    bw=tw+ew+2*pad*scale; bh=size*scale*1.45
    d.rounded_rectangle((cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),radius=int(radius*scale),fill=bg,outline='black',width=5)
    d.text((cx-bw/2+pad*scale,cy),txt,font=f,fill=fg,anchor='lm')
    if em: im.alpha_composite(e,(int(cx-bw/2+pad*scale+tw+14),int(cy-e.height/2)))
# caption chunks: <=3 words, break at punctuation
words=T['words']; chunks=[]; cur=[]
for k,w in enumerate(words):
    cur.append(k)
    endp=re.search(r'[,.?!]$',w[0]); last=(k==len(words)-1) or words[k+1][3]!=w[3]
    if len(cur)==3 or endp or last or (len(cur)==2 and len(w[0])+len(words[cur[0]][0])>13):
        chunks.append(cur); cur=[]
KEY={'frog','dies','winter.','life.','wood','alaska,','minus','forty.','freeze.','ice','sixty','percent','solid.','heart','stops.','dead.','seven','months.','crazy','sugar.','hundred','antifreeze.','outside','survive.','spring','thaws,','beating','itself.','restarts','hops','nothing','freeze','skip','winter?','below.','follow',} or {'lake','seventeen','months','volcano','deleted','ninety','minutes.','minutes,','kilauea','wild.','lava','biggest','boiled','five','hours.','warm-up.','pit.','caved','water','first','two','hundred','fifty','steaming','crazy','cracks','ripped','steam','monster','gone.','replaced','delete.','make.','follow','lake.','lake,','crater','below.'}
# year display: join 'twenty'+'eighteen' etc.
YR={'eighteen':'18','nineteen':'19','twenty':'20'}
DISP={}
for k,w in enumerate(words):
    lw=re.sub(r'[^a-z]','',w[0].lower())
    if lw=='twenty' and k+1<len(words) and words[k+1][3]==w[3] and re.sub(r'[^a-z]','',words[k+1][0].lower()) in YR and not (k>0 and k-1 in DISP and DISP[k-1]=='20'):
        if words[k-1][0].lower().startswith(('in','december')) :
            DISP[k]='20'; DISP[k+1]=YR[re.sub(r'[^a-z]','',words[k+1][0].lower())]+re.sub(r'[a-zA-Z]','',words[k+1][0])
def cap_text(w): return re.sub(r'[^A-Za-z0-9\'\-?!,.]','',w).upper()
chunks=[];cur=[]
for k,w in enumerate(words):
    cur.append(k)
    endp=re.search(r'[,.?!]$',w[0]); last=(k==len(words)-1) or words[k+1][3]!=w[3]
    if DISP.get(k)=='20' and not last: continue
    if len(cur)>=3 or endp or last or (len(cur)==2 and len(w[0])+len(words[cur[0]][0])>13):
        chunks.append(cur); cur=[]
def counter_text(t,a,dur,v0,v1):
    p=ease((t-a)/dur); return v0+(v1-v0)*p
LIME='#8CFF3F'; DARK=(8,24,12,228); PINK='#FF4FA3'
import numpy as np
# frost overlay
_yy,_xx=np.mgrid[0:H,0:W]
_d=np.minimum(np.minimum(_xx,W-_xx),np.minimum(_yy,H-_yy)).astype(float)
_rng=np.random.default_rng(3); _n=_rng.random((H//6+1,W//6+1)); _n=np.kron(_n,np.ones((6,6)))[:H,:W]
_a=np.clip((1-_d/230)*1.1+(_n-0.5)*0.5,0,1)*200
_sp=(_rng.random((H,W))>0.9985)*255
_alpha=np.clip(_a+_sp*(_d<420),0,235).astype(np.uint8)
FROST=Image.fromarray(np.dstack([np.full((H,W),215,np.uint8),np.full((H,W),240,np.uint8),np.full((H,W),255,np.uint8),_alpha]),'RGBA')
FR_CACHE={}
def frost(a):
    k=int(a*10)
    if k not in FR_CACHE:
        im=FROST.copy(); al=im.getchannel('A').point(lambda v:int(v*k/10)); im.putalpha(al); FR_CACHE[k]=im
    return FR_CACHE[k]
SH=T['shots']
def shot_at(t):
    for s in SH:
        if s['start']<=t<s['start']+s['dur']: return s
    return SH[-1]
def ecg(im,d,t,mode,a):
    # panel y 150..360
    x0,x1,y0,y1=90,990,170,370
    d.rounded_rectangle((x0,y0,x1,y1),radius=26,fill=(5,12,8,215),outline=LIME if mode=='beat' else RED,width=5)
    pts=[]; cy=(y0+y1)/2+10
    for k in range(0,x1-x0-40,4):
        x=x0+20+k; ph=(k/180.0 - t*1.6)%1.0
        amp=1.0
        if mode=='flat': amp=max(0,1-(t-a)/0.5)*(1 if k< (x1-x0)*0.5 else 0.15)
        else: amp=min(1,(t-a)/0.6)
        v=0
        if 0.40<ph<0.44: v=-70
        elif 0.44<ph<0.48: v=55
        elif 0.30<ph<0.36: v=-14
        elif 0.6<ph<0.7: v=-18
        pts.append((x,cy+v*amp))
    d.line(pts,fill=LIME if mode=='beat' else RED,width=7,joint='curve')
    lab='HEART: 0 BPM' if mode=='flat' else 'HEART: BEATING'
    d.text(((x0+x1)/2,y0+34),lab,font=F(52),fill='white',anchor='mm',stroke_width=5,stroke_fill='black')
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    s=shot_at(t)
    if s['grade']=='frozen' or (s['line']==4):
        fa=min(1,(t-s['start'])/0.35) if s['start']>0 else min(1,0.6+t)
        im.alpha_composite(frost(fa*0.9))
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); pw=int(W*t/TOTAL)
    if pw>0: d.rectangle((0,0,pw,14),fill=LIME); d.rectangle((max(0,pw-40),0,pw,14),fill='white')
    # HOOK
    if t<wt(0,5)-0.04:
        sc=1.0+0.06*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,150,[('THIS FROG DIES','white')],128,12,sc)
        text_line(im,d,W/2,310,[('EVERY WINTER ',ICE),('❄️',None)],140,13,sc)
    elif t<Lend(0)+0.1:
        a=wt(0,5)
        text_line(im,d,W/2,150,[('...THEN COMES','white')],128,12,pop(t-a))
        text_line(im,d,W/2,310,[('BACK TO LIFE ',LIME),('🐸',None)],140,13,pop(t-a-0.05))
    a=wt(1,2)
    if a<=t<wt(1,10)-0.04: box(im,d,W/2,300,'THE WOOD FROG',84,'black',LIME,pop(t-a),'🐸')
    a=wt(1,10)
    if a<=t<wt(1,15)-0.04: box(im,d,W/2,300,'ALASKA',84,'white',DARK,pop(t-a),'📍')
    a=wt(1,15)
    if a<=t<Lend(1)+0.12:
        v=counter_text(t,a,0.45,0,40)
        text_line(im,d,W/2,200,[(f'-{v:.0f}° ',ICE),('🥶',None)],190,14,pop(t-a))
    a=wt(2,9)
    if a<=t<wt(2,14)-0.04: box(im,d,W/2,330,'UNDER THE LEAVES',80,'black',LIME,pop(t-a),'🍂')
    a=wt(2,14)
    if a<=t<Lend(2)+0.1: box(im,d,W/2,330,'...AND FREEZES',86,'black',ICE,pop(t-a),'❄️')
    a=wt(3,7)
    if a<=t<Lend(3)+0.12:
        v=counter_text(t,a,0.7,0,60)
        text_line(im,d,W/2,170,[(f'~{v:.0f}%',ICE)],200,15,pop(t-a))
        if t>=wt(3,12)-0.04: box(im,d,W/2,500,'OF ITS WATER = ICE',74,'black',ICE,pop(t-wt(3,12)+0.04),'🧊')
    a=L(4)
    if a<=t<Lend(4)+0.1:
        ecg(im,d,t,'flat',wt(4,1))
        y=470
        for j,(lab,wj) in enumerate([('BREATHING: OFF',3),('EYES: GLAZED',6)]):
            if t>=wt(4,wj)-0.04: box(im,d,W/2,y+j*120,lab,64,'white',(150,20,20,235),pop(t-wt(4,wj)+0.04))
    a=wt(5,5)
    if a<=t<wt(5,9)-0.04: text_line(im,d,W/2,220,[('DEAD? ',RED),('💀',None)],165,14,pop(t-a))
    a=wt(5,9)
    if a<=t<Lend(5)+0.15:
        v=counter_text(t,a,0.5,0,7)
        text_line(im,d,W/2,180,[(f'UP TO {v:.0f}','white')],150,13,pop(t-a))
        text_line(im,d,W/2,360,[('MONTHS ',ICE),('📅',None)],130,12,pop(t-a-0.05))
    a=L(6)
    if a<=t<Lend(6)+0.2: box(im,d,W/2,330,'THE CRAZY PART',100,'black',LIME,pop(t-a),'🤯')
    a=wt(7,8)
    if a<=t<wt(7,13)-0.04: box(im,d,W/2,330,'SUGAR RUSH',90,'white',PINK,pop(t-a),'🍬')
    a=wt(7,13)
    if a<=t<Lend(7)+0.12:
        v=counter_text(t,a,0.6,1,100)
        text_line(im,d,W/2,170,[(f'{v:.0f}x',PINK)],210,15,pop(t-a))
        box(im,d,W/2,520,'NORMAL BLOOD SUGAR',66,'white',DARK,pop(t-a-0.1))
    a=wt(8,4)
    if a<=t<wt(8,6)-0.04: box(im,d,W/2,330,'= ANTIFREEZE',96,'black',ICE,pop(t-a),'🧪')
    a=wt(8,6)
    if a<=t<Lend(8)+0.1:
        box(im,d,W/2,280,'ICE: OUTSIDE CELLS',72,'black',ICE,pop(t-a),'🧊')
        if t>=wt(8,13)-0.04: box(im,d,W/2,420,'CELLS: SAFE',80,'black',LIME,pop(t-wt(8,13)+0.04),'✅')
    a=wt(9,1)
    if a<=t<wt(9,7)-0.04: box(im,d,W/2,330,'SPRING',96,'black',LIME,pop(t-a),'🌱')
    a=wt(9,7)
    if a<=t<Lend(9)+0.1: ecg(im,d,t,'beat',a)
    a=L(10)
    if a<=t<Lend(10)+0.1: box(im,d,W/2,330,'STILL A MYSTERY',90,'white',DARK,pop(t-a),'❓')
    a=wt(11,8)
    if a<=t<Lend(11)+0.12: box(im,d,W/2,330,'LIKE NOTHING HAPPENED',70,'black',LIME,pop(t-a),'😎')
    a=L(12)
    if a<=t<L(13)-0.05:
        box(im,d,W/2,250,'FREEZE 7 MONTHS',76,'white',DARK,pop(t-a))
        box(im,d,W/2,380,'TO SKIP WINTER?',76,'white',DARK,pop(t-a-0.1))
        if t>=wt(12,9)-0.05:
            box(im,d,W/2-235,540,'YES',80,'black',ICE,pop(t-wt(12,9)+0.05),'❄️')
            box(im,d,W/2+235,540,'NO WAY',80,'white',RED,pop(t-wt(12,9)-0.1),'🔥')
    a=L(13)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,330,'1 CRAZY TRUE STORY',84,'black',LIME,sc)
        box(im,d,W/2,460,'EVERY DAY',84,'black',LIME,sc,'👉')
    # captions
    for ch in chunks:
        a=words[ch[0]][1]-0.03; b=words[ch[-1]][2]
        nxt=[c for c in chunks if words[c[0]][1]>words[ch[0]][1]]
        if nxt: b=min(max(b,words[ch[-1]][2]),words[nxt[0][0]][1]-0.03)
        if a<=t<b+0.12 and (not nxt or t<words[nxt[0][0]][1]-0.03):
            base=104; cs=pop(t-a) if t-a<0.22 else 1
            # merge year pairs
            items0=[]
            for k in ch:
                w=words[k]; s_=DISP.get(k,cap_text(w[0]))
                if k-1 in DISP and DISP.get(k-1)=='20' and k in DISP and items0:
                    p=items0[-1]; items0[-1]=(p[0]+s_,p[1],w[2],p[3]); continue
                lw=w[0].lower()
                key=re.sub(r'[^a-z\-.,]','',lw) in KEY or re.sub(r'[^a-z\-]','',lw) in KEY or k in DISP
                items0.append((s_,w[1],w[2],key))
            f=F(base); tot=sum(d.textlength(x[0],font=f) for x in items0)+d.textlength(' ',font=f)*(len(items0)-1)
            sz=base if tot<W-160 else base*(W-160)/tot
            y=1470; items=[]
            for s_,ta,tb,key in items0:
                on=ta-0.03<=t<tb+0.05
                ff=F(sz*(1.14 if on else 1.0)*cs)
                items.append((s_,ff,('black' if on else (LIME if key else '#FFFFFF')),on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill='white',outline='black',width=5)
                d.text((x,y+sz*cs*0.55),s_,font=ff,fill=col,stroke_width=(0 if on else 11),stroke_fill='black',anchor='lm')
                x+=d.textlength(s_,font=ff)+sp
            break
    return im
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'video_ov.mp4'
    dec=subprocess.Popen(['ffmpeg','-v','error','-i','base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    n=0
    while True:
        buf=dec.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        fr=Image.frombuffer('RGB',(W,H),buf).convert('RGBA'); fr.alpha_composite(frame(n/FPS))
        enc.stdin.write(fr.convert('RGB').tobytes()); n+=1
    enc.stdin.close(); enc.wait(); print('frames',n)
