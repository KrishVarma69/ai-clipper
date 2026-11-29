"""Infinite IQ thumbnail template: Ziro-History-style unified layout + black stick-man 'you' character."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W='/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad'
FR=W+'/thumbref/frames/'
INTERB='/usr/share/fonts/opentype/inter/Inter-Black.otf'; INTERX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def F(p,s): return ImageFont.truetype(p,s)
RED=(226,38,38); HOOD=(214,58,38); HOOD_D=(160,38,26)

def cover(im,TW,TH,focus=0.5):
    w,h=im.size; r=TW/TH
    if w/h>r: nw=int(h*r); x=int((w-nw)*focus); im=im.crop((x,0,x+nw,h))
    else: nh=int(w/r); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh))
    return im.resize((TW,TH),Image.LANCZOS)

def glow_layer(size,draw_fn,blur,alpha=255):
    L=Image.new('RGBA',size,(0,0,0,0)); draw_fn(ImageDraw.Draw(L)); return L.filter(ImageFilter.GaussianBlur(blur))

def character(base, cx, top, s, pose='panic', look=1, rim=(255,205,140)):
    """Half-body black stick man in red hoodie. cx: centre x, top: top of head, s: head radius."""
    TW,TH=base.size; L=Image.new('RGBA',(TW,TH),(0,0,0,0)); d=ImageDraw.Draw(L)
    hy=top+s  # head centre
    sh_y=hy+s*1.05
    # torso (hoodie)
    body=[(cx-s*1.15,sh_y+s*0.25),(cx+s*1.15,sh_y+s*0.25),(cx+s*1.45,TH+40),(cx-s*1.45,TH+40)]
    d.polygon(body,fill=HOOD); d.ellipse((cx-s*1.2,sh_y-s*0.15,cx+s*1.2,sh_y+s*0.75),fill=HOOD)
    d.polygon([(cx-s*0.42,sh_y),(cx+s*0.42,sh_y),(cx,sh_y+s*0.6)],fill=HOOD_D)
    for sx in (-1,1): d.line((cx+sx*s*0.18,sh_y+s*0.2,cx+sx*s*0.22,sh_y+s*0.95),fill=(245,235,225),width=max(3,int(s*0.06)))
    aw=max(8,int(s*0.26))  # arm thickness (stick arms are black)
    def arm(p0,p1,p2):
        d.line([p0,p1,p2],fill=(14,14,18),width=aw,joint='curve')
        d.ellipse((p2[0]-aw*0.9,p2[1]-aw*0.9,p2[0]+aw*0.9,p2[1]+aw*0.9),fill=(14,14,18))
    if pose=='panic':   # both hands on head
        for sx in (-1,1):
            arm((cx+sx*s*1.0,sh_y+s*0.4),(cx+sx*s*1.75,hy+s*0.2),(cx+sx*s*0.95,hy-s*0.45))
    elif pose=='point':  # pointing at danger on side `look`
        arm((cx-look*s*1.0,sh_y+s*0.45),(cx-look*s*1.35,sh_y+s*1.3),(cx-look*s*0.8,sh_y+s*1.9))
        arm((cx+look*s*1.0,sh_y+s*0.35),(cx+look*s*1.9,sh_y-s*0.1),(cx+look*s*2.7,hy-s*0.2))
    elif pose=='think':
        arm((cx-s*1.0,sh_y+s*0.45),(cx-s*1.3,sh_y+s*1.3),(cx-s*0.6,sh_y+s*1.7))
        arm((cx+s*1.0,sh_y+s*0.4),(cx+s*1.2,sh_y+s*0.9),(cx+s*0.55,hy+s*0.75))
    # rim light
    base_rgba=Image.alpha_composite(base.convert('RGBA'),glow_layer((TW,TH),lambda g:g.ellipse((cx-s-14,hy-s-14,cx+s+14,hy+s+14),fill=rim+(255,)),9))
    base.paste(base_rgba.convert('RGB'))
    d.ellipse((cx-s-4,hy-s-4,cx+s+4,hy+s+4),fill=rim)
    d.ellipse((cx-s,hy-s,cx+s,hy+s),fill=(14,14,18))
    # face
    ex=s*0.36; ey=hy-s*0.1; o=look*s*0.06
    if pose in ('panic','point'):
        for sx in (-1,1):
            x=cx+sx*ex+o
            d.ellipse((x-s*0.21,ey-s*0.27,x+s*0.21,ey+s*0.27),fill='white')
            d.ellipse((x-s*0.065+look*s*0.07,ey-s*0.02,x+s*0.065+look*s*0.07,ey+s*0.11),fill=(10,10,10))
            d.line((x-s*0.2,ey-s*0.45-sx*s*0.06,x+s*0.2,ey-s*0.45+sx*s*0.06),fill='white',width=max(4,int(s*0.07)))
        d.ellipse((cx-s*0.14+o,hy+s*0.36,cx+s*0.14+o,hy+s*0.68),fill='white')
        d.ellipse((cx+s*0.62,hy-s*0.62,cx+s*0.82,hy-s*0.3),fill=(130,205,255))
        d.polygon([(cx+s*0.63,hy-s*0.52),(cx+s*0.81,hy-s*0.52),(cx+s*0.72,hy-s*0.8)],fill=(130,205,255))
    else:
        for sx in (-1,1):
            x=cx+sx*ex+o
            d.ellipse((x-s*0.17,ey-s*0.14,x+s*0.17,ey+s*0.14),fill='white')
            d.ellipse((x-s*0.06+look*s*0.05,ey-s*0.04,x+s*0.06+look*s*0.05,ey+s*0.08),fill=(10,10,10))
            d.line((x-s*0.2,ey-s*0.32+sx*s*0.05,x+s*0.2,ey-s*0.32-sx*s*0.05),fill='white',width=max(4,int(s*0.07)))
        d.arc((cx-s*0.25+o,hy+s*0.25,cx+s*0.25+o,hy+s*0.55),200,340,fill='white',width=max(4,int(s*0.07)))
    base.paste(L,(0,0),L)

def label(d,x,y,text,font,pad=(18,8),fill=(10,10,10),fg='white'):
    w=font.getlength(text); a,dsc=font.getmetrics()
    d.rectangle((x,y,x+w+pad[0]*2,y+a+pad[1]*2-int(a*0.18)),fill=fill)
    d.text((x+pad[0],y+pad[1]-int(a*0.12)),text,font=font,fill=fg)
    return y+a+pad[1]*2-int(a*0.18)

def red_glow(im,shape_fn,blur=18):
    """Ziro-style glowing red highlight on the subject."""
    TW,TH=im.size; m=Image.new('L',(TW,TH),0); shape_fn(ImageDraw.Draw(m))
    tint=Image.new('RGB',(TW,TH),RED)
    out=Image.composite(Image.blend(im,tint,0.55),im,m)
    edge=m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
    glow=Image.new('RGBA',(TW,TH),(255,70,60,0)); glow.putalpha(edge.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,v*3)))
    out=Image.alpha_composite(out.convert('RGBA'),glow); ImageDraw.Draw(out)
    o2=Image.new('RGBA',(TW,TH),(0,0,0,0)); o2.putalpha(edge.point(lambda v:255 if v>40 else 0)); 
    white=Image.new('RGBA',(TW,TH),(255,235,230,255)); white.putalpha(edge.point(lambda v:230 if v>40 else 0))
    return Image.alpha_composite(out,white).convert('RGB')

def arrow(d,p0,p1,col='white',w=9):
    mx=(p0[0]+p1[0])/2+(p1[1]-p0[1])*0.3; my=(p0[1]+p1[1])/2-(p1[0]-p0[0])*0.3; pts=[]
    for i in range(31):
        t=i/30; pts.append(((1-t)**2*p0[0]+2*(1-t)*t*mx+t*t*p1[0],(1-t)**2*p0[1]+2*(1-t)*t*my+t*t*p1[1]))
    d.line(pts,fill=(0,0,0),width=w+6,joint='curve'); d.line(pts,fill=col,width=w,joint='curve')
    a=math.atan2(p1[1]-pts[-5][1],p1[0]-pts[-5][0]); L=30
    d.polygon([p1,(p1[0]-L*math.cos(a-0.5),p1[1]-L*math.sin(a-0.5)),(p1[0]-L*math.cos(a+0.5),p1[1]-L*math.sin(a+0.5))],fill=col,outline=(0,0,0))

def fitf(txt,path,maxw,start):
    sz=start
    while sz>24 and F(path,sz).getlength(txt)>maxw: sz-=2
    return F(path,sz)

def prep(ep):
    src=Image.open(FR+ep['bg']).convert('RGB')
    if ep.get('glow'): src=red_glow(src,lambda dd:[dd.polygon(p,fill=255) for p in ep['glow']])
    src=src.crop(ep.get('crop',(0,62,1920,1018)))
    if ep.get('mirror'): src=src.transpose(Image.FLIP_LEFT_RIGHT)
    return src

def make(ep, vertical=False):
    TW,TH=(1080,1920) if vertical else (1280,720)
    im=cover(prep(ep),TW,TH,ep.get('focus',0.5))
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.08)
    if not vertical:
        character(im, int(TW*ep.get('cx',0.81)), int(TH*0.29), int(TH*0.2), ep.get('pose','panic'), ep.get('look',-1))
        d=ImageDraw.Draw(im)
        y=label(d,28,28,ep['name'],fitf(ep['name'],INTERB,700,92))
        y=label(d,28,y+12,ep['date'],F(INTERX,40),pad=(14,6))
        hf=F(INTERB,50); hw=hf.getlength(ep['hook'])
        label(d,28,TH-28-80,ep['hook'],hf,pad=(18,10),fill=RED)
        d.text((TW-22,TH-20),'\u221e INFINITE IQ',font=F(INTERB,26),fill=(255,255,255),anchor='rs',stroke_width=3,stroke_fill=(0,0,0))
    else:
        character(im, TW//2, int(TH*0.50), int(TH*0.115), ep.get('pose','panic'), ep.get('look',-1))
        d=ImageDraw.Draw(im)
        f=fitf(ep['name'],INTERB,860,120); w=f.getlength(ep['name'])
        y=label(d,int((TW-w-36)/2),int(TH*0.11),ep['name'],f)
        f2=F(INTERX,52); w2=f2.getlength(ep['date']); y=label(d,int((TW-w2-28)/2),y+14,ep['date'],f2,pad=(14,6))
        hf=F(INTERB,62); hw=hf.getlength(ep['hook']); label(d,int((TW-hw-36)/2),y+22,ep['hook'],hf,pad=(18,10),fill=RED)
    return im
