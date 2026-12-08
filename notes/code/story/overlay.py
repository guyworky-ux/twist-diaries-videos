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
YEL='#FFD400'; ICE='#3FE3FF'; RED='#FF3B3B'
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
KEY={'dies','night.','purpose.','hummingbird.','fifty','twelve','hundred','three','kill','night','crazy','shuts','down.','forty','freezing.','dead.','sunrise,','zooms','ninety-five','percent','triple','die','follow'}
def cap_text(w): return re.sub(r'[^A-Za-z0-9\'\-?!,.]','',w).upper()
def frame(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    # progress bar
    d.rectangle((0,0,W,12),fill=(0,0,0,110)); d.rectangle((0,0,int(W*t/TOTAL),12),fill=YEL)
    # HOOK (visible from frame 0)
    if t<Lend(0)+0.15:
        s=1.0+0.06*math.sin(min(t,0.5)/0.5*math.pi)
        text_line(im,d,W/2,250,[('IT NEARLY DIES','white')],150,12,s)
        text_line(im,d,W/2,430,[('EVERY NIGHT',YEL),('😳',None)],150,12,s)
    # re-hook flash
    a=L(6)
    if a<=t<a+1.5:
        sc=pop(t-a); box(im,d,W/2,430,'THE CRAZY PART',96,'black',YEL,sc,'🤯')
    # heart counter up
    a=wt(2,2)
    if a<=t<Lend(2)+0.3:
        v=int(1200*ease((t-a)/0.7)); sc=pop(t-a)*(1+0.05*math.sin(t*2*math.pi*20/1.0)*0)
        beat=1+0.08*max(0,math.cos(2*math.pi*(t-a)*3.3))**8
        text_line(im,d,W/2,330,[('❤️',None),(f' {v:,}',RED)],170,12,sc*beat)
        text_line(im,d,W/2,560,[('BEATS PER MINUTE','white')],70,8,sc)
    # heart counter down
    a=wt(7,2)
    if a<=t<min(Lend(7)+0.35,L(8)-0.02):
        p=ease((t-a)/1.2); v=int(1200-(1160)*p)
        col=RED if p<0.5 else ICE
        text_line(im,d,W/2,330,[('❤️',None),(f' {v:,}',col)],170,12,pop(t-a))
        text_line(im,d,W/2,560,[('BEATS PER MINUTE','white')],70,8,pop(t-a))
    # location tag
    a=max(L(8),[x['start'] for x in T['shots'] if x['id']=='852369'][0])
    if a<=t<wt(8,5)-0.04:
        box(im,d,W/2,380,'HIGH ANDES, PERU',70,'white',(20,30,60,220),pop(t-a),'📍')
    # temperature
    a=wt(8,5)
    if a<=t<Lend(8)+0.2:
        p=ease((t-wt(8,9))/(wt(8,11)+0.25-wt(8,9))); v=40-37*p
        col=YEL if v>25 else ICE
        text_line(im,d,W/2,300,[('🌡️',None),(f' {v:.0f}°C',col)],190,12,pop(t-a))
        if t>=wt(8,12)-0.05: text_line(im,d,W/2,560,[('BARELY ABOVE FREEZING','white')],70,8,pop(t-wt(8,12)+0.05))
    # torpor tag
    a=L(9)
    if a<=t<Lend(9)+0.1:
        box(im,d,W/2,400,'IT\'S CALLED TORPOR',80,'black',ICE,pop(t-a),'🧊')
    # warm-up tag
    a=wt(10,4)
    if a<=t<Lend(10)+0.1:
        box(im,d,W/2,400,'+1°C EVERY MINUTE',80,'black',YEL,pop(t-a),'☀️')
    # 95%
    a=wt(12,5)-0.05
    if a<=t<Lend(12)+0.2:
        sc=pop(t-a); text_line(im,d,W/2,280,[('95%',YEL)],230,14,sc)
        text_line(im,d,W/2,560,[('ENERGY SAVED','white')],80,9,sc)
    # question card
    a=L(13)
    if a<=t<L(14)-0.05:
        box(im,d,W/2,330,'WOULD YOU RATHER...',72,'white',(0,0,0,200),pop(t-a))
        box(im,d,W/2,470,'EAT 3X YOUR WEIGHT',76,'black',YEL,pop(t-a-0.25),'🍯')
        if t>=wt(13,9)-0.05: box(im,d,W/2,610,'"DIE" EVERY NIGHT',76,'black',ICE,pop(t-wt(13,9)),'💀')
    # CTA
    a=L(14)
    if t>=a-0.05:
        sc=pop(t-a); box(im,d,W/2,400,'1 CRAZY TRUE STORY',84,'white',RED,sc)
        box(im,d,W/2,530,'EVERY DAY',84,'white',RED,sc,'👉')
    # captions
    for ch in chunks:
        a=words[ch[0]][1]-0.03; b=words[ch[-1]][2]
        nxt=[c for c in chunks if words[c[0]][1]>words[ch[0]][1]]
        if nxt: b=min(max(b,words[ch[-1]][2]),words[nxt[0][0]][1]-0.03)
        if a<=t<b+0.12 and (not nxt or t<words[nxt[0][0]][1]-0.03):
            ws=[words[k] for k in ch]; base=104
            txt=[cap_text(w[0]) for w in ws]
            f=F(base); tot=sum(d.textlength(x,font=f) for x in txt)+d.textlength(' ',font=f)*(len(txt)-1)
            sz=base if tot<W-140 else base*(W-140)/tot; f=F(sz)
            tot=sum(d.textlength(x,font=f) for x in txt)+d.textlength(' ',font=f)*(len(txt)-1)
            y=1230; cs=pop(t-a) if t-a<0.22 else 1
            items=[]
            for w,s_ in zip(ws,txt):
                on=w[1]-0.03<=t<w[2]+0.05
                lw=w[0].lower()
                key=re.sub(r'[^a-z\-.,]','',lw) in KEY or re.sub(r'[^a-z\-]','',lw) in KEY
                ff=F(sz*(1.16 if on else 1.0)*cs)
                items.append((s_,ff,YEL if key else ('#FFFFFF' if on else '#E6E6E6'),on))
            sp=d.textlength(' ',font=F(sz*cs))
            tot=sum(d.textlength(s_,font=ff) for s_,ff,_,_ in items)+sp*(len(items)-1)
            x=(W-tot)/2
            for s_,ff,col,on in items:
                if on:
                    bb=d.textbbox((x,y+sz*cs*0.55),s_,font=ff,anchor='lm')
                    d.rounded_rectangle((bb[0]-14,bb[1]-12,bb[2]+14,bb[3]+12),radius=18,fill=(232,33,46,235))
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
