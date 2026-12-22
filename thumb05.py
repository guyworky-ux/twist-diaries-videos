import subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def grab(clip,t):
    b=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t),'-i',f'/home/claude/g3/clips05/{clip}.mp4','-frames:v','1','-vf','scale=1280:720:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return Image.frombytes('RGB',(1280,720),b)
def make(clip,t,lines,out,flip=False,cols=((255,214,60),(255,255,255))):
    im=grab(clip,t)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=ImageEnhance.Contrast(im).enhance(1.25);im=ImageEnhance.Color(im).enhance(1.3)
    g=Image.new('L',(1280,720));d=ImageDraw.Draw(g)
    for x in range(700): d.line((x,0,x,720),fill=int(210*max(0,1-x/700)**1.3))
    im=Image.composite(Image.new('RGB',(1280,720),(0,0,0)),im,g)
    d=ImageDraw.Draw(im);y=110
    for k,(txt,sz) in enumerate(lines):
        f=ImageFont.truetype(FB,sz)
        d.text((50,y),txt,font=f,fill=cols[k%2],stroke_width=10,stroke_fill=(0,0,0));y+=sz+18
    im.save(out,quality=92)
make('hydra_hook',3.0,[("EVERY",120),("MONSTER",130),("EXPLAINED",86)],'/home/claude/out/Long05_thumb_A.jpg',flip=True)
make('typhon_close',3.5,[("ONE",130),("MONSTER",130),("FAMILY",130)],'/home/claude/out/Long05_thumb_B.jpg',flip=True)
