import json,os
S=[(0,'achilles',0,{'hook':1}),(2.6,'achilles',0,{'bounce':1,'alt':1}),(4.95,'thetis',0,{'solo':1}),(6.9,'achilles_fall',.8,{'alt':1}),(8.95,'styx',0,{}),(11.6,'thetis',0,{'dip':1}),(14.0,'thetis',0,{'rise':1}),(16.0,'thetis',0,{'glow':1}),(17.55,'thetis',0,{'heel':1}),(19.5,'thetis',.3,{'heel':1,'spot':1}),(21.2,'troy',0,{}),(23.4,'achilles',0,{'bounce':1}),(25.3,'hector',0,{}),(27.95,'apollo',0,{}),(29.9,'paris',0,{}),(31.5,'arrow_heel',0,{}),(33.4,'achilles_fall',0,{}),(36.0,'scroll',0,{}),(38.5,'arrow_heel',.9,{'alt':1}),(40.4,'scroll',0,{'roman':1}),(43.6,'tendon',0,{}),(46.9,'tendon',0,{'close':1}),(49.4,'achilles',0,{}),(51.6,'tendon',.3,{'close':1,'alt':1}),(55.0,'achilles',0,{'far':1})]
T=58.3;q=lambda t:round(t*30)/30
st=[q(a[0]) for a in S]+[T]
json.dump([[st[i],st[i+1],a[1],a[2]] for i,a in enumerate(S)],open('shots.json','w'))
for tag,W,H,crf in(('23',1080,1920,16),):
    os.makedirs(f'clips{tag}',exist_ok=True)
    J=[dict(scene=a[1],t0=a[2],dur=st[i+1]-st[i],W=W,H=H,out=f'clips{tag}/{i:02d}_{a[1]}.mp4',crf=crf,opt=a[3]) for i,a in enumerate(S)]
    json.dump(J[::2],open(f'j{tag}a.json','w'));json.dump(J[1::2],open(f'j{tag}b.json','w'))
