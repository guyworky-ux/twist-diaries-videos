import json
vo=json.load(open('vo.json')); W=json.load(open('words.json')); S=json.load(open('story.json'))
vstart=[];t=0.05
for i,v in enumerate(vo):
    t+=S['gaps'].get(str(i),0.08) if i else 0
    vstart.append(round(t,3)); t+=v['dur']
TOTAL=round(t+0.4,3)
shots=[]
for k,s in enumerate(S['shots']):
    a=vstart[s[0]]+W[s[0]][s[1]][1]-(0.04 if s[1] else 0.1)
    if k==0: a=0
    shots.append(dict(line=s[0],start=round(a,3),id=s[2],ss=s[3],speed=s[4],x=s[5],y=s[6],z0=s[7],z1=s[8],grade=s[9],fw=(s[10] if len(s)>10 else 0)))
for k in range(len(shots)): shots[k]['dur']=round((shots[k+1]['start'] if k+1<len(shots) else TOTAL)-shots[k]['start'],3)
words=[]
for i,ws in enumerate(W):
    for w,a,b in ws: words.append([w,round(vstart[i]+a,3),round(vstart[i]+b,3),i])
json.dump(dict(vstart=vstart,total=TOTAL,shots=shots,words=words),open('timeline.json','w'),indent=0)
for s in shots: print(s['start'],s['dur'],s['id'],s['ss'],'srcneed',round(s['dur']*s['speed'],2))
print('TOTAL',TOTAL)
