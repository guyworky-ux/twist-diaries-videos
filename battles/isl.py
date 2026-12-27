# COUNTRY04 (LONG, 1920x1080): "16 ISLAND COUNTRIES FIGHT FOR 100%" - a tournament, 4 groups of 4 + final, narrator (Kokoro am_michael 1.08).
# The portrait country arena (country.py) is drawn in the middle (translate OX,OY); side panels = group card (left) and stat card (right).
# Timeline is driven by the narration: every line's real duration (tts/dur.json) sets when hits, KOs and labels land.
# python3 isl.py data | still out.png <sec...> | big out.png <sec> | r <f0> <f1> part.mp4 | sfxev (prints events json)
import sys, os, json, math, subprocess, numpy as np, cairocffi as C, cv2
from country import *
import country, v
_lay=country.layout
def layout(xs,alive,gap=262): return _lay(xs,alive,gap,lo=AX+150,hi=AX+AW-150)
country.layout=layout
LW,LH=1920,1080; OX,OY=460,-430
D=json.load(open('d16.json')); DUR=json.load(open('tts/dur.json'))
def V(k,s): return D[k][s][1] if isinstance(D[k][s],list) else D[k][s]
POP={k:V(k,'pop') for k in D}; AREA={k:D[k]['area'] for k in D}
DENS={k:POP[k]/AREA[k] for k in D}; GDPPC={k:V(k,'gdp')/POP[k] for k in D}
ELEC={k:V(k,'per_capita_electricity') for k in D}; SOL={k:V(k,'solar_share_elec') for k in D}
WIND={k:V(k,'wind_share_elec') for k in D}; REN={k:V(k,'renewables_share_elec') for k in D}
def nm(x):
    return f'{x/1e6:.1f}M' if x>=1e7 else f'{x:,.0f}'
STAT={ # key: (dict, title line 1, line 2, value formatter, special, source)
 'elec':(ELEC,'ELECTRICITY','PER PERSON',lambda x:f'{x:,.0f} kWh','zap','Our World in Data / Ember, 2024-2025'),
 'gdp':(GDPPC,'MONEY','PER PERSON',lambda x:f'${x:,.0f}','money','World Bank GDP 2025 / population 2025'),
 'pop':(POP,'POPULATION','',nm,'crowd','World Bank, 2025'),
 'dens':(DENS,'PEOPLE PER','KM\u00b2',lambda x:f'{x:,.0f}','city','World Bank 2025 population / country area'),
 'wind':(WIND,'ELECTRICITY','FROM WIND',lambda x:f'{x:.1f}%','gust','Our World in Data / Ember, 2025'),
 'sol':(SOL,'ELECTRICITY','FROM SOLAR',lambda x:f'{x:.1f}%','sun','Our World in Data / Ember, 2024-2025'),
 'ren':(REN,'ELECTRICITY FROM','RENEWABLES',lambda x:f'{x:.1f}%','green','Our World in Data / Ember, 2025'),
}
F={}
def add(k,a3,name,col,box=200,keep=.02,**kw): F[k]=dict(load(a3,keep=keep,box=box),name=name,col=col,**kw)
add('JPN','JPN','JAPAN',(.92,.16,.26),box=235); add('IDN','IDN','INDONESIA',(1,.55,.15),box=235); add('PHL','PHL','PHILIPPINES',(.22,.42,.95),box=215)
add('SGP','SGP','SINGAPORE',(1,.55,.68),box=190)
add('GBR','GBR','UK',(.2,.35,.85),box=230); add('IRL','IRL','IRELAND',(.15,.72,.38),box=200); add('ISL','ISL','ICELAND',(.5,.76,1),box=210); add('MLT','MLT','MALTA',(.88,.16,.22),box=190)
add('NZL','NZL','NEW ZEALAND',(.62,.66,.78),box=240); add('MDG','MDG','MADAGASCAR',(.2,.7,.36),box=240); add('LKA','LKA','SRI LANKA',(1,.72,.12),box=215); add('MUS','MUS','MAURITIUS',(.28,.56,1),box=200)
add('CUB','CUB','CUBA',(.25,.45,.95),box=230); add('JAM','JAM','JAMAICA',(1,.86,.15),box=215); add('TTO','TTO','TRINIDAD & T.',(.86,.16,.22),box=200,keep=.05); add('CYP','CYP','CYPRUS',(.96,.6,.2),box=215)
ALL=list(F)
GROUPS=[('GROUP A',['JPN','IDN','PHL','SGP'],['elec','gdp','pop'],'a'),
        ('GROUP B',['GBR','IRL','ISL','MLT'],['dens','wind','gdp'],'b'),
        ('GROUP C',['NZL','MDG','LKA','MUS'],['sol','elec','dens'],'c'),
        ('GROUP D',['CUB','JAM','TTO','CYP'],['elec','pop','sol'],'d'),
        ('FINAL',['JPN','IRL','MUS','CYP'],['dens','sol','ren'],'f')]
# where the KO lands inside the "k" line (seconds from its start; negative = from its end), set from the words
WORDS=json.load(open('tts/words.json'))
KOW={'a1k':('out',0),'a2k':('knocked',0),'a3k':('Japan',1),'b1k':('out',0),'b2k':('knocked',0),'b3k':('Ireland',1),'c1k':('out',0),'c2k':('out',0),
     'c3k':('Mauritius',1),'d1k':('out',0),'d2k':('out',0),'d3k':('Cypress',1),'f1k':('out',0),'f2k':('out',0),'f3k':('knocked',0)}
def koat(k):
    w,n=KOW[k]; hits_=[a for a,b in WORDS[k] if b.strip('.,!?').lower()==w.lower()]; return hits_[n]-.08
def share(d,alive,who): s=sum(d[k] for k in alive); return [100*d[k]/s if k in alive else 0 for k in who]
# ---------------- timeline
SEG=[]; AUD=[]; SFX=[]   # SEG: (t0,t1,kind,info)  AUD: (t,key)  SFX: (t,kind,arg)
t=0.0
def say(key,at): AUD.append((at,key)); return at+DUR[key]
# cold open + intro
i0=t; t=say('i0',t+.5)+.25; t=say('i1',t)+.25; t=say('i2',t)+.6; SEG.append((i0,t,'intro',None))
BAT=[]
for gname,who,stats,p in GROUPS:
    g0=t; ev=[]; gone={}; lab=[]; EQ=[25]*4; alive=list(who); cur=EQ
    u=say(p+'0',t+1.0)+.35                       # group card while the intro line plays
    # two light opening hits at equal shares so the arena is never still
    for j,(a,b) in enumerate([(who[0],who[1]),(who[3],who[2])]): ev.append(((g0+1.2+j*1.3-g0)/B,a,b,'p',EQ,.7))
    rounds=[]
    for r,sk in enumerate(stats):
        d,_,_,fmt,spec,src=STAT[sk]; tgt=share(d,alive,who); rs=u
        ka=p+str(r+1); kk=ka+'k'
        e1=say(ka,rs+.35); k0=e1+.3; e2=say(kk,k0)
        tko=k0+koat(kk)
        weak=min(alive,key=lambda k:d[k]); lead=max(alive,key=lambda k:d[k])
        n=int(cl(round((tko-.9-(rs+.5))/1.7),5,11)); srt=sorted(alive,key=lambda k:-d[k])
        pairs=[]
        for i in range(n):
            a=srt[i%(len(srt)-1)]; vv=weak if i%2==0 or len(srt)<3 else srt[-2] if srt[-2]!=a else weak
            if a==vv: vv=srt[-1] if a!=srt[-1] else srt[0]
            pairs.append((a,vv))
        hb0,hb1=(rs+.6-g0)/B,(tko-.85-g0)/B
        ev+=hits(hb0,hb1,pairs,cur,tgt,'pkpupbpk' if r%2 else 'ppkpupkp')
        alive2=[k for k in alive if k!=weak]
        new=share(d,alive2,who) if len(alive2)>1 else [100 if k==alive2[0] else 0 for k in who]
        ev.append(((tko-g0)/B,lead,weak,'k' if r%2==0 else 'u',new,1.9 if len(alive2)>1 else 2.2))
        gone[weak]=(tko-g0)/B
        rounds.append(dict(r=r,sk=sk,t0=rs,tko=tko,weak=weak,lead=lead,alive=list(alive),vals={k:fmt(d[k]) for k in alive},spec=spec,end=e2))
        SFX.append((tko,'ko',weak))
        alive=alive2; cur=new; u=max(e2,tko+1.6)+.7
    win=alive[0]; u=u+1.2
    BAT.append(dict(name=gname,who=who,ev=ev,gone=gone,rounds=rounds,win=win,t0=g0,t1=u))
    SEG.append((g0,u,'battle',len(BAT)-1)); t=u
    if p!='f':
        r0=t; t=say('x'+str(len(BAT)),t+.4)+.8
        if p=='d': tp=t; t=say('p0',t+.2)+1.2; SEG.append((r0,t,'recap',(len(BAT),tp)))
        else: SEG.append((r0,t,'recap',(len(BAT),None)))
o0=t; t=say('w0',t+.6)+.4; tw1=t; t=say('w1',t)+.4; tw2=t; t=say('w2',t)+2.2; SEG.append((o0,t,'outro',(tw1,tw2)))
END=t
for b in BAT:
    for e in b['ev']: SFX.append((b['t0']+e[0]*B,'hit',(e[3],e[5] if len(e)>5 else .8)))
# ---------------- drawing helpers
def lbg(c,T,k):
    g=C.LinearGradient(0,0,0,LH); g.add_color_stop_rgb(0,*mix(k,(0,0,0),.35)); g.add_color_stop_rgb(.55,*k); g.add_color_stop_rgb(1,*mix(k,(0,0,0),.65)); c.set_source(g); c.paint()
    p=.5+.5*math.exp(-((T/B)%1)*4); c.save(); c.translate(960,560); c.rotate(T*.08)
    for i in range(16):
        a=i*2*math.pi/16; c.move_to(0,0); c.arc(0,0,1500,a,a+.2); c.close_path(); rgb(c,(1,1,1),.02+.02*p); c.fill()
    c.restore()
def miniflag(c,k,x,y,w=64,h=48,a=1):
    su=country.flagpat(F[k]['iso']); c.save(); rr(c,x,y,w,h,8); c.clip(); c.translate(x,y); c.scale(w/480,h/360); c.set_source_surface(su,0,0); c.paint_with_alpha(a); c.restore()
    rr(c,x,y,w,h,8); rgb(c,INK,a); c.set_line_width(4); c.stroke()
def panel(c,x,y,w,h):
    rr(c,x,y,w,h,26); rgb(c,(0,0,0),.38); c.fill_preserve(); rgb(c,(1,1,1),.16); c.set_line_width(3); c.stroke()
def ltxt(c,s,x,y,z,col=(1,1,1),a=1,ol=0,al=0,mw=None):
    if mw:
        c.select_font_face('Anton'); c.set_font_size(z); e=c.text_extents(s)[2]
        if e>mw: z*=mw/e
    txt(c,s,x,y,z,col,a,ol,al)
def group_card(c,b,T,u):
    """left panel: group name + the four islands, knocked out ones crossed"""
    panel(c,30,130,400,620); ltxt(c,b['name'],230,205,64,(1,.82,.15),1,0,.5)
    for i,k in enumerate(b['who']):
        y=250+i*120; ko=k in b['gone'] and u>=b['gone'][k]*B; win=b['win']==k and u>=b['rounds'][-1]['tko']-b['t0']
        a=.38 if ko else 1; miniflag(c,k,58,y,90,68,a)
        ltxt(c,F[k]['name'],168,y+52,46,F[k]['col'] if not ko else (.6,.6,.65),a,0,0,240)
        if ko:
            w=cl((u-b['gone'][k]*B)/.25); c.move_to(50,y+34); c.line_to(lp(50,410,w),y+34); rgb(c,(.95,.15,.2)); c.set_line_width(8); c.stroke()
        if win: c.save(); c.translate(395,y+12); c.scale(.55,.55); c.rotate(.15); crown(c); c.restore()
def stat_card(c,rd,u,b0):
    """right panel: round, stat, values ranked (weakest red after KO)"""
    panel(c,1490,130,400,620); d,l1,l2,fmt,spec,src=STAT[rd['sk']]; uu=u-(rd['t0']-b0)
    last=len(rd['alive'])==2
    pop(c,('FINAL ROUND' if last and rd['r']==2 else f"ROUND {rd['r']+1}"),1690,180,46,uu,(1,.82,.15),0,360)
    pop(c,l1,1690,245,58,uu-.15,(1,1,1),0,360)
    if l2: pop(c,l2,1690,310,58,uu-.3,(.6,.88,1),0,360)
    srt=sorted(rd['alive'],key=lambda k:-d[k]); ko=u>=rd['tko']-b0
    for i,k in enumerate(srt):
        w=uu-.6-i*.18
        if w<0: continue
        y=375+i*92; a=cl(w/.2); isw=k==rd['weak']
        col=(.95,.2,.25) if (isw and ko) else F[k]['col']
        miniflag(c,k,1515,y,64,48,a); ltxt(c,F[k]['name'],1595,y+21,30,col,a,0,0,280); ltxt(c,rd['vals'][k],1595,y+62,40,(1,1,1) if not(isw and ko) else col,a,0,0,280)
        if isw and ko: stamp_small(c,1835,y+30,u-(rd['tko']-b0))
    ltxt(c,'Source: '+src,960,1062,24,(1,1,1),.55,0,.5)
def stamp_small(c,x,y,u):
    k=lp(2.4,1,out(u/.12)); c.save(); c.translate(x,y); c.rotate(-.2); c.scale(k,k); txt(c,'OUT',0,14,40,(.95,.15,.2),1,8); c.restore()
def header(c,s='WHO GETS 100%?'):
    txt(c,s,960,96,74,(1,.8,.12),1,12)
def posx_b(b,ev,tb,p0):
    pc=country.pcs(ev,tb*B,p0); x=AX; xs=[]
    for p in pc: w=AW*p/100; xs.append((x,x+w)); x+=w
    al=[(n not in b['gone'] or tb<b['gone'][n]) and pc[i]>.05 for i,n in enumerate(b['who'])]
    L=layout(xs,al,GAP(sum(al))); return {b['who'][i]:x for i,x in L.items()}
GAP=lambda n:225 if n>=4 else 250 if n==3 else 290
SC_=lambda n:1.12 if n>=4 else 1.25 if n==3 else 1.38
# ---------------- new specials
def city(c,u,x,seed=0,n=9):
    """density: little houses and towers pile up around x; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    r=np.random.default_rng(seed); a=1-cl((u-1.3)/.3)
    for i in range(n):
        k=back(cl((u-i*.07)/.3))
        if k<=0: continue
        X=x+(i-n/2)*58+r.uniform(-10,10); h=r.uniform(90,260)*k; w=r.uniform(44,64)
        rr(c,X-w/2,FL+30-h,w,h,6); rgb(c,mix((.75,.78,.9),(.5,.55,.75),r.uniform()),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(5); c.stroke()
        for yy in range(int(h//38)):
            for xx in(-1,1): c.rectangle(X+xx*w*.22-6,FL+30-h+14+yy*38,12,16); rgb(c,(1,.9,.4),a*.9); c.fill()
def gust(c,u,x0,d=1,seed=0):
    """wind: a turbine spins up behind and gust lines blow across the arena; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    a=min(1,u/.15)*(1-cl((u-1.3)/.3)); tx=x0; c.save(); c.translate(tx,AT+120)
    c.move_to(-10,0); c.line_to(-20,FL-AT-120); c.line_to(20,FL-AT-120); c.line_to(10,0); c.close_path(); rgb(c,(.92,.94,1),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(4); c.stroke()
    c.rotate(u*14)
    for i in range(3):
        c.save(); c.rotate(i*2*math.pi/3); c.move_to(-9,0); c.curve_to(-16,-60,-6,-150,0,-175); c.curve_to(10,-150,14,-60,9,0); c.close_path(); rgb(c,(.97,.98,1),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(4); c.stroke(); c.restore()
    c.arc(0,0,14,0,2*math.pi); fs(c,(.8,.82,.9),4); c.restore()
    r=np.random.default_rng(seed)
    for i in range(16):
        y=AT+r.uniform(160,FL-AT-40); s=r.uniform(.8,1.3); X=AX+((u*1500*s+r.uniform(0,AW))%(AW+300))-150
        if d<0: X=AX+AW-(X-AX)
        c.move_to(X,y); c.curve_to(X+d*60,y-14,X+d*120,y+14,X+d*190,y); rgb(c,(1,1,1),.55*a); c.set_line_width(6); c.stroke()
def green(c,u,x):
    """all renewables: sun + leaves + water drops burst around x; u seconds (0..1.6)"""
    if not 0<=u<1.6: return
    sun_(c,u,x); r=np.random.default_rng(9); a=1-cl((u-1.2)/.4)
    for i in range(18):
        an=r.uniform(-2.8,-.3); sp=r.uniform(400,800); X=x+math.cos(an)*sp*u; Y=FL-220+math.sin(an)*sp*u+450*u*u
        c.save(); c.translate(X,Y); c.rotate(u*6+i)
        if i%2: c.move_to(0,-26); c.curve_to(22,-10,22,14,0,26); c.curve_to(-22,14,-22,-10,0,-26); rgb(c,(.25,.8,.35),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(4); c.stroke()
        else: c.move_to(0,-20); c.curve_to(14,0,12,14,0,14); c.curve_to(-12,14,-14,0,0,-20); rgb(c,(.45,.75,1),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(3); c.stroke()
        c.restore()
def sun_(c,u,x):
    a=min(1,u/.12)*(1-cl((u-1.2)/.3)); y=lp(AT-200,AT+250,out(u/.3))
    c.save(); c.move_to(x-70,y); c.line_to(x+70,y); c.line_to(x+260,FL+40); c.line_to(x-260,FL+40); c.close_path()
    g=C.LinearGradient(0,y,0,FL); g.add_color_stop_rgba(0,1,.95,.4,.6*a); g.add_color_stop_rgba(1,1,.85,.2,.08*a); c.set_source(g); c.fill(); c.restore()
    c.save(); c.translate(x,y); c.scale(.62,.62); c.rotate(u*2.5)
    for i in range(12):
        c.save(); c.rotate(i*math.pi/6); c.move_to(-14,-95); c.line_to(0,-150-10*math.sin(u*14+i)); c.line_to(14,-95); c.close_path(); rgb(c,(1,.65,.1),a); c.fill(); c.restore()
    c.arc(0,0,85,0,2*math.pi); rgb(c,(1,.88,.25),a); c.fill_preserve(); rgb(c,INK,a); c.set_line_width(7); c.stroke(); c.restore()
    c.save(); c.translate(x,y); c.scale(.62,.62); face(c,'happy',1,False); c.restore()
def special(c,spec,u,X,lead,who,seed):
    x=X.get(lead,540)
    if spec=='zap': zap(c,u,x,seed=seed)
    elif spec=='money': money(c,u,x,seed=seed)
    elif spec=='crowd': crowd(c,u,AX-100,1,F[lead]['col'],seed=seed)
    elif spec=='city': c.save(); rr(c,AX,AT,AW,AB-AT,34); c.clip(); city(c,u,x,seed); c.restore()
    elif spec=='gust': gust(c,u,x,1 if x<540 else -1,seed)
    elif spec=='sun': sun_(c,u,x)
    elif spec=='green': green(c,u,x)
# ---------------- scenes
BGC=[(.05,.12,.24),(.1,.16,.06),(.04,.16,.22),(.2,.1,.06),(.18,.05,.12)]
def scene_battle(c,i,u):
    b=BAT[i]; T=b['t0']+u; who=b['who']; lbg(c,T,BGC[i]); header(c)
    rd=[r for r in b['rounds'] if u>=r['t0']-b['t0']-.01]; rd=rd[-1] if rd else None
    nalive=sum(1 for k in who if not(k in b['gone'] and u>=b['gone'][k]*B))
    c.save(); c.translate(OX,OY)
    hits_=[(e[0]*B,7) for e in b['ev']]+[(g*B,30) for g in b['gone'].values()]
    shake(c,u,hits_)
    vals=rd['vals'] if rd else None; va=(u-(rd['t0']-b['t0'])-1.0) if rd else 0
    lead=rd['lead'] if rd else who[0]
    p0=[25]*4; S=SC_(nalive) if rd else 1.12
    cr=b['win'] if u>=b['rounds'][-1]['tko']-b['t0']+.4 else None
    X,pc=fight(c,F,who,b['ev'],u,p0,gone=b['gone'],vals=vals,va=va,S=S,gap=GAP(nalive),cr=cr,
               exo={b['win']:'happy'} if cr else {})
    if rd:
        r0=rd['t0']-b['t0']; ns=max(2,int((rd['tko']-rd['t0'])/3.2))
        for j in range(ns): special(c,rd['spec'],u-(r0+1.0+j*3.0),X,lead,who,j+rd['r']*7)
    for rr_ in b['rounds']:
        tk=rr_['tko']-b['t0']; w=rr_['weak']
        if tk-.05<u<tk+1.2:
            p=posx_b(b,b['ev'],tk/B-.01,p0); x0=p.get(w,540); d=-1 if x0<540 else 1
            flyout(c,F,w,u-tk,x0,d,SC_(len(rr_['alive'])))
        stamp(c,u-tk,'OUT!',540,920)
    if cr: confetti(c,u-(b['rounds'][-1]['tko']-b['t0']),F[b['win']]['col'])
    c.restore()
    group_card(c,b,T,u)
    if cr and u>=b['rounds'][-1]['tko']-b['t0']+.5:
        w=u-(b['rounds'][-1]['tko']-b['t0']+.5); panel(c,1490,130,400,620); k=b['win']
        miniflag(c,k,1580,190,220,165); pop(c,F[k]['name'],1690,450,80,w,F[k]['col'],10,360)
        pop(c,'WINS!' if b['name']=='FINAL' else 'TO THE FINAL!',1690,560,62,w-.3,(1,1,1),8,360)
    elif rd: stat_card(c,rd,u,b['t0'])
    else:
        panel(c,1490,130,400,620); pop(c,b['name'],1690,300,110,u-.2,(1,.82,.15),0,360); pop(c,'FIGHT!',1690,460,120,u-.8,(1,1,1),0,360)
    if u<1.0:   # group title slam
        k=out(u/.25); a=1-cl((u-.75)/.25); c.save(); c.translate(960,540); c.scale(lp(2,1,k),lp(2,1,k)); txt(c,b['name'],0,60,200,(1,.82,.15),a,22); c.restore()
def confetti(c,u,col):
    if u<0: return
    r=np.random.default_rng(2)
    for i in range(50):
        c.save(); c.translate(r.uniform(0,1080),AT-200+r.uniform(-500,0)+u*r.uniform(400,800)); c.rotate(u*7+i); rgb(c,[(1,.85,.1),col,(1,1,1)][i%3]); c.rectangle(-11,-6,22,12); c.fill(); c.restore()
def scene_intro(c,u):
    lbg(c,u,(.06,.08,.2)); header(c)
    pop(c,'16 ISLANDS',960,215,92,u-.2,(1,1,1),14); 
    for j,k in enumerate(ALL):
        col=j%8; row=j//8; x=150+col*231; y=520+row*370; T=u+j*.17
        hitk=(u*1.3+j*.37)%2.0; p=keys(PUN,hitk-1.0) if j%2==0 else bob(G,T,6)
        cfig(c,F,k,x,y,p,1 if j%2==0 else -1,.62,'hurt' if (j%2 and .95<hitk<1.25) else 'angry')
        if j%2==0: burst(c,x+90,y-150,hitk-1.0,F[k]['col'],.5,j)
        txt(c,F[k]['name'],x,y+60,30,F[k]['col'],1,6)
    if u>DUR['i0']+.6: pop(c,'4 GROUPS  \u2022  1 ARENA  \u2022  1 WINNER',960,1010,58,u-DUR['i0']-.6,(1,.82,.15),10,1400)
def scene_outro(c,u,tw1,tw2,T0):
    T=T0+u; lbg(c,T,(.05,.2,.12)); header(c); c.save(); c.translate(OX,OY)
    win='CYP'; arena(c,F,['CYP'],[100]); t1=tw1-T0; t2=tw2-T0
    hurt=t1+2.2<u<t1+3.3
    cfig(c,F,win,540 if u<t1 else 700,FL,bob(UP,T,12) if not hurt else v.REC,1,1.45,'happy' if not hurt else 'hurt',cr=True)
    if u>=t1:   # Singapore falls back in and zaps the champion
        w=cl((u-t1-.3)/.8); x=360
        cfig(c,F,'SGP',x,lp(-300,FL,w*w) if w<1 else FL,FLY if w<1 else bob(G,T,6),1,1.2,'angry')
        dust(c,x,FL,u-t1-1.1); zap(c,u-t1-2.2,700,seed=3); zap(c,u-t1-4.0,700,seed=8)
    confetti(c,u,F[win]['col']); c.restore()
    panel(c,30,130,400,620); ltxt(c,'CHAMPION',230,210,64,(1,.82,.15),1,0,.5); miniflag(c,win,90,260,280,210)
    ltxt(c,'CYPRUS',230,560,90,F[win]['col'],1,0,.5); ltxt(c,'1.37M PEOPLE',230,640,52,(1,1,1),1,0,.5)
    panel(c,1490,130,400,620)
    if u<t1: pop(c,'100%',1690,330,150,u-.3,(1,.85,.1),0,360); pop(c,'BEAT JAPAN',1690,460,64,u-1.2,(1,1,1),0,360); pop(c,'(90x MORE PEOPLE)',1690,540,40,u-2,(.6,.88,1),0,360)
    elif u<t2: pop(c,'SINGAPORE',1690,260,66,u-t1,(1,.55,.68),0,360); pop(c,'10,246 kWh',1690,350,62,u-t1-.8,(1,1,1),0,360); pop(c,'PER PERSON',1690,420,46,u-t1-1.0,(.6,.88,1),0,360); pop(c,'MORE THAN',1690,520,44,u-t1-2,(1,1,1),0,360); pop(c,'EVERY FINALIST',1690,580,44,u-t1-2.2,(1,1,1),0,360)
    else: pop(c,'WHICH ISLAND',1690,300,62,u-t2,(1,1,1),0,360); pop(c,'SHOULD',1690,380,62,u-t2-.2,(1,1,1),0,360); pop(c,'HAVE WON?',1690,460,62,u-t2-.4,(1,.82,.15),0,360); pop(c,'NEXT SUNDAY:',1690,590,42,u-t2-1.5,(.6,.88,1),0,360); pop(c,'NEW TOURNAMENT',1690,650,42,u-t2-1.7,(.6,.88,1),0,360)
    ltxt(c,'Sources: World Bank 2025; Our World in Data / Ember 2024-2025',960,1062,24,(1,1,1),.55,0,.5)
cd_end=None
def scene_recap(c,u,n,tp,T0):
    global cd_end; cd_end=DUR['p0']+.9
    T=T0+u; lbg(c,T,(.08,.06,.2)); header(c,'THE FINAL FOUR')
    for j in range(4):
        x=300+j*440; y=820; rr(c,x-190,250,380,680,30); rgb(c,(0,0,0),.35); c.fill_preserve(); rgb(c,(1,1,1),.18); c.set_line_width(3); c.stroke()
        txt(c,'ABCD'[j],x,330,60,(1,.82,.15),1,0)
        if j<n:
            k=BAT[j]['win']; new=j==n-1; w=u-.2 if new else 9
            if w>=0:
                yy=y if w>.35 else lp(-200,y,(w/.35)**2)
                cfig(c,F,k,x,yy,bob(UP if new and w<2 else G,T+j*.2,7),1,.95,'happy' if new else 'angry')
                if new: dust(c,x,y,w-.35)
                txt(c,F[k]['name'],x,900,50,F[k]['col'],1,8)
        else: txt(c,'?',x,700,260,(1,1,1),.25,0)
    if tp is not None and u>=tp-T0:
        w=u-(tp-T0); k=int(w-3.5) if w>3.5 else -1
        cd=[a for a,b in WORDS['p0'][-3:]]+[cd_end]
        for i,s_ in enumerate(('3','2','1')):
            if cd[i]<=w<cd[i+1]: pop(c,s_,960,620,380,w-cd[i],(1,1,1),26)
        if w<cd[0]: pop(c,'PICK YOUR WINNER',960,1010,76,w,(1,1,1),12,1400)
def scene(c,i,u):
    t0,t1,kind,info=SEG[i]
    if kind=='intro': scene_intro(c,u)
    elif kind=='battle': scene_battle(c,info,u)
    elif kind=='recap': scene_recap(c,u,info[0],info[1],t0)
    else: scene_outro(c,u,info[0],info[1],t0)
def draw(t):
    su=C.ImageSurface(C.FORMAT_RGB24,LW,LH); c=C.Context(su)
    i=max(k for k in range(len(SEG)) if t>=SEG[k][0]-1e-9); t0=SEG[i][0]; u=t-t0; TR=.22; blur=0
    if i and u<TR:
        e=out(u/TR)
        c.save(); c.translate(-LW*e,0); c.rectangle(0,0,LW,LH); c.clip(); scene(c,i-1,t0-1e-3-SEG[i-1][0]); c.restore()
        c.save(); c.translate(LW*(1-e),0); c.rectangle(0,0,LW,LH); c.clip(); scene(c,i,u); c.restore(); blur=int(150*(1-e))
    else: scene(c,i,u)
    su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(LH,LW,4)[:,:,:3].copy()
    if blur>3: a=cv2.blur(a,(blur,1))
    q=cv2.resize(a,(LW//4,LH//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(95,95,95,0)); q=cv2.GaussianBlur(q,(0,0),9); return cv2.add(a,cv2.convertScaleAbs(cv2.resize(q,(LW,LH)),alpha=.45))
if __name__=='__main__':
    m=sys.argv[1]
    if m=='data':
        print('END',round(END,1))
        for b in BAT:
            print(b['name'],'t0=%.1f'%b['t0'],'win',b['win'])
            for r in b['rounds']: print('  R%d %-5s t0=%.1f ko=%.1f out=%s lead=%s'%(r['r']+1,r['sk'],r['t0'],r['tko'],r['weak'],r['lead']),r['vals'],[round(x,1) for x in [e for e in b['ev'] if abs(b['t0']+e[0]*B-r['tko'])<.01][0][4]])
    elif m=='still':
        ims=[cv2.resize(draw(float(x)),(640,360),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; n=3
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
    elif m=='big': cv2.imwrite(sys.argv[2],draw(float(sys.argv[3])))
    elif m=='sfxev': json.dump(dict(SFX=SFX,AUD=AUD,END=END,SEG=[(a,b,k) for a,b,k,_ in SEG]),open('ev.json','w'))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {LW}x{LH} -r 30 -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(draw(f/30),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+o,o)
