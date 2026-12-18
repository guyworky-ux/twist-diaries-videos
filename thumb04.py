from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
MP="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def F(s): f=ImageFont.truetype(MP,s);f.set_variation_by_axes([900]);return f
def mk(src,out,lines):
    im=Image.open(src).convert('RGB').resize((1280,720),Image.LANCZOS);im=ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.02)
    g=Image.new('L',(1,720));[g.putpixel((0,y),int(230*max(0,(y-400)/320))) for y in range(720)];im.paste(Image.new('RGB',im.size,(8,2,6)),(0,0),g.resize(im.size))
    d=ImageDraw.Draw(im);y=720-sum(s for _,s,_ in lines)-22
    for t,s,c in lines:
        d.text((640,y+s/2),t,font=F(s),fill=c,anchor='mm',stroke_width=10,stroke_fill=(15,4,0));y+=s
    im.save(out,quality=92)
L=[("10 YEARS",128,(255,196,40)),("ZEUS COULDN'T WIN",98,(255,255,255))]
import sys
mk(sys.argv[1],'thumb_A.jpg',L);mk(sys.argv[2],'thumb_B.jpg',L)
