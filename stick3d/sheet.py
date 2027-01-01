import cv2,numpy as np,sys
pre,ts,out=sys.argv[1],sys.argv[2].split(','),sys.argv[3]
ims=[]
for t in ts:
    im=cv2.resize(cv2.imread(pre+t+'.jpg'),(270,480)); cv2.putText(im,t,(5,25),0,.8,(0,255,255),2); ims.append(im)
while len(ims)%6: ims.append(ims[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]))
