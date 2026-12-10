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
KEY={'lake','stone','animals','flamingos','babies','natron','tanzania','salty','sixty','celsius','alkaline','ink','seconds','die','salts','mummies','viral','real','posed','crazy','three','four','hatch','islands','moat','predators','chicks','leathery','legs','kills','bodyguard','toe','below','follow'}
def cap_text(w): return re.sub(r"[^A-Za-z0-9'\-?!,.]",'',w).upper()
chunks=[];cur=[]
for k,w in enumerate(words):
    cur.append(k)
    endp=re.search(r'[,.?!]$',w[0]); last=(k==len(words)-1) or words[k+1][3]!=w[3]
    if len(cur)>=3 or endp or last or (len(cur)==2 and len(w[0])+len(words[cur[0]][0])>13):
        chunks.append(cur); cur=[]
def counter_text(t,a,dur,v0,v1):
    p=ease((t-a)/dur); return v0+(v1-v0)*p
PNK='#FF4FA3'; MAR=(78,10,38,232); SUN='#FFD23F'; SALT='#FFF1E6'
import numpy as np
SH=T['shots']
def barcode(d,cx,cy,w,h,sc):
    if sc<=0.05: return
    w*=sc; h*=sc; x0=cx-w/2-24; d.rounded_rectangle((x0,cy-h/2-20,cx+w/2+24,cy+h/2+20),radius=18,fill='white',outline='black',width=5)
    rs=np.random.default_rng(3); x=cx-w/2
    while x<cx+w/2:
        bw=rs.choice([4,6,10,14])*sc; d.rectangle((x,cy-h/2,min(x+bw,cx+w/2),cy+h/2),fill='black'); x+=bw+rs.choice([5,8,12])*sc
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im)
    for fa,amt in [(wt(0,5),140),(L(5),150),(wt(9,5),110)]:
        if fa<=t<fa+0.22: d.rectangle((0,0,W,H),fill=(255,245,250,int(amt*(1-(t-fa)/0.22))))
    d.rectangle((0,0,W,14),fill=(0,0,0,120)); pw=int(W*t/TOTAL)
    if pw>0: d.rectangle((0,0,pw,14),fill=PNK); d.rectangle((max(0,pw-40),0,pw,14),fill='white')
    if t<wt(0,6)-0.04:
        sc=1.0+0.06*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,130,[('THIS LAKE TURNS','white')],120,12,sc)
        text_line(im,d,W/2,280,[('ANIMALS',PNK)],150,14,sc)
        if t>=wt(0,4)-0.05: text_line(im,d,W/2,460,[('INTO STONE ',SUN),('🗿',None)],150,14,pop(t-wt(0,4)+0.05))
    elif t<Lend(0)+0.1:
        a=wt(0,6)
        text_line(im,d,W/2,140,[('SO WHY DO','white')],120,12,pop(t-a))
        text_line(im,d,W/2,290,[('FLAMINGOS ',PNK),('🦩',None)],150,14,pop(t-wt(0,9)+0.05))
        if t>=wt(0,10)-0.05: box(im,d,W/2,600,'RAISE BABIES HERE?',78,'black',SUN,pop(t-wt(0,10)+0.05))
    a=L(1)
    if a<=t<wt(1,6)-0.04: box(im,d,W/2,300,'LAKE NATRON, TANZANIA',74,'white',MAR,pop(t-a),'📍')
    a=wt(1,6)
    if a<=t<wt(1,10)-0.04:
        box(im,d,W/2,260,'SHALLOW',90,'white',MAR,pop(t-a))
        box(im,d,W/2,400,'SALTY',90,'black',SALT,pop(t-wt(1,7)),'🧂')
    a=wt(1,10)
    if a<=t<Lend(1)+0.12:
        if t<wt(1,13)-0.05: text_line(im,d,W/2,150,[('THE WATER ','white'),('🔥',None)],150,14,pop(t-a))
        else:
            b=wt(1,13)-0.05; v=counter_text(t,b,0.45,30,60)
            text_line(im,d,W/2,140,[(f'~{v:.0f}°C',SUN)],210,16,pop(t-b))
            box(im,d,W/2,540,'(~140°F) WATER',66,'white',MAR,pop(t-b-0.08),'🔥')
    a=L(2)
    if a<=t<wt(2,7)-0.04: box(im,d,W/2,300,'SUPER ALKALINE',90,'black',SUN,pop(t-a),'🧪')
    a=wt(2,7)
    if a<=t<Lend(2)+0.12:
        box(im,d,W/2,250,'STRIPS INK OFF',84,'white',MAR,pop(t-a))
        box(im,d,W/2,390,'IN SECONDS',84,'black',SUN,pop(t-wt(2,14)),'⏱')
    a=wt(3,0)
    if a<=t<wt(3,7)-0.04:
        box(im,d,W/2,300,'FALL IN = DEAD',96,'white',MAR,pop(t-wt(3,4)+0.05),'☠️')
    a=wt(3,7)
    if a<=t<Lend(3)+0.12:
        box(im,d,W/2,250,'PRESERVED LIKE',80,'white',MAR,pop(t-a))
        text_line(im,d,W/2,330,[('MUMMIES',SUN)],160,15,pop(t-wt(3,13)))
    a=L(4)
    if a<=t<wt(4,5)-0.04: box(im,d,W/2,300,'"STONE ANIMAL" PHOTOS',72,'white',MAR,pop(t-a),'📸')
    a=wt(4,5)
    if a<=t<Lend(4)+0.12:
        box(im,d,W/2,250,'REAL BODIES',90,'white',MAR,pop(t-a))
        if t>=wt(4,7)-0.05: box(im,d,W/2,410,'POSED BY HAND',84,'black',SUN,pop(t-wt(4,7)+0.05),'✋')
    a=L(5)
    if a<=t<Lend(5)+0.25: box(im,d,W/2,330,'THE CRAZY PART',100,'white',PNK,pop(t-a),'🤯')
    a=wt(6,0)
    if a<=t<wt(6,9)-0.04:
        text_line(im,d,W/2,130,[('3 OUT OF 4',SUN)],190,16,pop(t-wt(6,1)+0.05))
        box(im,d,W/2,430,'LESSER FLAMINGOS',76,'white',MAR,pop(t-wt(6,5)+0.05),'🦩')
    a=wt(6,9)
    if a<=t<Lend(6)+0.12:
        text_line(im,d,W/2,150,[('BORN HERE',PNK)],170,15,pop(t-a))
        if t>=wt(6,13)-0.05: box(im,d,W/2,430,'ON ISLANDS IN THE LAKE',68,'black',SALT,pop(t-wt(6,13)+0.05),'🏝')
    a=L(7)
    if a<=t<wt(7,4)-0.04: box(im,d,W/2,300,'A TOXIC MOAT',100,'black',SUN,pop(t-wt(7,3)+0.1),'🏰')
    a=wt(7,4)
    if a<=t<Lend(7)+0.12:
        text_line(im,d,W/2,150,[('PREDATORS ',"white"),('🚫',None)],150,14,pop(t-a))
        if t>=wt(7,9)-0.05: box(im,d,W/2,430,"CAN'T REACH THE CHICKS",66,'white',MAR,pop(t-wt(7,9)+0.05))
    a=wt(8,3)
    if a<=t<Lend(8)+0.12:
        box(im,d,W/2,260,'TOUGH, LEATHERY',84,'white',MAR,pop(t-a))
        box(im,d,W/2,400,'LEG SKIN',84,'black',SUN,pop(t-wt(8,5)),'🦵')
    a=wt(9,0)
    if a<=t<wt(9,5)-0.04: box(im,d,W/2,300,'THE LAKE THAT KILLS',84,'white',MAR,pop(t-wt(9,2)+0.05),'☠️')
    a=wt(9,5)
    if a<=t<Lend(9)+0.12:
        text_line(im,d,W/2,140,[('= THEIR',"white")],130,13,pop(t-a))
        text_line(im,d,W/2,290,[('BODYGUARD ',PNK),('🛡',None)],160,15,pop(t-wt(9,8)+0.05))
    a=L(10)
    if a<=t<L(11)-0.05:
        box(im,d,W/2,260,'WOULD YOU DIP',84,'white',MAR,pop(t-a))
        box(im,d,W/2,390,'A TOE IN?',84,'white',MAR,pop(t-a-0.1))
        if t>=wt(10,6)-0.05:
            box(im,d,W/2-235,550,'YES',80,'black',SUN,pop(t-wt(10,6)+0.05),'🦩')
            box(im,d,W/2+235,550,'NO WAY',80,'white',PNK,pop(t-wt(10,6)-0.1),'😱')
    a=L(11)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,330,'1 CRAZY TRUE STORY',84,'white',PNK,sc)
        box(im,d,W/2,460,'EVERY DAY',84,'white',PNK,sc,'👉')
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
                items.append((s_,ff,('black' if on else (PNK if key else '#FFFFFF')),on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill=SUN,outline='black',width=5)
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
