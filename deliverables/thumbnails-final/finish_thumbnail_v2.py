"""v2: calmer background (blur+dim except hero side), bigger high-contrast text on a dark band, arrow to subject.
usage: finish2.py in out L1 L2 TAG hero_x0(0-1) [ax ay] [wm_x wm_y wm_r]   (ax,ay in 1280x720 space)"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BI='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'; IB='/usr/share/fonts/opentype/inter/Inter-Black.otf'
a=sys.argv; src,out,l1,l2,tag=a[1:6]; hx=float(a[6]); arrow=tuple(map(int,a[7:11])) if len(a)>10 and a[7]!='-' else None
wm=list(map(int,a[11:14])) if len(a)>13 else None
im=Image.open(src).convert('RGB')
if wm:
    A=np.array(im).astype(float); H,W=A.shape[:2]; yy,xx=np.ogrid[:H,:W]; m=((xx-wm[0])**2+(yy-wm[1])**2)<=wm[2]**2
    for _ in range(600):
        B=A.copy(); B[1:-1,1:-1]=(A[:-2,1:-1]+A[2:,1:-1]+A[1:-1,:-2]+A[1:-1,2:])/4; A[m]=B[m]
    im=Image.fromarray(A.astype('uint8'))
import os
cl=float(os.environ.get('CROPL','0')); ct=float(os.environ.get('CROPT','0'))
w0,h0=im.size
if cl>0:
    nw=int(w0*(1-cl)); nh=int(nw*9/16); top=int((h0-nh)*ct)
    im=im.crop((int(w0*cl),top,int(w0*cl)+nw,top+nh))
im=im.resize((1280,720),Image.LANCZOS); W,H=im.size
im=ImageEnhance.Brightness(im).enhance(float(os.environ.get('BRIGHT','1.0')))
# background treatment: everything left of hero gets blurred, desaturated, dimmed (gradient mask)
bg=im.filter(ImageFilter.GaussianBlur(float(os.environ.get('BLUR','2.2')))); bg=ImageEnhance.Color(bg).enhance(0.85); bg=ImageEnhance.Brightness(bg).enhance(float(os.environ.get('BGDIM','0.72')))
mask=Image.linear_gradient('L').rotate(90,expand=True).resize((W,H))   # left=255? check
g=np.zeros((H,W),np.uint8); x0=int(hx*W)
for x in range(W): g[:,x]=255 if x<x0-120 else (0 if x>x0+40 else int(255*(x0+40-x)/160))
im=Image.composite(bg,im,Image.fromarray(g))
# hero pop: slight contrast/saturation boost on right
im=ImageEnhance.Contrast(im).enhance(1.08); im=ImageEnhance.Color(im).enhance(float(os.environ.get('SAT','1.15')))
d=ImageDraw.Draw(im)
F=lambda p,s: ImageFont.truetype(p,s)
def fit(t,mx,s):
    while F(BI,s).getlength(t)>mx and s>40: s-=4
    return s
s=min(fit(l1,620,150),fit(l2,620,150)); f=F(BI,s); x,y=34,18
for t,c,y0 in ((l1,(255,255,255),y),(l2,(255,214,0),y+int(s*1.0))):
    d.text((x+7,y0+9),t,font=f,fill=(0,0,0),stroke_width=13,stroke_fill=(0,0,0))
    d.text((x,y0),t,font=f,fill=c,stroke_width=11,stroke_fill=(0,0,0))
if arrow:
    p0=arrow[:2]; p1=arrow[2:]
    mx=(p0[0]+p1[0])/2+(p1[1]-p0[1])*0.25; my=(p0[1]+p1[1])/2-(p1[0]-p0[0])*0.25; pts=[]
    for i in range(41):
        t=i/40; pts.append(((1-t)**2*p0[0]+2*(1-t)*t*mx+t*t*p1[0],(1-t)**2*p0[1]+2*(1-t)*t*my+t*t*p1[1]))
    pts=pts[:-3]
    d.line(pts,fill=(0,0,0),width=24,joint='curve'); d.line(pts,fill=(255,214,0),width=14,joint='curve')
    ang=math.atan2(p1[1]-pts[-1][1],p1[0]-pts[-1][0]); L=46
    tri=[p1,(p1[0]-L*math.cos(ang-0.55),p1[1]-L*math.sin(ang-0.55)),(p1[0]-L*math.cos(ang+0.55),p1[1]-L*math.sin(ang+0.55))]
    d.polygon(tri,fill=(255,214,0),outline=(0,0,0),width=5)
tf=F(IB,36); tw=tf.getlength(tag)
d.rounded_rectangle((34,H-34-60,34+tw+36,H-34),radius=10,fill=(226,38,38),outline=(255,255,255),width=3)
d.text((34+18,H-34-30),tag,font=tf,fill='white',anchor='lm')
im.save(out,quality=93); print('saved',out)
