import json,os
S=[(0,'zeus_bolt',0.3,{}),(1.75,'cyclopes',0.2,{}),(3.5,'cyclopes',1.0,{'alt':1}),(5.7,'tartarus',0,{}),(8.9,'gate',0,{}),(10.7,'lots',0.5,{}),(12.3,'zeus_bolt',0.8,{'alt':1}),(14.1,'poseidon',0.5,{}),(15.9,'hades',0.4,{}),(18.0,'war_wide',0,{}),(20.4,'army',0,{}),(22.3,'smite',0,{}),(25.0,'revive',0,{}),(27.5,'apollo',0,{}),(28.9,'cyclopes',2.0,{}),(30.3,'apollo_shoot',0,{}),(32.1,'apollo_shoot',0.5,{'hit':1}),(33.2,'abyss',0,{}),(35.2,'apollo',0.8,{'alt':1}),(37.2,'herd',0,{}),(39.2,'herd',1.2,{'alt':1}),(41.1,'herd',0,{'twins':1,'td':1.5}),(44.0,'fates',0,{}),(46.6,'fates',0.4,{'close':1}),(49.5,'souls',0,{}),(51.0,'apollo',1.5,{}),(52.5,'herd',0,{'far':1})]
T=54.8;q=lambda t:round(t*30)/30
st=[q(a[0]) for a in S]+[T]
json.dump([[st[i],st[i+1],a[1],a[2]] for i,a in enumerate(S)],open('/home/claude/gods25/shots.json','w'))
for tag,W,H,crf in(('25',1080,1920,16),('lo25',360,640,20)):
    os.makedirs(f'clips{tag}',exist_ok=True)
    J=[dict(scene=a[1],t0=a[2],dur=st[i+1]-st[i],W=W,H=H,out=f'clips{tag}/{i:02d}_{a[1]}.mp4',crf=crf,opt=a[3]) for i,a in enumerate(S)]
    json.dump(J[::2],open(f'j{tag}a.json','w'));json.dump(J[1::2],open(f'j{tag}b.json','w'))
