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
KEY={'lake','seventeen','months','volcano','deleted','ninety','minutes.','minutes,','kilauea','wild.','lava','biggest','boiled','five','hours.','warm-up.','pit.','caved','water','first','two','hundred','fifty','steaming','crazy','cracks','ripped','steam','monster','gone.','replaced','delete.','make.','follow','lake.','lake,','crater','below.'}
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
DARK=(12,10,10,225)
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    # progress bar (lava gradient)
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); pw=int(W*t/TOTAL)
    if pw>0: d.rectangle((0,0,pw,14),fill=ORG); d.rectangle((max(0,pw-40),0,pw,14),fill=YEL)
    # HOOK
    if t<Lend(0)+0.1:
        s=1.0+0.06*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,230,[('THIS LAKE VANISHED','white')],128,12,s)
        text_line(im,d,W/2,400,[('IN 90 MINUTES ',ORG),('🌋',None)],150,13,s)
    # location
    a=wt(1,3)
    if a<=t<Lend(1)+0.1: box(im,d,W/2,380,'KILAUEA, HAWAII',76,'white',DARK,pop(t-a),'📍')
    # Green lake + 5 hours
    a=wt(3,2)
    if a<=t<wt(3,7)-0.04: box(im,d,W/2,380,'GREEN LAKE',80,'black',TEAL,pop(t-a),'💧')
    a=wt(3,7)
    if a<=t<Lend(3)+0.15:
        v=counter_text(t,wt(3,11),0.6,0,5)
        text_line(im,d,W/2,280,[('⏱️',None),(f' {v:.0f} HOURS' if t>=wt(3,11) else ' BOILING...',ORG)],150,12,pop(t-a))
    # warm-up
    a=wt(4,3)
    if a<=t<Lend(4)+0.1: box(im,d,W/2,400,'JUST THE WARM-UP',84,'black',YEL,pop(t-a),'🔥')
    # 2019
    a=wt(5,6)
    if a<=t<Lend(5)+0.1: box(im,d,W/2,380,'2019: WATER APPEARS',78,'black',TEAL,pop(t-a),'💧')
    a=L(6)
    if a<=t<Lend(6)+0.1:
        text_line(im,d,W/2,280,[('FIRST LAKE IN','white')],100,10,pop(t-a))
        text_line(im,d,W/2,420,[('200+ YEARS',TEAL)],150,12,pop(t-a-0.1))
    # 17 months / 50 m
    a=wt(7,3)
    if a<=t<Lend(7)+0.1:
        m=counter_text(t,a,0.6,0,17)
        text_line(im,d,W/2,260,[(f'{m:.0f} MONTHS',TEAL)],140,12,pop(t-a))
        if t>=wt(7,7)-0.04:
            dp=counter_text(t,wt(7,7),0.5,0,50)
            text_line(im,d,W/2,430,[(f'~{dp:.0f} M DEEP','white')],110,11,pop(t-wt(7,7)+0.04))
    # re-hook
    a=L(8)
    if a<=t<Lend(8)+0.15: box(im,d,W/2,420,'THE CRAZY PART',100,'black',ORG,pop(t-a),'🤯')
    # date
    a=L(9)
    if a<=t<wt(9,7)-0.04:
        box(im,d,W/2,330,'DEC 20, 2020',90,'white',DARK,pop(t-a),'📅')
        if t>=wt(9,3)-0.04: box(im,d,W/2,480,'9:30 PM',90,'black',ORG,pop(t-wt(9,3)+0.04),'🌙')
    # 90-min timer
    a=wt(12,3)
    if a<=t<wt(12,10)-0.04:
        mm=counter_text(t,a,1.3,0,90)
        text_line(im,d,W/2,280,[('⏱️',None),(f' {mm:.0f} MIN',ORG)],170,13,pop(t-a))
        if t>=wt(12,5)-0.04: box(im,d,W/2,610,'LAKE: GONE',96,'white',RED,pop(t-wt(12,5)+0.04),'💨')
    a=wt(12,10)
    if a<=t<Lend(12)+0.1: box(im,d,W/2,400,'NOW: A LAVA LAKE',90,'black',ORG,pop(t-a),'🌋')
    # 17 months vs 90 minutes
    a=L(13)
    if a<=t<Lend(13)+0.1:
        box(im,d,W/2,330,'17 MONTHS TO MAKE',86,'black',TEAL,pop(t-a))
        if t>=wt(13,4)-0.04: box(im,d,W/2,490,'90 MIN TO DELETE',86,'white',RED,pop(t-wt(13,4)+0.04))
    # question
    a=L(14)
    if a<=t<L(15)-0.05:
        box(im,d,W/2,300,'WHICH WOULD YOU SEE?',72,'white',DARK,pop(t-a))
        box(im,d,W/2,440,'STEAMING LAKE',80,'black',TEAL,pop(t-a-0.15),'💨')
        if t>=wt(14,3)-0.05: box(im,d,W/2,580,'LAVA LAKE',80,'black',ORG,pop(t-wt(14,3)+0.05),'🌋')
    # CTA
    a=L(15)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,380,'1 CRAZY TRUE STORY',84,'white',RED,sc)
        box(im,d,W/2,510,'EVERY DAY',84,'white',RED,sc,'👉')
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
            y=1240; items=[]
            for s_,ta,tb,key in items0:
                on=ta-0.03<=t<tb+0.05
                ff=F(sz*(1.14 if on else 1.0)*cs)
                items.append((s_,ff,ORG if key else '#FFFFFF',on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill=(10,10,10,230),outline=ORG,width=6)
                d.text((x,y+sz*cs*0.55),s_,font=ff,fill=col,stroke_width=11,stroke_fill='black',anchor='lm')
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
