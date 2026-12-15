from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
FS="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def crop(name,fx,fy,frac):
    im=Image.open(f"img/{name}.jpg").convert("RGB"); w,h=im.size
    cw=w*frac; ch=cw*720/1280
    if ch>h: ch=h; cw=ch*1280/720
    x0=min(max(fx*w-cw/2,0),w-cw); y0=min(max(fy*h-ch/2,0),h-ch)
    im=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((1280,720),Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.25)).enhance(1.15)
def txt(im,lines):
    g=Image.new("L",(1280,720)); gd=ImageDraw.Draw(g)
    for x in range(1280): gd.line((x,0,x,720),fill=int(225*max(0,(x-520)/760)))
    im.paste(Image.new("RGB",(1280,720)),(0,0),g); d=ImageDraw.Draw(im); y=110
    for t,size,col in lines:
        f=ImageFont.truetype(FS if size>100 else FB,size); d.text((1240-d.textlength(t,font=f),y),t,font=f,fill=col,stroke_width=8,stroke_fill=(0,0,0)); y+=size+28
    return im
L=[("11 SONS",120,(255,255,255)),("11",150,(255,200,60)),("DEATHS",120,(255,90,70))]
L=[("ZEUS'S SONS",112,(255,255,255)),("HOW THEY",104,(255,200,60)),("DIED",150,(255,90,70))]
txt(crop("pyre",0.62,0.42,0.85).transpose(Image.FLIP_LEFT_RIGHT),L).save("thumb_A.jpg",quality=92)
txt(crop("k_zeusface",0.5,0.4,1.0),L).save("thumb_B.jpg",quality=92)
a=Image.open("thumb_A.jpg");b=Image.open("thumb_B.jpg");sh=Image.new("RGB",(1280,1440));sh.paste(a,(0,0));sh.paste(b,(0,720));sh.resize((640,720)).save("thumbs_check.jpg")
