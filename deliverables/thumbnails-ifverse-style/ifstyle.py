"""Infinite IQ thumbnails, Ifverse-inspired: giant rim-lit stick-man head + 2-line punch text + glowing subject."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad/thumbs')
from zstyle import prep, cover, F, INTERB, INTERX
WHITE=(255,255,255); YEL=(255,212,48); RED=(232,44,44)
HOOD=(206,52,40); HOOD_D=(140,30,24); HOOD_L=(236,96,70)

def blur_layer(size, fn, r):
    L=Image.new('RGBA',size,(0,0,0,0)); fn(ImageDraw.Draw(L)); return L.filter(ImageFilter.GaussianBlur(r))

def head_figure(size, cx, cy, R, expr='smug', look=-1, rim=(255,170,80), rim2=(90,170,255)):
    """Returns RGBA layer (drawn at 2x then downsampled) with hood, shoulders, head, face."""
    S=2; w,h=size[0]*S,size[1]*S; cx,cy,R=cx*S,cy*S,R*S
    L=Image.new('RGBA',(w,h),(0,0,0,0))
    # back glow
    L=Image.alpha_composite(L,blur_layer((w,h),lambda d:d.ellipse((cx-R*1.25,cy-R*1.25,cx+R*1.25,cy+R*1.25),fill=rim+(170,)),R*0.35))
    d=ImageDraw.Draw(L)
    # shoulders / hoodie body
    d.rounded_rectangle((cx-R*1.85,cy+R*0.62,cx+R*1.85,h+R),radius=int(R*1.1),fill=HOOD)
    # hood down: bunched collar behind the neck
    d.ellipse((cx-R*1.15,cy+R*0.38,cx+R*1.15,cy+R*1.45),fill=HOOD_D)
    d.ellipse((cx-R*1.08,cy+R*0.42,cx+R*1.08,cy+R*1.35),fill=HOOD)
    d.chord((cx-R*0.8,cy+R*0.55,cx+R*0.8,cy+R*1.3),0,180,fill=HOOD_D)
    # drawstrings
    for sx in (-1,1):
        d.line((cx+sx*R*0.32,cy+R*1.02,cx+sx*R*0.36,cy+R*1.75),fill=(248,240,232),width=int(R*0.05))
        d.ellipse((cx+sx*R*0.36-R*0.04,cy+R*1.75-R*0.04,cx+sx*R*0.36+R*0.04,cy+R*1.75+R*0.04),fill=(248,240,232))
    # hoodie highlight (rim on shoulder)
    d.arc((cx-R*1.85,cy+R*0.62,cx+R*1.85,cy+R*2.9),200,250,fill=HOOD_L,width=int(R*0.06))
    # head with gradient sheen + crisp rim edge
    head=Image.new('RGBA',(w,h),(0,0,0,0)); hd=ImageDraw.Draw(head)
    hd.ellipse((cx-R-6,cy-R-6,cx+R+6,cy+R+6),fill=rim+(255,))
    L=Image.alpha_composite(L,head.filter(ImageFilter.GaussianBlur(5)))
    d=ImageDraw.Draw(L)
    d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(10,10,13))
    # second colour rim on opposite side
    side=-look
    d.arc((cx-R,cy-R,cx+R,cy+R),(0 if side>0 else 180)-60,(0 if side>0 else 180)+60,fill=rim2,width=int(R*0.035))
    # subtle sheen
    sheen=blur_layer((w,h),lambda g:g.ellipse((cx-R*0.75+look*R*0.2,cy-R*0.85,cx+R*0.2+look*R*0.2,cy-R*0.25),fill=(255,255,255,26)),R*0.12)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).ellipse((cx-R,cy-R,cx+R,cy+R),fill=255)
    L.paste(Image.alpha_composite(L,sheen),(0,0),m)
    d=ImageDraw.Draw(L)
    ex=R*0.36; ey=cy-R*0.08; o=look*R*0.18
    if expr=='smug':
        for sx in (-1,1):
            x=cx+sx*ex+o
            # half-lidded eye: white lower half-ellipse with flat lid
            d.chord((x-R*0.24,ey-R*0.17,x+R*0.24,ey+R*0.21),0,180,fill=WHITE)
            d.line((x-R*0.29,ey+R*0.0,x+R*0.29,ey-R*0.03),fill=WHITE,width=int(R*0.07))
            px=x+look*R*0.11; d.ellipse((px-R*0.065,ey+R*0.03,px+R*0.065,ey+R*0.16),fill=(10,10,13))
        # smirk
        mx=cx+o+R*0.05
        d.arc((mx-R*0.28,cy+R*0.12,mx+R*0.22,cy+R*0.5),25,140,fill=WHITE,width=int(R*0.065))
        # star glint on the eye nearest the viewer side
        gx=cx+(-look)*ex*0+o+ (-ex if look<0 else ex); gy=ey+R*0.05
        star(d,gx,gy,R*0.18,(255,240,190))
        L=Image.alpha_composite(L,blur_layer((w,h),lambda g:g.ellipse((gx-R*0.25,gy-R*0.25,gx+R*0.25,gy+R*0.25),fill=(255,220,140,150)),R*0.08))
        d=ImageDraw.Draw(L); star(d,gx,gy,R*0.16,(255,255,240))
    else:  # shock
        for sx in (-1,1):
            x=cx+sx*ex+o
            d.ellipse((x-R*0.19,ey-R*0.24,x+R*0.19,ey+R*0.24),fill=WHITE)
            px=x+look*R*0.06; d.ellipse((px-R*0.07,ey-R*0.02,px+R*0.07,ey+R*0.12),fill=(10,10,13))
            d.arc((x-R*0.22,ey-R*0.62,x+R*0.22,ey-R*0.24),205,335,fill=WHITE,width=int(R*0.05))
        d.ellipse((cx+o-R*0.12,cy+R*0.36,cx+o+R*0.12,cy+R*0.66),fill=WHITE)
    return L.resize(size,Image.LANCZOS)

def star(d,x,y,r,col):
    pts=[]
    for i in range(8):
        a=i*math.pi/4; rr=r if i%2==0 else r*0.22
        pts.append((x+rr*math.cos(a-math.pi/2),y+rr*math.sin(a-math.pi/2)))
    d.polygon(pts,fill=col)

def bokeh(im,n=26,seed=3,col=(255,200,140)):
    random.seed(seed); TW,TH=im.size
    L=Image.new('RGBA',(TW,TH),(0,0,0,0)); d=ImageDraw.Draw(L)
    for _ in range(n):
        x=random.randint(0,TW); y=random.randint(0,int(TH*0.7)); r=random.randint(6,22)
        d.ellipse((x-r,y-r,x+r,y+r),fill=col+(random.randint(25,70),))
    return Image.alpha_composite(im.convert('RGBA'),L.filter(ImageFilter.GaussianBlur(3))).convert('RGB')

def punch(d,x,y,l1,l2,maxw,size=118,align='l',c2=YEL):
    def fit(t,s):
        while s>40 and F(INTERB,s).getlength(t)>maxw: s-=4
        return F(INTERB,s)
    f1=fit(l1,size); f2=fit(l2,size); 
    s=min(f1.size,f2.size); f1=F(INTERB,s); f2=F(INTERB,s)
    for (t,f,c,yy) in ((l1,f1,WHITE,y),(l2,f2,c2,y+int(s*0.98))):
        ax=x if align=='l' else x-f.getlength(t)/2
        d.text((ax+5,yy+7),t,font=f,fill=(0,0,0,150))
        d.text((ax,yy),t,font=f,fill=c)
    return y+int(s*2.0)

def tag(d,x,y,text,size=30,fill=RED):
    f=F(INTERB,size); w=f.getlength(text)
    d.rounded_rectangle((x,y,x+w+28,y+size+18),radius=8,fill=fill)
    d.text((x+14,y+size*0.5+9),text,font=f,fill=WHITE,anchor='lm')

def make(ep, vertical=False):
    TW,TH=(1080,1920) if vertical else (1280,720)
    bg=cover(prep(ep),TW,TH,ep.get('vfocus',0.3) if vertical else ep.get('focus',0.5))
    bg=ImageEnhance.Color(bg).enhance(1.25)
    bg=ImageEnhance.Brightness(bg).enhance(ep.get('bright',0.78))
    # cinematic grade: darken edges + slight blur behind character for depth
    vg=Image.new('L',(TW,TH),0); ImageDraw.Draw(vg).ellipse((-TW*0.3,-TH*0.4,TW*1.1,TH*1.25),fill=255)
    vg=vg.filter(ImageFilter.GaussianBlur(160)); bg=Image.composite(bg,Image.blend(bg,Image.new('RGB',(TW,TH)),0.6),vg)
    bg=bokeh(bg,col=ep.get('bokeh',(255,200,140)))
    look=ep.get('look',-1)
    if not vertical:
        R=int(TH*0.29); cx=int(TW*ep.get('cx',0.76)); cy=int(TH*0.58)
    else:
        R=int(TW*0.3); cx=TW//2; cy=int(TH*0.6)
    fig=head_figure((TW,TH),cx,cy,R,ep.get('expr','smug'),look,rim=ep.get('rim',(255,170,80)),rim2=ep.get('rim2',(100,180,255)))
    im=Image.alpha_composite(bg.convert('RGBA'),fig).convert('RGB'); d=ImageDraw.Draw(im,'RGBA')
    l1,l2=ep['punch']
    if not vertical:
        punch(d,40,26,l1,l2,maxw=int(TW*0.5),size=124)
        tag(d,40,TH-80,ep['tag'])
    else:
        y=punch(d,TW//2,int(TH*0.11),l1,l2,maxw=int(TW*0.82),size=150,align='c')
        f=F(INTERB,40); w=f.getlength(ep['tag'])+28; tag(d,int((TW-w)/2),y+10,ep['tag'],size=40)
    return im
