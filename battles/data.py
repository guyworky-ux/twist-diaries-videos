import csv, json, collections
C16=['JPN','GBR','IDN','PHL','NZL','ISL','MDG','LKA','CUB','IRL','JAM','MLT','CYP','SGP','MUS','TTO']
def latest(rows,code,col):
    best=None
    for r in rows:
        if r['iso_code']==code and r.get(col) not in ('',None):
            y=int(r['year']); 
            if best is None or y>best[0]: best=(y,float(r[col]))
    return best
E=list(csv.DictReader(open('energy.csv'))); CO=list(csv.DictReader(open('co2.csv')))
P={}; G={}
for r in csv.DictReader(open('pop.csv')):
    if r['Country Code'] in C16: P[r['Country Code']]=max(P.get(r['Country Code'],(0,0)),(int(r['Year']),float(r['Value'])))
for r in csv.DictReader(open('gdp.csv')):
    k=r.get('Country Code'); 
    if k in C16: G[k]=max(G.get(k,(0,0)),(int(r['Year']),float(r['Value'])))
A={c['cca3']:c['area'] for c in json.load(open('c.json'))}
ne={g['properties']['ADM0_A3'] for g in json.load(open('ne.json'))['features']}
out={}
for k in C16:
    d=dict(pop=P.get(k),gdp=G.get(k),area=A.get(k),ne=k in ne)
    for col in ['per_capita_electricity','renewables_share_elec','solar_share_elec','hydro_share_elec','wind_share_elec','fossil_share_elec','energy_per_capita']:
        d[col]=latest(E,k,col)
    d['co2pc']=latest(CO,k,'co2_per_capita')
    out[k]=d; print(k,d)
json.dump(out,open('d16.json','w'))
