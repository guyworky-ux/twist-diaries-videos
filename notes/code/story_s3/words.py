# estimate per-word timings in each vo wav: anchor phrase boundaries on pauses, distribute by syllables
import json,re,numpy as np,soundfile as sf
vo=json.load(open('vo.json'))
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower())
    if not w: return 1
    n=len(re.findall(r'[aeiouy]+',w))
    if w.endswith('e') and n>1 and not w.endswith('le'): n-=1
    return max(1,n)+0.6
num={'fifty':2,'twelve':1,'hundred':2,'ninety-five':3}
out=[]
for i,v in enumerate(vo):
    s,sr=sf.read(f'vo{i}.wav'); s=np.abs(s if s.ndim==1 else s.mean(1))
    hop=int(0.01*sr); e=np.array([s[k:k+hop].max() for k in range(0,len(s),hop)])
    sil=e<0.02
    # gaps (runs of silence >=7 frames) inside
    gaps=[];k=0
    MIN=4
    while k<len(sil):
        if sil[k]:
            j=k
            while j<len(sil) and sil[j]: j+=1
            if k>5 and j<len(sil)-5 and j-k>=MIN: gaps.append((k*0.01,j*0.01,j-k))
            k=j
        else: k+=1
    words=v['text'].split()
    # phrase boundaries after words ending with , . ?
    bidx=[n for n,w in enumerate(words[:-1]) if re.search(r'[,.?!]$',w)]
    allg=[g for g in gaps if g[2]>=4]
    W=[syl(w) for w in words]; TT=sum(W); use=[];gg=[]
    for b in bidx:
        exp=v['dur']*sum(W[:b+1])/TT
        c=[g for g in allg if abs((g[0]+g[1])/2-exp)<0.45 and (not gg or g[0]>gg[-1][1])]
        if c:
            g=min(c,key=lambda g:abs((g[0]+g[1])/2-exp)-0.01*g[2]); use.append(b); gg.append(g)
    gaps=gg
    segs=[];st=0;t0=0.0
    for b,g in zip(use,gaps):
        segs.append((st,b,t0,g[0])); st=b+1; t0=g[1]
    segs.append((st,len(words)-1,t0,v['dur']-0.05))
    wt=[]
    for a,b,ta,tb in segs:
        ws=words[a:b+1]; wts=[syl(w) for w in ws]; T=sum(wts); t=ta
        for w,x in zip(ws,wts):
            d=(tb-ta)*x/T; wt.append([w,round(t,3),round(t+d,3)]); t+=d
    out.append(wt)
    print(i,len(bidx),len(gaps),[ (w,a) for w,a,b in wt][:6])
json.dump(out,open('words.json','w'),indent=0)
