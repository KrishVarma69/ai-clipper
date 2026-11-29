import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
W='/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad'
FR=W+'/thumbref/frames/'
ANTON=W+'/ptt/fonts/Anton-Regular.ttf'; CINZEL=W+'/fonts/Cinzel.ttf'
INTERB='/usr/share/fonts/opentype/inter/Inter-Black.otf'; INTERS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
TW,TH=1280,720
def F(p,s): return ImageFont.truetype(p,s)

EPS={
 'pompeii':dict(bg='pom_erupt_clean.png',crop=(0,62,1920,1018),ep='04',name='POMPEII',year='79 AD',punch=('4 DAYS','LEFT'),count=('4','DAYS'),countsub='UNTIL VESUVIUS ERUPTS',genius=('OUTSMART','VESUVIUS'),word='VESUVIUS',subj=(0.55,0.32),acc=(255,120,40)),
 'titanic':dict(bg='tit_ship.png',crop=(0,60,1920,1040),ep='02',name='TITANIC',year='1912',punch=('IT WILL','SINK'),count='3,DAYS'.split(','),countsub='UNTIL THE ICEBERG',genius=('SAVE','EVERYONE'),word='ICEBERG',subj=(0.78,0.5),acc=(120,200,255)),
 'apollo':dict(bg='apo_earth.png',crop=(130,215,1920,1080),ep='07',name='APOLLO 13',year='1970',punch=('NO WAY','HOME?'),count=('200,000','MILES'),countsub='FROM HOME. OXYGEN: LEAKING',genius=('FIX IT','WITH TAPE'),word='STRANDED',subj=(0.6,0.3),acc=(255,210,60)),
}

def bg(e, dark=0.0, sat=1.0, blur=0):
    im=Image.open(FR+e['bg']).convert('RGB').crop(e['crop'])
    # cover 16:9
    w,h=im.size; r=TW/TH
    if w/h>r: nw=int(h*r); im=im.crop(((w-nw)//2,0,(w-nw)//2+nw,h))
    else: nh=int(w/r); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh))
    im=im.resize((TW,TH),Image.LANCZOS)
    if sat!=1: im=ImageEnhance.Color(im).enhance(sat)
    if dark: im=ImageEnhance.Brightness(im).enhance(1-dark)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return im

def vignette(im, strength=0.6):
    m=Image.new('L',(TW,TH),0); d=ImageDraw.Draw(m)
    d.ellipse((-TW*0.25,-TH*0.35,TW*1.25,TH*1.35),fill=255)
    m=m.filter(ImageFilter.GaussianBlur(140))
    dark=Image.new('RGB',(TW,TH),(0,0,0))
    return Image.composite(im,Image.blend(im,dark,strength),m)

def stroke_text(d,xy,txt,font,fill,sw=8,sc=(0,0,0),anchor='la',shadow=True):
    if shadow: d.text((xy[0]+6,xy[1]+8),txt,font=font,fill=(0,0,0,170),anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0,170))
    d.text(xy,txt,font=font,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sc)

def fit(txt,path,maxw,start):
    s=start
    while s>20 and F(path,s).getlength(txt)>maxw: s-=4
    return F(path,s)

def hero(base, cx, cy, r, expr='shock', glow=None, rim=(255,200,130)):
    """Giant 'you' character: black head with rim light, white eyes, red hoodie."""
    L=Image.new('RGBA',(TW,TH),(0,0,0,0)); d=ImageDraw.Draw(L)
    if glow:
        g=Image.new('RGBA',(TW,TH),(0,0,0,0)); gd=ImageDraw.Draw(g)
        gd.ellipse((cx-r*1.7,cy-r*1.9,cx+r*1.7,cy+r*1.3),fill=glow+(150,))
        L=Image.alpha_composite(L,g.filter(ImageFilter.GaussianBlur(r*0.45))); d=ImageDraw.Draw(L)
    # hoodie shoulders
    d.rounded_rectangle((cx-r*1.55,cy+r*0.78,cx+r*1.55,cy+r*3.2),radius=int(r*0.9),fill=(206,62,40))
    d.polygon([(cx-r*0.45,cy+r*0.8),(cx+r*0.45,cy+r*0.8),(cx,cy+r*1.35)],fill=(160,40,28))
    d.line((cx-r*0.2,cy+r*1.0,cx-r*0.25,cy+r*1.7),fill=(240,230,220),width=max(3,int(r*0.05)))
    d.line((cx+r*0.2,cy+r*1.0,cx+r*0.25,cy+r*1.7),fill=(240,230,220),width=max(3,int(r*0.05)))
    # rim light ring + head
    ring=Image.new('RGBA',(TW,TH),(0,0,0,0)); rd=ImageDraw.Draw(ring)
    rd.ellipse((cx-r-10,cy-r-10,cx+r+10,cy+r+10),fill=rim+(255,))
    L=Image.alpha_composite(L,ring.filter(ImageFilter.GaussianBlur(6))); d=ImageDraw.Draw(L)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(14,14,18))
    d.ellipse((cx-r+8-int(r*0.06),cy-r+8,cx+r-8,cy+r-8),fill=(18,18,24))
    ex=r*0.36; ey=cy-r*0.12
    if expr=='shock':
        for s in (-1,1):
            x=cx+s*ex; d.ellipse((x-r*0.2,ey-r*0.25,x+r*0.2,ey+r*0.25),fill='white')
            d.ellipse((x-r*0.06+s*r*0.02,ey-r*0.03,x+r*0.06+s*r*0.02,ey+r*0.09),fill=(10,10,10))
            d.arc((x-r*0.24,ey-r*0.62,x+r*0.24,ey-r*0.22),200,340,fill='white',width=max(4,int(r*0.06)))
        d.ellipse((cx-r*0.13,cy+r*0.36,cx+r*0.13,cy+r*0.66),fill='white')
        d.ellipse((cx+r*0.78,cy-r*0.55,cx+r*0.98,cy-r*0.25),fill=(120,200,255))
        d.polygon([(cx+r*0.79,cy-r*0.45),(cx+r*0.97,cy-r*0.45),(cx+r*0.88,cy-r*0.72)],fill=(120,200,255))
    else:  # determined / smart
        for s in (-1,1):
            x=cx+s*ex
            d.polygon([(x-r*0.2,ey-r*0.08+(r*0.08 if s<0 else 0)),(x+r*0.2,ey-r*0.08+(r*0.08 if s>0 else 0)),(x+r*0.16,ey+r*0.14),(x-r*0.16,ey+r*0.14)],fill='white')
            d.ellipse((x-r*0.05,ey,x+r*0.05,ey+r*0.1),fill=(10,10,10))
        d.arc((cx-r*0.28,cy+r*0.22,cx+r*0.28,cy+r*0.6),20,160,fill='white',width=max(4,int(r*0.07)))
    base.paste(L,(0,0),L)
    return base

def badge(d,x,y,scale=1.0,col=(255,214,64)):
    f=F(INTERB,int(30*scale)); t='∞ IQ'
    w=f.getlength(t)+36*scale
    d.rounded_rectangle((x,y,x+w,y+52*scale),radius=int(12*scale),fill=(12,12,16,235),outline=col,width=3)
    d.text((x+18*scale,y+26*scale),t,font=f,fill=col,anchor='lm')

def arrow(d,p0,p1,col='white',w=10):
    # curved arrow from p0 to p1
    pts=[]; mx=(p0[0]+p1[0])/2+ (p1[1]-p0[1])*0.25; my=(p0[1]+p1[1])/2-(p1[0]-p0[0])*0.25
    for i in range(31):
        t=i/30; x=(1-t)**2*p0[0]+2*(1-t)*t*mx+t*t*p1[0]; y=(1-t)**2*p0[1]+2*(1-t)*t*my+t*t*p1[1]; pts.append((x,y))
    d.line(pts,fill=(0,0,0),width=w+8,joint='curve'); d.line(pts,fill=col,width=w,joint='curve')
    a=math.atan2(p1[1]-pts[-4][1],p1[0]-pts[-4][0]); L=34
    tri=[p1,(p1[0]-L*math.cos(a-0.5),p1[1]-L*math.sin(a-0.5)),(p1[0]-L*math.cos(a+0.5),p1[1]-L*math.sin(a+0.5))]
    d.polygon(tri,fill=col,outline=(0,0,0))

# ---------- OPTIONS ----------
def optA(e):  # Shock face (Mr Wimpy / Jolly Bearimy style)
    im=bg(e,dark=0.05,sat=1.15).convert('RGBA'); im=vignette(im.convert('RGB'),0.45).convert('RGBA')
    hero(im,250,330,190,'shock')
    d=ImageDraw.Draw(im)
    f=fit(e['punch'][0],ANTON,640,150); f2=fit(e['punch'][1],ANTON,640,170)
    stroke_text(d,(1230,40),e['punch'][0],f,(255,255,255),sw=9,anchor='ra')
    stroke_text(d,(1230,40+f.size*1.02),e['punch'][1],f2,(255,214,40),sw=9,anchor='ra')
    sx,sy=e['subj']; arrow(d,(760,560),(int(sx*TW)+(-60 if sx>0.5 else 60),int(sy*TH)+40))
    badge(d,24,24)
    return im.convert('RGB')

def optB(e):  # Cinematic poster (Old Line Power premium)
    im=bg(e,dark=0.35,sat=0.75)
    im=vignette(im,0.7).convert('RGBA'); d=ImageDraw.Draw(im)
    gold=(232,190,110)
    d.rectangle((22,22,TW-22,TH-22),outline=gold+(255,),width=3); d.rectangle((34,34,TW-34,TH-34),outline=gold+(120,),width=1)
    band=Image.new('RGBA',(TW,TH),(0,0,0,0)); ImageDraw.Draw(band).rectangle((0,TH*0.53-130,TW,TH*0.53+120),fill=(0,0,0,150)); im=Image.alpha_composite(im,band.filter(ImageFilter.GaussianBlur(40))); d=ImageDraw.Draw(im)
    small=F(INTERS,24); d.text((TW/2,74),'INFINITE IQ IN HISTORY  ·  EPISODE '+e['ep'],font=small,fill=gold,anchor='mm')
    f=fit(e['name'],CINZEL,1000,190)
    # gold gradient title
    tl=Image.new('L',(TW,TH),0); ImageDraw.Draw(tl).text((TW/2,TH*0.53),e['name'],font=f,fill=255,anchor='mm')
    grad=Image.linear_gradient('L').resize((TW,TH)); top=Image.new('RGB',(TW,TH),(255,230,170)); bot=Image.new('RGB',(TW,TH),(196,140,60))
    goldimg=Image.composite(bot,top,grad)
    sh=Image.new('RGBA',(TW,TH),(0,0,0,0)); sh.putalpha(tl.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.8)))
    im=Image.alpha_composite(im,sh); im.paste(goldimg,(0,0),tl); d=ImageDraw.Draw(im)
    yf=F(CINZEL,40); d.text((TW/2,TH*0.53+f.size*0.62),'— '+e['year']+' —',font=yf,fill=(240,225,200),anchor='mm')
    d.text((TW/2,TH-78),'WHAT WOULD YOU DO?',font=F(INTERS,26),fill=(240,225,200),anchor='mm')
    return im.convert('RGB')

def optC(e):  # Countdown / danger
    im=bg(e,dark=0.25,sat=0.4); red=Image.new('RGB',(TW,TH),(150,10,10)); im=Image.blend(im,red,0.35)
    im=vignette(im,0.6).convert('RGBA'); d=ImageDraw.Draw(im)
    num,unit=e['count']
    fn=fit(num,ANTON,640,330); stroke_text(d,(70,40),num,fn,(255,255,255),sw=10)
    fu=F(ANTON,130); stroke_text(d,(80,40+fn.size*1.0),unit,fu,(255,60,50),sw=8)
    d.rectangle((80,40+fn.size*1.0+150,80+640,40+fn.size*1.0+150+52),fill=(0,0,0,210))
    d.text((96,40+fn.size*1.0+176),e['countsub'],font=fit(e['countsub'],INTERB,600,30),fill=(255,255,255),anchor='lm')
    hero(im,1040,400,160,'shock',rim=(255,90,70))
    badge(d:=ImageDraw.Draw(im),TW-170,24,col=(255,90,70))
    return im.convert('RGB')

def optD(e):  # Genius glow / blueprint
    im=bg(e,dark=0.3,sat=0.8).convert('RGBA'); d=ImageDraw.Draw(im)
    cyan=(90,220,255)
    for x in range(0,TW,64): d.line((x,0,x,TH),fill=cyan+(28,),width=1)
    for y in range(0,TH,64): d.line((0,y,TW,y),fill=cyan+(28,),width=1)
    sx,sy=e['subj']; cx,cy=int(sx*TW),int(sy*TH)
    for rr in (70,110): d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=cyan+(200,),width=3)
    d.line((cx-140,cy,cx-80,cy),fill=cyan,width=3); d.line((cx+80,cy,cx+140,cy),fill=cyan,width=3)
    hero(im,1020,420,175,'smart',glow=(60,190,255),rim=(150,230,255))
    d=ImageDraw.Draw(im)
    # infinity halo above head
    d.text((1020,170),'∞',font=F(INTERB,120),fill=(180,240,255),anchor='mm',stroke_width=4,stroke_fill=(20,80,120))
    a,b=e['genius']
    fa=fit(a,ANTON,640,130); fb=fit(b,ANTON,640,150)
    stroke_text(d,(60,60),a,fa,(255,255,255),sw=8)
    stroke_text(d,(60,60+fa.size*1.02),b,fb,cyan,sw=8)
    d.text((64,TH-60),'INFINITE IQ IN HISTORY',font=F(INTERB,30),fill=(220,245,255),anchor='lm')
    return im.convert('RGB')

def optE(e):  # Clean minimal (Simple History)
    im=bg(e,dark=0,sat=1.1).convert('RGBA'); d=ImageDraw.Draw(im)
    grad=Image.new('RGBA',(TW,TH),(0,0,0,0)); gd=ImageDraw.Draw(grad)
    for y in range(TH//2,TH): gd.line((0,y,TW,y),fill=(0,0,0,int(200*(y-TH/2)/(TH/2))))
    im=Image.alpha_composite(im,grad); d=ImageDraw.Draw(im)
    f=fit(e['word'],ANTON,900,170)
    d.text((60,TH-40),e['word'],font=f,fill=(255,255,255),anchor='ls')
    w=f.getlength(e['word']); d.rectangle((62,TH-34,62+w,TH-22),fill=(230,50,40))
    hero(im,1110,560,95,'shock')
    ImageDraw.Draw(im).text((60,40),'INFINITE IQ  ·  '+e['year'],font=F(INTERB,30),fill=(255,255,255),anchor='lm',stroke_width=3,stroke_fill=(0,0,0))
    return im.convert('RGB')

OPTS={'A':optA,'B':optB,'C':optC,'D':optD,'E':optE}
NAMES={'A':'A · Shock Face','B':'B · Cinematic Poster','C':'C · Countdown Danger','D':'D · Genius Blueprint','E':'E · Clean Minimal'}
if __name__=='__main__':
    out=W+'/thumbs/'
    rows=[]
    for k,fn in OPTS.items():
        tiles=[]
        for en,e in EPS.items():
            t=fn(e); t.save(f'{out}{k}_{en}.jpg',quality=92); tiles.append(t)
        rows.append((k,tiles))
    # comparison board: each row = one option, 3 episodes, like a channel grid
    tw,th=560,315; pad=24; lab=56
    B=Image.new('RGB',(pad+3*(tw+pad), len(rows)*(th+lab+pad)+pad),(15,15,18)); d=ImageDraw.Draw(B)
    for i,(k,tiles) in enumerate(rows):
        y=pad+i*(th+lab+pad); d.text((pad,y+lab/2),NAMES[k],font=F(INTERB,34),fill=(255,255,255),anchor='lm')
        for j,t in enumerate(tiles):
            tt=t.resize((tw,th),Image.LANCZOS); m=Image.new('L',(tw,th),0); ImageDraw.Draw(m).rounded_rectangle((0,0,tw,th),radius=18,fill=255)
            B.paste(tt,(pad+j*(tw+pad),y+lab),m)
    B.save(out+'compare_all.jpg',quality=88)
    print('ok')
