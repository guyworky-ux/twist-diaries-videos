import json,os
S=[(0,'icarus_sun',0,{'hook':1}),(2.65,'yarn',0,{}),(5.5,'daedalus',0,{'model':1}),(7.05,'maze',.2,{}),(9.3,'minotaur',.2,{}),(10.7,'ariadne',0,{}),(12.75,'thread_walk',0,{}),(15.3,'duel',0,{}),(17.1,'thread_walk',0,{'out':1}),(18.5,'minos',0,{}),(20.15,'prison',0,{}),(22.0,'takeoff',0,{}),(24.3,'workshop',0,{}),(26.75,'fly_pair',0,{}),(28.6,'icarus_sun',0,{'melt':1}),(30.45,'icarus_fall',0,{}),(32.0,'minos',0,{'stand':1}),(34.0,'shell',0,{}),(36.2,'minos',0,{'shell':1}),(38.3,'shell',1.2,{'alt':1}),(39.55,'daedalus',0,{}),(41.45,'ant',.3,{}),(43.1,'ant',1.9,{'close':1}),(44.65,'minos',.6,{'shell':2}),(46.05,'bath',0,{}),(48.4,'bath',0,{'pour':1}),(51.45,'icarus_fall',.5,{'alt':1}),(52.9,'crown',0,{}),(54.65,'icarus_sun',0,{'far':1})]
T=57.9;q=lambda t:round(t*30)/30
st=[q(a[0]) for a in S]+[T]
json.dump([[st[i],st[i+1],a[1],a[2]] for i,a in enumerate(S)],open('shots.json','w'))
for tag,W,H,crf in(('lo',360,640,22),('22',1080,1920,16)):
    os.makedirs(f'clips{tag}',exist_ok=True)
    J=[dict(scene=a[1],t0=a[2],dur=st[i+1]-st[i],W=W,H=H,out=f'clips{tag}/{i:02d}_{a[1]}.mp4',crf=crf,opt=a[3]) for i,a in enumerate(S)]
    json.dump(J[::2],open(f'j{tag}a.json','w'));json.dump(J[1::2],open(f'j{tag}b.json','w'))
