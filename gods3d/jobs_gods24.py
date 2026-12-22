import json,os
S=[(0,'hydra',0.3,{'hook':1}),(1.9,'burning',0.5,{'alt':1}),(3.5,'hydra',0,{}),(6.0,'hydra',0,{'regrow':1}),(9.28,'crab',0,{'close':1}),(11.3,'crab',0.4,{}),(13.4,'hydra',0,{'fire':1}),(16.0,'hydra',1.2,{'fire':1,'alt':1}),(18.3,'hydra',.5,{'alt':1}),(20.3,'bury',0,{}),(23.2,'poison',.2,{}),(25.4,'poison',1.3,{'alt':1}),(27.4,'thetis',0,{'solo':1}),(30.0,'vials',0,{'f':'l'}),(32.2,'vials',0.5,{}),(35.97,'hydra',.8,{'hook':1,'alt':1}),(37.65,'burning',0,{}),(40.0,'burning',.8,{'alt':1}),(42.0,'burning',1.6,{}),(45.0,'cancer',0,{}),(48.5,'cancer',.4,{'alt':1}),(51.3,'hydra',0,{'far':1})]
T=54.3;q=lambda t:round(t*30)/30
st=[q(a[0]) for a in S]+[T]
json.dump([[st[i],st[i+1],a[1],a[2]] for i,a in enumerate(S)],open('/home/claude/gods24/shots.json','w'))
for tag,W,H,crf in(('24',1080,1920,16),('lo24',360,640,20)):
    os.makedirs(f'clips{tag}',exist_ok=True)
    J=[dict(scene=a[1],t0=a[2],dur=st[i+1]-st[i],W=W,H=H,out=f'clips{tag}/{i:02d}_{a[1]}.mp4',crf=crf,opt=a[3]) for i,a in enumerate(S)]
    json.dump(J[::2],open(f'j{tag}a.json','w'));json.dump(J[1::2],open(f'j{tag}b.json','w'))
