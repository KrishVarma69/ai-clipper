"""Finish a Gemini thumbnail: clean PTT logo, remove watermark, add title + episode tag. 
usage: finish.py in.png out.jpg "LINE1" "LINE2" "EP 4 · 79 AD" logo_cx logo_cy logo_r [wm_x wm_y wm_r]"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BR='/home/user/ai-clipper/deliverables/brand/'
BI='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'; IB='/usr/share/fonts/opentype/inter/Inter-Black.otf'
src,out,l1,l2,tag=sys.argv[1:6]; lcx,lcy,lr=map(int,sys.argv[6:9]); wm=list(map(int,sys.argv[9:12])) if len(sys.argv)>11 else None
im=Image.open(src).convert('RGB'); W,H=im.size; a=np.array(im).astype(float)
def diffuse(a,mask,it=500):
    for _ in range(it):
        b=a.copy(); b[1:-1,1:-1]=(a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:])/4; a[mask]=b[mask]
    return a
yy,xx=np.ogrid[:H,:W]
if wm:
    a=diffuse(a,((xx-wm[0])**2+(yy-wm[1])**2)<=wm[2]**2,700)
orig=Image.fromarray(a.astype('uint8'))
im=orig
if lr>0:
  pass
if lr>0:
    # --- logo replace ---
    disc=((xx-lcx)**2+(yy-lcy)**2)<=(lr*1.12)**2
    hsv=np.array(orig.convert('HSV')).astype(int)
    strings=disc & (hsv[...,1]<70) & (hsv[...,2]>150)       # white drawstrings to keep on top
    ring=(((xx-lcx)**2+(yy-lcy)**2)<=(lr*1.35)**2)&~disc
    red=a[ring].reshape(-1,3); red=red[(red[:,0]>red[:,1]+40)]
    col=np.median(red,axis=0)
    b=a.copy(); b[disc]=col
    # keep shading: blend in low-frequency luminance of the original area
    base=Image.fromarray(b.astype('uint8'))
    logo=Image.open(BR+'ptt-logo-gold.png').convert('RGBA').resize((int(lr*2.1),int(lr*2.1)),Image.LANCZOS)
    base.paste(logo,(lcx-logo.width//2,lcy-logo.height//2),logo)
    bb=np.array(base).astype(float); bb[strings]=a[strings]
    im=Image.fromarray(bb.astype('uint8'))
    # soften the disc edge
    edge=Image.new('L',(W,H),0); ImageDraw.Draw(edge).ellipse((lcx-lr*1.12,lcy-lr*1.12,lcx+lr*1.12,lcy+lr*1.12),fill=255)
    edge=edge.filter(ImageFilter.GaussianBlur(4)); im=Image.composite(im,orig,edge)
# --- resize to YouTube size ---
im=im.resize((1280,720),Image.LANCZOS)
d=ImageDraw.Draw(im)
def fit(t,mx,s):
    while F(BI,s).getlength(t)>mx and s>40: s-=4
    return s
F=lambda p,s: ImageFont.truetype(p,s)
s=min(fit(l1,600,128),fit(l2,600,128))
f=F(BI,s); x,y=36,22
for t,c,yy0 in ((l1,(255,255,255),y),(l2,(255,214,40),y+int(s*1.0))):
    d.text((x+6,yy0+8),t,font=f,fill=(0,0,0),stroke_width=10,stroke_fill=(0,0,0))
    d.text((x,yy0),t,font=f,fill=c,stroke_width=9,stroke_fill=(20,12,10))
tf=F(IB,34); tw=tf.getlength(tag)
d.rounded_rectangle((36,720-36-58,36+tw+34,720-36),radius=10,fill=(226,38,38),outline=(255,255,255),width=3)
d.text((36+17,720-36-29),tag,font=tf,fill='white',anchor='lm')
im.save(out,quality=93); print('saved',out)
