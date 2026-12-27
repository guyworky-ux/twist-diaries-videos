import cairocffi as C, numpy as np, cv2, math
import isl
from isl import F, cfig, txt, rr, rgb, mix, INK, v
W,H=1280,720
su=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(su)
g=C.RadialGradient(640,380,50,640,380,800); g.add_color_stop_rgb(0,.12,.25,.5); g.add_color_stop_rgb(1,.02,.04,.12); c.set_source(g); c.paint()
c.save(); c.translate(640,400)
for i in range(16): a=i*2*math.pi/16; c.move_to(0,0); c.arc(0,0,1200,a,a+.2); c.close_path(); rgb(c,(1,1,1),.05); c.fill()
c.restore()
# left: UK small share, right: tiny Malta huge share (round 1, people per km2, Group B)
cfig(c,F,'GBR',330,640,v.STR,1,1.25,'hurt')
cfig(c,F,'MLT',900,650,v.P(30,8,.42,-.2,(4,26),(92,-10),(66,0),(-60,0)),-1,1.55,'angry')
txt(c,'13%',300,260,120,mix(F['GBR']['col'],(1,1,1),.4),1,16)
txt(c,'83%',930,250,190,(1,.85,.15),1,22)
txt(c,'16 ISLANDS',640,95,96,(1,1,1),1,16); txt(c,'FIGHT',640,700,90,(1,.3,.3),1,16)
su.flush(); a=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4)[:,:,:3]; cv2.imwrite('ithumb.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,92])
