"""9:16 Shorts cover from episode art: hero-centred crop + 2-line hook + tag. usage: cover.py raw out L1 L2 TAG cx(0-1)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
BI='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'; IB='/usr/share/fonts/opentype/inter/Inter-Black.otf'
raw,out,l1,l2,tag,cx=sys.argv[1:7]; cx=float(cx)
im=Image.open(raw).convert('RGB'); w,h=im.size; nw=int(h*9/16)
x0=max(0,min(w-nw,int(cx*w-nw/2))); im=im.crop((x0,0,x0+nw,h)).resize((1080,1920),Image.LANCZOS)
im=ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.08)).enhance(1.15)
SH=380
top=im.crop((0,0,1080,200)).resize((1080,SH+200)).filter(ImageFilter.GaussianBlur(18))
canvas=Image.new('RGB',(1080,1920)); canvas.paste(top,(0,0)); canvas.paste(im.crop((0,0,1080,1920-SH)),(0,SH))
fade=Image.new('L',(1080,1920),0); fd=ImageDraw.Draw(fade)
for y in range(SH,SH+120): fd.line((0,y,1080,y),fill=int(255*(1-(y-SH)/120)))
im=Image.composite(top.crop((0,0,1080,1920)) if False else canvas,canvas,fade)
# darken top for text
g=Image.new('L',(1080,1920),0); d=ImageDraw.Draw(g)
for y in range(620): d.line((0,y,1080,y),fill=int(200*(1-y/620)**0.7))
im=Image.composite(Image.new('RGB',im.size,(0,0,0)),im,g)
d=ImageDraw.Draw(im); F=lambda p,s: ImageFont.truetype(p,s)
def fit(t,s):
    while F(BI,s).getlength(t)>960 and s>60: s-=4
    return s
s=min(fit(l1,170),fit(l2,170)); f=F(BI,s); y=150   # below Shorts top UI (~7%)
for t,c in ((l1,(255,255,255)),(l2,(255,214,0))):
    d.text((540+6,y+9),t,font=f,fill=(0,0,0),anchor='ma',stroke_width=14,stroke_fill=(0,0,0))
    d.text((540,y),t,font=f,fill=c,anchor='ma',stroke_width=12,stroke_fill=(0,0,0)); y+=int(s*1.02)
tf=F(IB,46); tw=tf.getlength(tag)
d.rounded_rectangle((540-tw/2-24,y+20,540+tw/2+24,y+100),radius=12,fill=(226,38,38),outline='white',width=4)
d.text((540,y+60),tag,font=tf,fill='white',anchor='mm')
im.save(out,quality=94)
