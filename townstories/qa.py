import sys,subprocess,cv2,numpy as np
f=sys.argv[1]; d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
ims=[]
for t in np.arange(.5,d,3):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=180:320','q.png']); im=cv2.imread('q.png'); cv2.putText(im,f'{t:.1f}',(4,16),0,.5,(0,255,255),1); ims.append(im)
while len(ims)%10: ims.append(np.zeros_like(ims[0]))
cv2.imwrite('qa_sheet.jpg',np.vstack([np.hstack(ims[i:i+10]) for i in range(0,len(ims),10)])); print('sheet',len(ims))
