"""Tiny 8-bit renderer: palette sprites, 5x7 pixel font, drawing helpers. Low-res canvas, upscaled with nearest neighbour."""
import numpy as np
from PIL import Image, ImageDraw

PAL = {
 'K': (22, 22, 28), 'R': (205, 35, 45), 'r': (150, 30, 35), 'G': (235, 185, 60), 'W': (250, 250, 250),
 'D': (48, 48, 60), 'S': (215, 45, 45), 'B': (185, 125, 55), 'F': (225, 170, 125), 'A': (175, 178, 190),
 'N': (110, 70, 40), 'Y': (245, 215, 70), 'L': (200, 160, 90), 'O': (230, 120, 40), 'T': (90, 60, 30),
}

def sprite(rows, pal=PAL):
    h, w = len(rows), max(len(r) for r in rows)
    a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                a[y, x, :3] = pal[c]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')

def paste(canvas, spr, x, y, flip=False, scale=1):
    if flip: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1: spr = spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST)
    canvas.paste(spr, (int(round(x)), int(round(y))), spr)

# ---------- hero (14 x 24): Power Through Time fedora stick-man ----------
_HEAD = ["....KKKKKK....", "...KKKKKKKK...", "...RRRRRGRR...", ".KKKKKKKKKKKK.", "....KKKKKKK...",
         "....KKWKKWKK..", "....KKWKKWKK..", "....KKKKKKKK..", ".....KKKKKK..."]
_TORSO = ["....RRRRRR....", "...RRRRRRRR...", "..RRRRGGRRRR..", "..RRRGRRGRRR..", "..KRRRGGRRRK..",
          "..KRRRRRRRRK..", "...RRRRRRRR..."]
_LEGS = {
 'stand': ["....DDDDDD....", "....DD..DD....", "....DD..DD....", "....DD..DD....", "....DD..DD....",
           "....DD..DD....", "...SSS..SSS...", "...WWW..WWW..."],
 'run1': ["....DDDDDD....", "...DDD..DD....", "..DDD....DD...", ".DDD......DD..", ".DD.......DD..",
          "SSS.......DD..", "WWW......SSS..", ".........WWW.."],
 'run2': ["....DDDDDD....", ".....DDDD.....", ".....DDDD.....", "....DD.DD.....", "....DD..DD....",
          "....DD..DD....", "...SSS.SSS....", "...WWW.WWW...."],
 'jump': ["....DDDDDD....", "...DD...DD....", "..DD.....DD...", "..DD......DD..", ".SSS.....DD...",
          ".WWW....SSS...", "........WWW...", ".............."],
}
HERO = {k: sprite(_HEAD + _TORSO + v) for k, v in _LEGS.items()}
# arms-up "cheer" variant
_TORSO_UP = ["..K.RRRRRR.K..", "..KRRRRRRRRK..", "..RRRRGGRRRR..", "..RRRGRRGRRR..", "...RRRGGRRR...",
             "...RRRRRRRR...", "...RRRRRRRR..."]
HERO['cheer'] = sprite(_HEAD + _TORSO_UP + _LEGS['stand'])
WREATH = sprite(["..L.L.L.L.L...", ".LGLGLGLGLGL..", "LG.........GL."], {**PAL, 'L': (60, 150, 60), 'G': (120, 200, 80)})

def hero_pose(state, t):
    if state == 'run': return 'run1' if int(t * 10) % 2 == 0 else 'run2'
    return state

LEGION = sprite([".....RRRR.....", "....RRRRRR....", "....BBBBBB....", "...BBBBBBBB...", "...BFFFFFFB...",
                 "...BFKFFKFB...", "....FFFFFF....", ".....FFFF.....", "....AAAAAA....", "RRRAAAAAAAA...",
                 "RGRAAAAAAAAF..", "RGRrrrrrrrrF..", "RRRrrrrrrrr...", "RGRrrrrrrrr...", "RRR.rrrrrr....",
                 "....FF..FF....", "....FF..FF....", "....FF..FF....", "....FF..FF....", "...NNN..NNN..."])
GLAD = sprite(["....YYYYY.....", "...AAAAAAA....", "..AAAAAAAAA...", "..AKAKAKAKA...", "..AAKAKAKAA...",
               "...AAAAAAA....", "....FFFFF.....", "..FFFFFFFFFA..", ".RRRFFFFFFFA..", ".RGRFFFFFFFA..",
               ".RGRNNNNNNN...", ".RGRWWWWWWW...", ".RGRWWWWWWW...", ".RRR.WWWWW....", "....FF..FF....",
               "....AA..AA....", "....AA..AA....", "....FF..FF....", "...NNN..NNN..."])

# ---------- 5x7 pixel font ----------
_F = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01111 10000 10000 10000 10000 10000 01111",'D':"11110 10001 10001 10001 10001 10001 11110",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01111 10000 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"11111 00100 00100 00100 00100 00100 11111",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 10001 01010 00100 01010 10001 10001",
'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10011 10101 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00010 00100 01000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
'.':"00000 00000 00000 00000 00000 01100 01100",',':"00000 00000 00000 00000 01100 00100 01000",
':':"00000 01100 01100 00000 01100 01100 00000",'!':"00100 00100 00100 00100 00100 00000 00100",
'?':"01110 10001 00001 00010 00100 00000 00100",'-':"00000 00000 00000 11111 00000 00000 00000",
"'":"00100 00100 01000 00000 00000 00000 00000",'/':"00001 00010 00010 00100 01000 01000 10000",
'>':"01000 00100 00010 00001 00010 00100 01000",'+':"00000 00100 00100 11111 00100 00100 00000",
'x':"00000 00000 10001 01010 00100 01010 10001",'%':"11001 11010 00010 00100 01000 01011 10011",
' ':"00000 00000 00000 00000 00000 00000 00000",'*':"00000 10101 01110 11111 01110 10101 00000",
}
_FM = {k: np.array([[c == '1' for c in row] for row in v.split()], bool) for k, v in _F.items()}

def text_w(s, sc=1): return len(s) * 6 * sc - sc

def text(canvas, s, x, y, col=(255, 255, 255), sc=1, shadow=(0, 0, 0)):
    d = ImageDraw.Draw(canvas)
    for pass_, c, off in ((0, shadow, sc), (1, col, 0)):
        if c is None: continue
        cx = x
        for ch in s.upper():
            g = _FM.get(ch, _FM.get(ch.upper(), _FM[' ']))
            ys, xs = np.nonzero(g)
            for yy, xx in zip(ys, xs):
                X, Y = cx + xx * sc + off, y + yy * sc + off
                d.rectangle((X, Y, X + sc - 1, Y + sc - 1), fill=c)
            cx += 6 * sc

def ctext(canvas, s, y, col=(255, 255, 255), sc=1, W=None, shadow=(0, 0, 0)):
    W = W or canvas.width
    text(canvas, s, (W - text_w(s, sc)) // 2, y, col, sc, shadow)

def wrap(s, width_chars):
    out, line = [], ''
    for w in s.split():
        if len(line) + len(w) + (1 if line else 0) > width_chars: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    return out + ([line] if line else [])

def box(canvas, x0, y0, x1, y1, fill=(20, 20, 40), border=(255, 255, 255)):
    d = ImageDraw.Draw(canvas)
    d.rectangle((x0, y0, x1, y1), fill=border); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=(0, 0, 0))
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), fill=fill)

def lerp(a, b, u): return a + (b - a) * u
def seg(t, t0, t1): return min(1.0, max(0.0, (t - t0) / (t1 - t0)))
def arc(u, h): return -h * 4 * u * (1 - u)
