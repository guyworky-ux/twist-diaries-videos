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
import copy
words=copy.deepcopy(T['words'])
def _merge(line,j0,txt):
    idx=[k for k,w in enumerate(words) if w[3]==line]
    k0=idx[j0]; words[k0]=[txt,words[k0][1],words[k0+1][2],line,1]; del words[k0+1]
_merge(9,2,'2010,'); _merge(7,1,'1823,')
KEY={'lake','lightning','maracaibo','venezuela','capital','planet','three','hundred','nights','nine','hours','two','fifty','flashes','caribbean','trapped','mountains','cold','andes','monster','thunderclouds','sailors','lighthouse','spanish','fleet','crazy','stopped','dark','months','drought','april','back','sleep','below','follow','never-ending','storm','struck','1823','2010','record','niño','el','brutal','exposed','warm'}
def cap_text(w): return re.sub(r"[^A-Za-z0-9'\-?!,.ÑñÉé]",'',w).upper()
chunks=[];cur=[]
for k,w in enumerate(words):
    cur.append(k)
    endp=re.search(r'[,.?!]$',w[0]); last=(k==len(words)-1) or words[k+1][3]!=w[3]
    if len(cur)>=3 or endp or last or (len(cur)==2 and len(w[0])+len(words[cur[0]][0])>13):
        chunks.append(cur); cur=[]
def counter_text(t,a,dur,v0,v1):
    p=ease((t-a)/dur); return v0+(v1-v0)*p
VIO='#B57BFF'; CYA='#39E6FF'; NAVY=(10,8,40,230); GOLD='#FFC93C'; PAPER='#E9D3A4'
import numpy as np
SH=T['shots']
def shot_at(t):
    for s in SH:
        if s['start']<=t<s['start']+s['dur']: return s
    return SH[-1]
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im)
    # white flash moments
    for fa in [wt(7,4),wt(11,11)]:
        if fa<=t<fa+0.25: d.rectangle((0,0,W,H),fill=(235,230,255,int(120*(1-(t-fa)/0.25))))
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); pw=int(W*t/TOTAL)
    if pw>0: d.rectangle((0,0,pw,14),fill=VIO); d.rectangle((max(0,pw-40),0,pw,14),fill=CYA)
    if t<wt(0,10)-0.04:
        sc=1.0+0.06*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,150,[('LIGHTNING ',CYA),('⚡',None)],140,13,sc)
        text_line(im,d,W/2,320,[('EVERY NIGHT','white')],140,13,sc)
    elif t<Lend(0)+0.1:
        a=wt(0,10)
        text_line(im,d,W/2,150,[('...UNTIL IT','white')],135,12,pop(t-a))
        text_line(im,d,W/2,320,[('STOPPED',RED)],160,14,pop(t-a-0.05))
    a=wt(1,2)
    if a<=t<wt(1,6)-0.04:
        box(im,d,W/2,280,'LAKE MARACAIBO',84,'white',VIO,pop(t-a),'📍')
        box(im,d,W/2,410,'VENEZUELA',62,'black',GOLD,pop(t-wt(1,5)))
    a=wt(1,6)
    if a<=t<Lend(1)+0.1:
        text_line(im,d,W/2,170,[('#1 ON EARTH ',CYA),('🌎',None)],140,13,pop(t-a))
        box(im,d,W/2,400,'FOR LIGHTNING',72,'white',NAVY,pop(t-a-0.08),'⚡')
    a=wt(2,5)
    if a<=t<wt(2,13)-0.04:
        v=counter_text(t,a,0.6,0,300)
        text_line(im,d,W/2,160,[(f'{v:.0f}',GOLD)],210,15,pop(t-a))
        box(im,d,W/2,470,'NIGHTS A YEAR',72,'white',VIO,pop(t-a-0.08),'🌩️')
    a=wt(2,13)
    if a<=t<Lend(2)+0.1:
        v=counter_text(t,a,0.4,0,9)
        text_line(im,d,W/2,160,[(f'{v:.0f} HOURS ',GOLD),('⏱️',None)],170,14,pop(t-a))
        box(im,d,W/2,430,'EVERY NIGHT',72,'white',VIO,pop(t-a-0.08))
    a=wt(3,1)
    if a<=t<Lend(3)+0.12:
        v=counter_text(t,a,0.7,0,250)
        text_line(im,d,W/2,150,[(f'~{v:.0f} ',GOLD),('⚡',None)],200,15,pop(t-a))
        box(im,d,W/2,440,'FLASHES PER KM² / YEAR',62,'white',NAVY,pop(t-wt(3,4)))
        if t>=wt(3,8)-0.04: box(im,d,W/2,570,'WORLD RECORD',70,'black',GOLD,pop(t-wt(3,8)+0.04),'🏆')
    a=wt(4,2)
    if a<=t<wt(4,9)-0.04: box(im,d,W/2,300,'WARM CARIBBEAN AIR',72,'black',ORG,pop(t-a),'🌴')
    a=wt(4,9)
    if a<=t<Lend(4)+0.12: box(im,d,W/2,300,'TRAPPED BY MOUNTAINS',70,'white',NAVY,pop(t-a),'⛰️')
    a=wt(5,2)
    if a<=t<wt(5,9)-0.04: box(im,d,W/2,300,'+ COLD ANDES WIND',74,'black',CYA,pop(t-a),'🥶')
    a=wt(5,9)
    if a<=t<Lend(5)+0.12:
        text_line(im,d,W/2,150,[('= MONSTER ',VIO),('⛈️',None)],150,14,pop(t-a))
        text_line(im,d,W/2,320,[('STORMS','white')],150,14,pop(t-a-0.06))
    a=wt(6,3)
    if a<=t<wt(6,7)-0.04: box(im,d,W/2,300,'SAILORS STEERED BY IT',68,'white',VIO,pop(t-a),'⛵')
    a=wt(6,11)
    if a<=t<Lend(6)+0.12:
        box(im,d,W/2,260,'"THE LIGHTHOUSE',78,'black',GOLD,pop(t-a))
        box(im,d,W/2,390,'OF MARACAIBO"',78,'black',GOLD,pop(t-a-0.06),'🗼')
    a=wt(7,1)
    if a<=t<wt(7,8)-0.04: text_line(im,d,W/2,160,[('1823',PAPER)],230,16,pop(t-a))
    a=wt(7,8)
    if a<=t<Lend(7)+0.12:
        box(im,d,W/2,280,'SPANISH FLEET',84,'white',RED,pop(t-a),'🚢')
        box(im,d,W/2,410,'EXPOSED AT NIGHT',66,'white',NAVY,pop(t-a-0.08),'👀')
    a=L(8)
    if a<=t<Lend(8)+0.25: box(im,d,W/2,330,'THE CRAZY PART',100,'black',CYA,pop(t-a),'🤯')
    a=wt(9,2)
    if a<=t<wt(9,8)-0.04: text_line(im,d,W/2,160,[('2010',GOLD)],230,16,pop(t-a))
    a=wt(9,8)
    if a<=t<L(10)+0.05: text_line(im,d,W/2,200,[('IT STOPPED',RED)],170,15,pop(t-a))
    a=L(10)
    if a<=t<wt(10,4)-0.04:
        v=counter_text(t,a,0.5,250,0)
        text_line(im,d,W/2,160,[(f'{v:.0f} FLASHES',RED)],150,14,1.0)
    a=wt(10,4)
    if a<=t<Lend(10)+0.1: box(im,d,W/2,300,'FOR MONTHS',96,'white',NAVY,pop(t-a),'📅')
    a=wt(11,3)
    if a<=t<wt(11,7)-0.04: box(im,d,W/2,300,'EL NIÑO DROUGHT',82,'black',ORG,pop(t-a),'☀️')
    a=wt(11,9)
    if a<=t<Lend(11)+0.12:
        box(im,d,W/2,260,'APRIL:',80,'white',NAVY,pop(t-a))
        if t>=wt(11,11)-0.04: text_line(im,d,W/2,330,[("IT'S BACK ",CYA),('⚡',None)],150,14,pop(t-wt(11,11)+0.04))
    a=L(12)
    if a<=t<L(13)-0.05:
        box(im,d,W/2,250,'WOULD YOU SLEEP',78,'white',NAVY,pop(t-a))
        box(im,d,W/2,380,'UNDER THIS SKY?',78,'white',NAVY,pop(t-a-0.1))
        if t>=wt(12,9)-0.05:
            box(im,d,W/2-235,540,'YES',80,'black',CYA,pop(t-wt(12,9)+0.05),'⚡')
            box(im,d,W/2+235,540,'NO WAY',80,'white',RED,pop(t-wt(12,9)-0.1),'😱')
    a=L(13)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,330,'1 CRAZY TRUE STORY',84,'white',VIO,sc)
        box(im,d,W/2,460,'EVERY DAY',84,'white',VIO,sc,'👉')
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
                w=words[k]; s_=cap_text(w[0])
                key=re.sub(r'[^a-zñ0-9\-]','',w[0].lower()) in KEY
                items0.append((s_,w[1],w[2],key))
            f=F(base); tot=sum(d.textlength(x[0],font=f) for x in items0)+d.textlength(' ',font=f)*(len(items0)-1)
            sz=base if tot<W-160 else base*(W-160)/tot
            y=1470; items=[]
            for s_,ta,tb,key in items0:
                on=ta-0.03<=t<tb+0.05
                ff=F(sz*(1.14 if on else 1.0)*cs)
                items.append((s_,ff,('white' if on else (CYA if key else '#FFFFFF')),on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill=VIO,outline='black',width=5)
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
