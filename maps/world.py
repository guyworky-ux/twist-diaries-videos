import json,csv,math,pickle,os,numpy as np
from shapely.geometry import shape,Polygon
from shapely.ops import unary_union,polylabel
K=16565.0/1e6;R=6371.0;L0=10
def ee(lon,lat):
    A1,A2,A3,A4=1.340264,-0.081106,0.000893,0.003796;M=math.sqrt(3)/2;l=np.radians(np.asarray(lon)-L0);t=np.arcsin(M*np.sin(np.radians(np.asarray(lat))));t2=t*t;t6=t2**3
    return R*l*np.cos(t)/(M*(A1+3*A2*t2+t6*(7*A3+9*A4*t2))),-R*t*(A1+A2*t2+t6*(A3+A4*t2))
def build():
    P={}
    for r in csv.DictReader(open('pop.csv')):
        if r['Year']=='2025':P[r['Country Code']]=float(r['Value'])
    P.update(TWN=23.35e6,SAH=.6e6)
    C={c['cca3']:c for c in json.load(open('c.json'))};re={'SDS':'SSD','PSX':'PSE','KOS':'XKX'};area=lambda a:C.get({'SDS':'SSD','PSX':'PSE','KOS':'UNK','SAH':'ESH'}.get(a,a),{}).get('area')
    G={};pr={}
    for g in json.load(open('ne.json'))['features']:
        a=g['properties']['ADM0_A3'];G[a]=shape(g['geometry']);pr[a]=g['properties']
    for g in json.load(open('ne10.json'))['features']:
        if g['properties']['ADM0_A3'] in('SGP','MCO'):G[g['properties']['ADM0_A3']]=shape(g['geometry'])
    G['SOM']=unary_union([G['SOM'],G.pop('SOL')]);G['CYP']=unary_union([G['CYP'],G.pop('CYN')]);W={}
    for a,geo in G.items():
        p=P.get(re.get(a,a))
        if a=='ATA' or not p:continue
        ps=[]
        for q in (geo.geoms if geo.geom_type=='MultiPolygon' else [geo]):
            c=[np.array(q.exterior.coords)]+[np.array(i.coords) for i in q.interiors];o=[]
            for z in c:
                lo=z[:,0].copy()
                if a in('RUS','FJI') and lo.mean()<0:lo+=360
                x,y=ee(lo,z[:,1]);o.append(np.c_[x,y])
            pg=Polygon(o[0],o[1:]);ps.append((pg.area,o,pg))
        ps.sort(key=lambda z:-z[0]);m=ps[0]
        if a in('FRA','NLD','ESP','PRT','NOR','ECU','CHL'):ps=[z for z in ps if z[2].centroid.distance(m[2].centroid)<2200]
        mains=[z for z in ps if z[0]>.12*m[0] and z[2].centroid.distance(m[2].centroid)<3500];u=unary_union([z[2] for z in mains]).bounds
        tot=sum(z[0] for z in ps);ac=unary_union([z[2] for z in mains]).centroid;pl=polylabel(m[2].buffer(0) if m[2].is_valid else m[2].buffer(0),tolerance=max(.05,math.sqrt(m[0])/60)) if m[2].buffer(0).geom_type=='Polygon' else m[2].centroid
        ar=area(a) or tot;new=p*K
        W[a]=dict(name=C[a]['name']['common'] if a in C else pr[a]['NAME'],iso=(pr[a]['ISO_A2_EH'] if pr[a]['ISO_A2_EH']!='-99' else 'xk').lower(),polys=[z[1] for z in ps],bb=u,fb=unary_union([z[2] for z in ps if z[2].centroid.distance(m[2].centroid)<4000]).bounds,anc=(ac.x,ac.y),face=(pl.x,pl.y,pl.distance(m[2].exterior)),old=ar,new=new,s=math.sqrt(new/ar),tot=tot)
    # final layout: push apart
    ks=list(W);X=np.array([W[k]['anc'] for k in ks],float);O=X.copy();r=np.array([.60*math.sqrt(W[k]['new']/math.pi)*(1.42 if W[k]['new']>1.5e6 else 1.15) for k in ks])+12;ms=r**2
    for it in range(900):
        d=X[:,None]-X[None];D=np.sqrt((d**2).sum(-1))+1e-6;ov=(r[:,None]+r[None])*1.18-D;np.fill_diagonal(ov,0);ov=np.maximum(ov,0)
        w=ms[None,:]/(ms[:,None]+ms[None,:]);X+=(d/D[...,None]*(ov*w)[...,None]).sum(1)*.28;X+=(O-X)*.004
    for k,x in zip(ks,X):W[k]['fin']=tuple(x)
    pickle.dump(W,open('w.pkl','wb'));return W
W=pickle.load(open('w.pkl','rb')) if os.path.exists('w.pkl') else build()
