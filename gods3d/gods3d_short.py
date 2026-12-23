# Composer for 3D Shorts: clips (g3/clipsNN) + two caption layers + audio. usage: python3 gods3d_short.py <clipdir> <out.mp4>
# needs timing.json (tts.py), shots.json [[t0,t1,scene,scene_t0],...], KEY words coloured
import json,sys,subprocess,glob,re,math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
CD,OUT=sys.argv[1:3];W,H,FPS=1080,1920,30
TM=json.load(open('timing.json'));L=TM['lines'];S=json.load(open('shots.json'));TOTAL=S[-1][1];N=round(TOTAL*FPS)
MP="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def F(s,w):
    f=ImageFont.truetype(MP,s);f.set_variation_by_axes([w]);return f
BIG=F(90,900);SUB=F(38,600)
words=[]
for li,l in enumerate(L):
    ws=l['text'].split();wt=[len(re.sub(r'\W','',w))+2+(5 if w[-1] in'.?!' else 2.5 if w[-1] in',:' else 0) for w in ws];T=sum(wt);t=l['start'];d=l['end']-l['start']
    for w,x in zip(ws,wt): words.append([t,t+d*x/T,w,li]);t+=d*x/T
# big chunks: 2-3 words, break at punctuation
SMALL={'a','an','the','to','of','in','on','and','is','he','his','him','it','at','was','for','so','up','but','you','your','my','i'}
big=[];cur=[]
for k,w in enumerate(words):
    cur.append(w);nx=words[k+1] if k+1<len(words) else None
    core=[c for c in cur if re.sub(r'\W','',c[2]).lower() not in SMALL]
    if nx is None or nx[3]!=w[3] or w[2][-1] in'.,?!:' or len(cur)>=4 or (len(core)>=2 and len(cur)>=2) or (len(cur)==3 and len(core)>=1 and nx[2].lower() in SMALL): big.append(cur);cur=[]
out=[]
for c in big: # merge orphan single small words backwards
    if out and len(c)==1 and out[-1][0][3]==c[0][3] and out[-1][-1][2][-1] not in '.,?!:' and len(out[-1])<=4: out[-1]+=c
    else: out.append(c)
big=out
# sentence subtitles
subs=[]
for li in range(len(L)):
    cur=[]
    for w in [w for w in words if w[3]==li]:
        cur.append(w)
        if w[2][-1] in'.?!' : subs.append(cur);cur=[]
    if cur: subs.append(cur)
def wrap(d,txt,f,mw):
    r=[];c=''
    for w in txt.split():
        if f.getlength((c+' '+w).strip())>mw and c: r.append(c);c=w
        else: c=(c+' '+w).strip()
    r=r+[c]
    if len(r)==2:
        ws=txt.split();best=min(range(1,len(ws)),key=lambda i:abs(f.getlength(' '.join(ws[:i]))-f.getlength(' '.join(ws[i:]))));r=[' '.join(ws[:best]),' '.join(ws[best:])]
    if len(r)>2 and mw>400:
        q=wrap(d,txt,f,mw-25)
        if len(q)==len(r): return q
    return r
cache={}
def bigimg(i):
    if ('b',i) in cache: return cache[('b',i)]
    txt=re.sub(r'[.,?!:]','',' '.join(w[2] for w in big[i])).upper();f=BIG;ls=wrap(None,txt,f,930);lh=98
    im=Image.new('RGBA',(W,lh*len(ls)+60));m=Image.new('L',im.size);md=ImageDraw.Draw(m);o=ImageDraw.Draw(im)
    for k,x in enumerate(ls):
        o.text((W/2+4,30+lh*k+lh/2+7),x,font=f,fill=(0,0,0,190),anchor='mm',stroke_width=13,stroke_fill=(0,0,0,190))
    for k,x in enumerate(ls):
        o.text((W/2,30+lh*k+lh/2),x,font=f,fill=(30,10,0,255),anchor='mm',stroke_width=11,stroke_fill=(30,10,0,255));md.text((W/2,30+lh*k+lh/2),x,font=f,fill=255,anchor='mm')
    y=np.linspace(0,1,lh)[None].repeat(len(ls),0).reshape(-1);y=np.concatenate([np.zeros(30),y,np.ones(30)])[:,None,None];g=(np.array([255,226,70])*(1-y)+np.array([255,122,16])*y).repeat(W,1).astype(np.uint8)
    im.paste(Image.fromarray(g),(0,0),m);bb=im.getbbox();im=im.crop(bb);cache[('b',i)]=im;return im
def subimg(i):
    if ('s',i) in cache: return cache[('s',i)]
    ls=wrap(None,' '.join(w[2] for w in subs[i]),SUB,800);im=Image.new('RGBA',(W,50*len(ls)+30));o=ImageDraw.Draw(im)
    for k,x in enumerate(ls): o.text((W/2,15+50*k+25),x,font=SUB,fill=(255,255,255,255),anchor='mm',stroke_width=4,stroke_fill=(0,0,0,215))
    cache[('s',i)]=im;return im
def overlay(fr,t):
    for i,s in enumerate(subs):
        e=subs[i+1][0][0] if i+1<len(subs) else TOTAL
        if s[0][0]-.05<=t<e-.05: im=subimg(i);fr.paste(im,(0,212),im);break
    for i,b in enumerate(big):
        e=big[i+1][0][0] if i+1<len(big) else min(TOTAL,b[-1][1]+1.2)
        if b[0][0]-.03<=t<e-.03:
            im=bigimg(i);a=t-b[0][0]+.03;z=1+.16*max(0,1-a/.09)*(1) if a>=0 else 1
            if z!=1: im=im.resize((int(im.width*z),int(im.height*z)),Image.BILINEAR)
            fr.paste(im,((W-im.width)//2,(1520 if [x for x in S if x[0]<=t][-1][2] in('atlas_wide','mirror','bath','ant') else 1285)-im.height//2),im);break
def cuts():
    h=[[0.05,'boom']]
    IM={'strike':.45,'petrify':.45,'perseus':.4,'curse':.75,'smite':.55,'duel':.8,'prison':.45,'hector':.85,'arrow_heel':.7,'paris':1.05,'bury':.85}  # impact offsets (s into the scene)
    for i,s in enumerate(S):
        if i and i%2==0:h.append([s[0],'whoosh'])
        if s[2]=='bath' and i and S[i-1][2]=='bath':h+=[[s[0]+.5,'riser'],[s[0]+.55,'big']]
        if s[2] in IM and IM[s[2]]>=s[3]:h.append([s[0]+IM[s[2]]-s[3],'big' if s[2] in('smite','curse') else 'boom'])
        if s[2] in('smite','curse'):h.append([s[0]+IM[s[2]]-s[3],'riser'])
        if s[2]=='apollo_shoot':h.append([s[0]+(.55 if s[3]>=.5 else 1.45)-(s[3] if s[3]>=.5 else 0),'boom'])
    h.append([S[-1][0],'boom']);json.dump(h,open('cuts.json','w'))
if __name__=='__main__':
    fs=sorted(f for f in glob.glob(CD+'/[0-9]*.mp4') if '.tmp' not in f);assert len(fs)==len(S),len(fs)
    still=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
    if still:
        for t in still:
            k=[i for i,s in enumerate(S) if s[0]<=t][-1];b=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t-S[k][0]),'-i',fs[k],'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            fr=Image.frombytes('RGB',(W,H),b);overlay(fr,t);fr.save(f'{OUT}_{t:05.2f}.jpg',quality=88)
        sys.exit()
    cuts();subprocess.run(['python3','gods_audio.py'],check=True)
    open('list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs))
    r=subprocess.Popen(['ffmpeg','-loglevel','error','-f','concat','-safe','0','-i','list.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    w=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    n=0
    while True:
        b=r.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        fr=Image.frombytes('RGB',(W,H),b);t=n/FPS;overlay(fr,t);k=[i for i,s in enumerate(S) if round(s[0]*30)<=n][-1];a=n-round(S[k][0]*30)
        if k and a<3: fr=Image.blend(fr,Image.new('RGB',(W,H),(255,235,200)),.28*(1-a/3)) # impact flash on cut
        w.stdin.write(fr.tobytes());n+=1
    w.stdin.close();w.wait();print('frames',n,'of',N)
