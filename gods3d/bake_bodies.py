# Bakes CC0 MakeHuman/MPFB2 bodies (data shipped in the PyPI wheel `anny`) into compact binaries for gods3d.js
# usage: python3 bake_bodies.py <mpfb2 data dir>
import sys,json,gzip,numpy as np
D=sys.argv[1]; T=D+'/targets/'
V=[];F=[];grp=None
for l in open(D+'/3dobjs/base.obj'):
    if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ': grp=l.split()[1]
    elif l[:2]=='f ': F.append((grp,[int(x.split('/')[0])-1 for x in l.split()[1:]]))
V=np.array(V); G=json.load(open(D+'/mesh_metadata/basemesh_vertex_groups.json'))
def idx(n): return np.concatenate([np.arange(a,b+1) for a,b in G[n]])
def tgt(n):
    o=np.zeros_like(V)
    for l in gzip.open(T+n+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#': o[int(p[0])]=[float(x) for x in p[1:]]
    return o
RIG=json.load(open(D+'/rigs/standard/rig.game_engine.json')); W=json.load(open(D+'/rigs/standard/weights.game_engine.json'))['weights']
names=[]
def add(n):
    if n in names: return
    p=RIG[n]['parent']
    if p: add(p)
    names.append(n)
for n in RIG: add(n)
def jpos(v,j):
    if 'cube_name' in j: return v[idx(j['cube_name'])].mean(0)
    return v[j['vertex_indices']].mean(0)
wt=np.zeros((len(V),len(names)))
for n,l in W.items():
    for i,w in l: wt[i,names.index(n)]+=w
def subdiv(v,w,quads):
    # one Catmull-Clark step (positions + weights)
    E={};fp=np.array([v[q].mean(0) for q in quads]);fw=np.array([w[q].mean(0) for q in quads]);n=len(v)
    nf=np.zeros(n);sf=np.zeros_like(v);se=np.zeros_like(v);ne=np.zeros(n);bnd=np.zeros(n,bool);sb=np.zeros_like(v);nb=np.zeros(n)
    for fi,q in enumerate(quads):
        for k in range(len(q)):
            a,b=q[k],q[(k+1)%len(q)];E.setdefault((min(a,b),max(a,b)),[]).append(fi)
            nf[a]+=1;sf[a]+=fp[fi]
    ek=list(E);ep=[];ew=[];ei={}
    for i,(a,b) in enumerate(ek):
        fs=E[(a,b)];m=(v[a]+v[b])/2
        ep.append((v[a]+v[b]+fp[fs[0]]+fp[fs[1]])/4 if len(fs)==2 else m);ew.append((w[a]+w[b])/2);ei[(a,b)]=n+len(quads)+i
        for x in(a,b): se[x]+=m;ne[x]+=1
        if len(fs)!=2:
            for x in(a,b): bnd[x]=True;sb[x]+=m;nb[x]+=1
    nz=np.maximum(ne,1)[:,None];k=nz
    nv=(sf/np.maximum(nf,1)[:,None]+2*se/nz+(k-3)*v)/k
    nv[bnd]=(sb[bnd]/nb[bnd][:,None]+v[bnd])/2; nv[ne==0]=v[ne==0]
    Q=[]
    for fi,q in enumerate(quads):
        L=len(q)
        for k in range(L):
            a,b,c=q[k-1],q[k],q[(k+1)%L];Q.append([ei[(min(a,b),max(a,b))],b,ei[(min(b,c),max(b,c))],n+fi])
    return np.vstack([nv,fp,np.array(ep)]),np.vstack([w,fw,np.array(ew)]),Q
def normals(v,tri):
    n=np.zeros_like(v);fn=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
    for k in range(3): np.add.at(n,tri[:,k],fn)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
def bake(name,mix):
    v=V.copy()
    for t,a in mix.items(): v+=tgt(t)*a
    y0=v[idx('body'),1].min(); hgt=v[idx('body'),1].max()-y0; S=2.0/hgt   # normalise: 2 units tall, feet at 0
    P=lambda a:(a-np.array([0,y0,0]))*S
    out={'bones':[],'parts':{}}
    for n in names:
        out['bones'].append({'n':n,'p':names.index(RIG[n]['parent']) if RIG[n]['parent'] else -1,'h':P(jpos(v,RIG[n]['head'])).round(5).tolist(),'t':P(jpos(v,RIG[n]['tail'])).round(5).tolist()})
    blob=b''
    for part in ['body','helper-skirt','helper-hair','helper-l-eye','helper-r-eye','helper-tights']:
        qs=[q for g,q in F if g==part]
        ids=sorted({i for q in qs for i in q});mp={o:i for i,o in enumerate(ids)}
        pv=P(v[ids]);pw=wt[ids];qs=[[mp[i] for i in q] for q in qs]
        if pw.sum(1).min()<1e-6:  # helpers without weights: nearest body vertex
            bi=idx('body');bp=P(v[bi])
            for i in np.where(pw.sum(1)<1e-6)[0]: pw[i]=wt[bi[np.argmin(((bp-pv[i])**2).sum(1))]]
        if part in('body','helper-skirt','helper-hair'): pv,pw,qs=subdiv(pv,pw,qs)
        tri=np.array([t for q in qs for t in([q[0],q[1],q[2]],[q[0],q[2],q[3]])] if len(qs[0])==4 else qs)
        top=np.argsort(-pw,axis=1)[:,:4];tw=np.take_along_axis(pw,top,1);tw/=np.maximum(tw.sum(1,keepdims=True),1e-9)
        nr=normals(pv,tri);o={'nv':len(pv),'ni':tri.size,'off':len(blob)}
        blob+=pv.astype('<f4').tobytes()+nr.astype('<f4').tobytes()+tw.astype('<f4').tobytes()+top.astype('<u2').tobytes()+tri.astype('<u4').tobytes()
        out['parts'][part]=o
    open(f'assets/{name}.bin','wb').write(blob);json.dump(out,open(f'assets/{name}.json','w'));print(name,len(blob)//1024,'KB',out['parts'])
m='macrodetails/'
MY={m+'caucasian-male-young':1,m+'universal-male-young-maxmuscle-averageweight':1,m+'proportions/male-young-maxmuscle-averageweight-idealproportions':1}
face={'nose/nose-greek-incr':.6,'chin/chin-width-incr':.6,'chin/chin-prominent-incr':.5,'eyebrows/eyebrows-trans-forward':.6,'eyebrows/eyebrows-angle-down':.5,'head/head-rectangular':.5}
bake('hero',{**MY,**face})
bake('titan',{m+'caucasian-male-young':.45,m+'caucasian-male-old':.55,m+'universal-male-young-maxmuscle-maxweight':.4,m+'universal-male-young-maxmuscle-averageweight':.6,m+'proportions/male-young-maxmuscle-averageweight-idealproportions':1,**{k:a*1.5 for k,a in face.items()}})
bake('goddess',{m+'caucasian-female-young':1,m+'universal-female-young-averagemuscle-averageweight':1,m+'proportions/female-young-averagemuscle-averageweight-idealproportions':1})
