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
KEY={'biggest','rainforest','desert','desert.','amazon','amazons','soil','poor','rain','floods','nutrients','fertilizer','ocean','winds','hundred','eighty','million','tons','sahara','dust','atlantic','twenty','eight','truckloads','phosphorus','refills','jungle','crazy','chad','dustiest','thousands','giant','lake','caspian','dried','fossils','algae','diatoms','greenest','fertilized','dead','below','follow','story','secretly'}
def cap_text(w): return re.sub(r"[^A-Za-z0-9'\-?!,.]",'',w).upper()
chunks=[];cur=[]
for k,w in enumerate(words):
    cur.append(k)
    endp=re.search(r'[,.?!:]$',w[0]); last=(k==len(words)-1) or words[k+1][3]!=w[3]
    if len(cur)>=3 or endp or last or (len(cur)==2 and len(w[0])+len(words[cur[0]][0])>13):
        chunks.append(cur); cur=[]
GOLD='#FFC23D'; GRN='#2BD96B'; SAND='#F0D29A'; DGRN=(16,64,38,235); RUST='#D9572B'
import numpy as np
def counter_text(t,a,dur,v0,v1):
    p=ease((t-a)/dur); return v0+(v1-v0)*p
def fmt(v): return f"{int(round(v)):,}"
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im)
    for fa,amt in [(wt(0,7),110),(wt(7,2),150),(wt(10,10),150)]:
        if fa<=t<fa+0.22: d.rectangle((0,0,W,H),fill=(255,236,200,int(amt*(1-(t-fa)/0.22))))
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); pw=int(W*t/TOTAL)
    if pw>0: d.rectangle((0,0,pw,14),fill=GOLD); d.rectangle((max(0,pw-40),0,pw,14),fill=GRN)
    if t<Lend(0)+0.08:
        sc=1.0+0.05*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,120,[('THE AMAZON ','white'),('🌳',None)],130,13,sc)
        text_line(im,d,W/2,280,[('IS FED BY',GOLD)],120,12,sc)
        box(im,d,W/2,555,'A DESERT',110,'black',SAND,sc*(1.08 if wt(0,10)-0.05<=t<wt(0,10)+0.25 else 1.0),'🏜️')
    a=L(1)
    if a<=t<Lend(1)+0.1:
        if t<wt(1,6)-0.04:
            box(im,d,W/2,280,'POOR SOIL',96,'white',DGRN,pop(t-wt(1,2)+0.05),'🪨')
        else:
            text_line(im,d,W/2,140,[('RAIN + FLOODS ','white'),('🌧️',None)],120,12,pop(t-wt(1,6)+0.05))
            if t>=wt(1,11)-0.05: box(im,d,W/2,430,'WASH NUTRIENTS AWAY',72,'black',SAND,pop(t-wt(1,11)+0.05))
    a=L(2)
    if a<=t<wt(2,7)-0.04: box(im,d,W/2,300,"WHERE'S THE FERTILIZER?",72,'white',DGRN,pop(t-a),'🤔')
    a=wt(2,7)
    if a<=t<Lend(2)+0.08: box(im,d,W/2,300,'ACROSS THE OCEAN',90,'black',SAND,pop(t-a),'🌊')
    a=L(3)
    if a<=t<Lend(3)+0.08:
        if t>=wt(3,4)-0.05:
            v=counter_text(t,wt(3,5),1.1,0,180)
            text_line(im,d,W/2,110,[('~'+fmt(v)+' MILLION',GOLD)],140,14,pop(t-wt(3,4)+0.05))
            box(im,d,W/2,400,'TONS OF SAHARA DUST',74,'black',SAND,pop(t-wt(3,9)+0.05),'🏜️')
        else: box(im,d,W/2,300,'EVERY YEAR',96,'white',DGRN,pop(t-a),'💨')
    a=L(4)
    if a<=t<wt(4,6)-0.04: box(im,d,W/2,300,'ACROSS THE ATLANTIC',84,'white',DGRN,pop(t-wt(4,1)+0.05),'🌍')
    a=wt(4,6)
    if a<=t<Lend(4)+0.08:
        v=counter_text(t,wt(4,7),0.8,0,28)
        text_line(im,d,W/2,110,[('~'+fmt(v)+' MILLION TONS',GOLD)],120,13,pop(t-a))
        if t>=wt(4,11)-0.05: box(im,d,W/2,400,'LAND ON THE AMAZON',76,'black',GRN,pop(t-wt(4,11)+0.05),'🌳')
    a=L(5)
    if a<=t<Lend(5)+0.1:
        v=counter_text(t,wt(5,2),0.9,0,100000)
        text_line(im,d,W/2,110,[(fmt(v)+'+',GOLD)],190,16,pop(t-a))
        if t>=wt(5,5)-0.05: box(im,d,W/2,450,'TRUCKLOADS OF DUST',76,'black',SAND,pop(t-wt(5,5)+0.05),'🚚')
    a=L(6)
    if a<=t<wt(6,10)-0.04:
        box(im,d,W/2,260,'PHOSPHORUS',96,'black',GRN,pop(t-wt(6,3)+0.05),'🧪')
        if t>=wt(6,4)-0.05: box(im,d,W/2,410,'≈ WHAT THE RAIN WASHES OUT',60,'white',DGRN,pop(t-wt(6,4)+0.05))
    a=wt(6,10)
    if a<=t<Lend(6)+0.1:
        text_line(im,d,W/2,110,[('THE DESERT',SAND)],140,14,pop(t-a))
        box(im,d,W/2,430,'REFILLS THE JUNGLE',80,'black',GRN,pop(t-wt(6,12)+0.05),'♻️')
    a=L(7)
    if a<=t<wt(7,4)-0.04: box(im,d,W/2,330,'THE CRAZY PART',100,'black',GOLD,pop(t-wt(7,2)+0.05),'🤯')
    a=wt(7,4)
    if a<=t<Lend(7)+0.1:
        if t<wt(7,12)-0.04: box(im,d,W/2,300,'ONE SPOT',100,'white',DGRN,pop(t-wt(7,9)+0.05),'📍')
        else:
            text_line(im,d,W/2,110,[('BODÉLÉ, CHAD',GOLD)],140,14,pop(t-wt(7,12)+0.05))
            if t>=wt(7,14)-0.05: box(im,d,W/2,420,'DUSTIEST PLACE ON EARTH',66,'black',SAND,pop(t-wt(7,14)+0.05),'💨')
    a=L(8)
    if a<=t<Lend(8)+0.1:
        if t<wt(8,10)-0.04: box(im,d,W/2,300,'THOUSANDS OF YEARS AGO',70,'white',DGRN,pop(t-a),'⏳')
        else:
            text_line(im,d,W/2,110,[('A GIANT LAKE ','white'),('🌊',None)],130,13,pop(t-wt(8,10)+0.05))
            if t>=wt(8,12)-0.05: box(im,d,W/2,420,'BIGGER THAN THE CASPIAN SEA',58,'black',SAND,pop(t-wt(8,12)+0.05))
    a=L(9)
    if a<=t<Lend(9)+0.1:
        if t<wt(9,9)-0.04: box(im,d,W/2,300,'IT DRIED UP',100,'black',SAND,pop(t-wt(9,2)+0.05),'☀️')
        else:
            box(im,d,W/2,260,'FOSSILS OF TINY ALGAE',70,'white',DGRN,pop(t-wt(9,9)+0.05))
            if t>=wt(9,13)-0.05: text_line(im,d,W/2,380,[('DIATOMS ',GRN),('🔬',None)],150,15,pop(t-wt(9,13)+0.05))
    a=L(10)
    if a<=t<Lend(10)+0.15:
        if t<wt(10,6)-0.04:
            text_line(im,d,W/2,110,[('THE GREENEST PLACE','white')],110,12,pop(t-wt(10,2)+0.05))
            text_line(im,d,W/2,250,[('ON EARTH ','white'),('🌳',None)],110,12,pop(t-wt(10,4)+0.05))
        else:
            text_line(im,d,W/2,110,[('IS FED BY','white')],120,12,pop(t-wt(10,6)+0.05))
            if t>=wt(10,10)-0.05: box(im,d,W/2,400,'A DEAD LAKE',110,'black',SAND,pop(t-wt(10,10)+0.05),'💀')
    a=L(11)
    if a<=t<L(12)-0.05:
        box(im,d,W/2,260,'THE JUNGLE RUNS ON DUST?',66,'white',DGRN,pop(t-a))
        if t>=wt(11,8)-0.1:
            box(im,d,W/2-240,430,'KNEW IT',70,'black',GRN,pop(t-wt(11,8)+0.1),'✅')
            box(im,d,W/2+240,430,'NO IDEA',70,'black',GOLD,pop(t-wt(11,8)-0.05),'🤯')
    a=L(12)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,300,'1 CRAZY TRUE STORY',84,'black',GOLD,sc)
        box(im,d,W/2,430,'EVERY DAY',84,'black',GOLD,sc,'👉')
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
            cand=[x for x in items0 if x[1]-0.03<=t]
            act=cand[-1][1] if cand else None
            for s_,ta,tb,key in items0:
                on=(ta==act and t<tb+0.15)
                ff=F(sz*(1.14 if on else 1.0)*cs)
                items.append((s_,ff,('black' if on else (GOLD if key else '#FFFFFF')),on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill=GRN,outline='black',width=5)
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
