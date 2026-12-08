from PIL import Image, ImageDraw, ImageFont, ImageEnhance
FS="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def crop(name,fx,fy,frac):
    im=Image.open(f"img/{name}.jpg").convert("RGB"); w,h=im.size
    cw=w*frac; ch=cw*720/1280
    if ch>h: ch=h; cw=ch*1280/720
    x0=min(max(fx*w-cw/2,0),w-cw); y0=min(max(fy*h-ch/2,0),h-ch)
    im=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((1280,720),Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.25)).enhance(1.2)
def txt(im,lines):
    g=Image.new("L",(1280,720)); gd=ImageDraw.Draw(g)
    for x in range(1280): gd.line((x,0,x,720),fill=int(210*max(0,(x-600)/680)))
    im.paste(Image.new("RGB",(1280,720)),(0,0),g); d=ImageDraw.Draw(im); y=150
    for t,size,col in lines:
        f=ImageFont.truetype(FS if size>90 else FB,size); d.text((1240-d.textlength(t,font=f),y),t,font=f,fill=col,stroke_width=8,stroke_fill=(0,0,0)); y+=size+30
    return im
L=[("BEFORE",120,(255,255,255)),("ZEUS",180,(255,200,60)),("EVERY GOD",60,(255,255,255))]
txt(crop("cyclops",0.62,0.32,0.62),L).save("thumb_A.jpg",quality=92)
txt(crop("night",0.8,0.33,0.4),L).save("thumb_B.jpg",quality=92)
a=Image.open("thumb_A.jpg");b=Image.open("thumb_B.jpg");sh=Image.new("RGB",(1280,1440));sh.paste(a,(0,0));sh.paste(b,(0,720));sh.resize((640,720)).save("/tmp/thumbs.jpg")
