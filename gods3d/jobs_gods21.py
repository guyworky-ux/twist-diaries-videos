import json,os
S=[(0,'medusa',0,{}),(1.42,'vials',.35,{'f':'l'}),(2.3,'vials',.5,{'f':'r'}),(3.2,'revive',.5,{}),(5.2,'maiden',0,{}),(7.65,'poseidon',.5,{}),(9.25,'athena',0,{}),(11.3,'curse',0,{}),(13.5,'statues',.8,{}),(16.05,'mirror',0,{}),(19.8,'perseus',.3,{}),(20.75,'athena',1.5,{'alt':1}),(22.0,'vials',.9,{'f':'l'}),(23.9,'vials',1.3,{'f':'r'}),(25.7,'gift',0,{}),(28.7,'revive',.4,{'alt':1}),(30.75,'souls',0,{}),(31.9,'hades',.5,{}),(33.2,'souls',2,{'alt':1}),(34.7,'olympus',.5,{}),(36.1,'zeus_bolt',1,{}),(37.7,'smite',0,{}),(40.55,'apollo',0,{}),(42.2,'ophiuchus',.3,{}),(45.7,'staff',0,{'close':1}),(47.5,'staff',.5,{}),(49.4,'staff',1,{'alt':1}),(51.25,'medusa',0,{'far':1})]
T=54.6;q=lambda t:round(t*30)/30
st=[q(a[0]) for a in S]+[T]
json.dump([[st[i],st[i+1],a[1],a[2]] for i,a in enumerate(S)],open('shots.json','w'))
for tag,W,H,crf in(('lo',360,640,22),('21',1080,1920,16)):
    os.makedirs(f'clips{tag}',exist_ok=True)
    J=[dict(scene=a[1],t0=a[2],dur=st[i+1]-st[i],W=W,H=H,out=f'clips{tag}/{i:02d}_{a[1]}.mp4',crf=crf,opt=a[3]) for i,a in enumerate(S)]
    json.dump(J[::2],open(f'j{tag}a.json','w'));json.dump(J[1::2],open(f'j{tag}b.json','w'))
