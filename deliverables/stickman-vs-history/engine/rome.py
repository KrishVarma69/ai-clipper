"""Stickman vs. History, Ep 1: Ancient Rome. Every scene is a function of its local time t.
Each returns a 320x180 world frame plus the hero's screen x, the fact on screen and the level label."""
import math, random
from PIL import Image, ImageDraw
from px import *

W, H, GY = 320, 180, 148          # canvas and ground line
SKY0, SKY1 = (110, 180, 245), (190, 225, 255)

def sky(img, top=SKY0, bot=SKY1):
    d = ImageDraw.Draw(img)
    for y in range(H):
        u = y / H; d.line((0, y, W, y), fill=tuple(int(lerp(a, b, u)) for a, b in zip(top, bot)))

def clouds(img, cam, k=0.2):
    d = ImageDraw.Draw(img)
    for i in range(8):
        x = (i * 140 - cam * k) % 460 - 70; y = 18 + (i * 37) % 40
        for dx, dy, w in ((0, 4, 30), (8, 0, 18), (18, 2, 16)):
            d.rectangle((x + dx, y + dy, x + dx + w, y + dy + 7), fill=(250, 250, 255))

def hills(img, cam):
    d = ImageDraw.Draw(img)
    for i in range(10):                        # far city: white houses, red roofs
        x = (i * 70 - cam * 0.35) % 700 - 60
        d.rectangle((x, 104, x + 34, 128), fill=(235, 225, 205)); d.polygon((x - 3, 104, x + 17, 94, x + 37, 104), fill=(190, 80, 50))
        d.rectangle((x + 6, 112, x + 11, 120), fill=(120, 100, 80)); d.rectangle((x + 22, 112, x + 27, 120), fill=(120, 100, 80))
    for i in range(14):                        # cypress trees
        x = (i * 53 - cam * 0.5) % 740 - 40
        d.ellipse((x, 96, x + 9, 132), fill=(40, 100, 55)); d.ellipse((x + 2, 100, x + 6, 128), fill=(55, 125, 65))
    d.rectangle((0, 128, W, GY), fill=(120, 175, 90))

def road(img, cam, x0=-10**5, x1=10**5, y=GY):
    d = ImageDraw.Draw(img)
    a, b = max(x0 - cam, -20), min(x1 - cam, W + 20)
    if b <= a: return
    d.rectangle((a, y, b, H), fill=(150, 140, 125))
    for row, yy in enumerate(range(y, H, 8)):
        off = (row % 2) * 8
        wx = math.floor((cam + a - off) / 16) * 16 + off
        while wx - cam < b:
            X = wx - cam
            if X + 14 > a: d.rectangle((max(X, a), yy + 1, min(X + 14, b), yy + 6), fill=(175, 165, 145))
            wx += 16
    d.line((a, y, b, y), fill=(205, 195, 175))

def block(img, x, y, used=False):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + 15, y + 15), fill=(120, 60, 30)); d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=(200, 110, 60) if not used else (130, 90, 70))
    if not used:  # little amphora icon
        d.rectangle((x + 6, y + 3, x + 9, y + 4), fill=(250, 230, 190)); d.ellipse((x + 4, y + 5, x + 11, y + 12), fill=(250, 230, 190))
        d.point((x + 7, y + 13), fill=(250, 230, 190))

def coin(img, x, y, t):
    d = ImageDraw.Draw(img); w = abs(math.cos(t * 9)) * 3 + 0.6
    d.ellipse((x - w, y - 4, x + w, y + 4), fill=(225, 230, 240), outline=(140, 145, 160))

def hero(img, x, y, state='stand', t=0, face=1, wreath=False, blink=False):
    """x = centre, y = feet."""
    if blink and int(t * 12) % 2: return
    spr = HERO[hero_pose(state, t)]
    paste(img, spr, x - 7, y - 24, flip=face < 0)
    if wreath: paste(img, WREATH, x - 7, y - 26, flip=face < 0)

def bang(img, x, y, ch='!'):
    box(img, x - 5, y - 6, x + 5, y + 6, fill=(255, 220, 60), border=(255, 255, 255)); text(img, ch, x - 2, y - 3, (180, 20, 20), shadow=None)

def portal(img, x, y, t, r=26):
    d = ImageDraw.Draw(img)
    for i in range(6, 0, -1):
        rr = r * i / 6 + math.sin(t * 8 + i) * 1.5
        if rr < 1.5: continue
        c = (120 + i * 20, 40 + i * 15, 200 + i * 9) if i % 2 else (40, 220, 255)
        d.ellipse((x - rr * .7, y - rr, x + rr * .7, y + rr), outline=c, width=2)

def dust(img, x, y, u):
    d = ImageDraw.Draw(img)
    for k in (-1, 1):
        for j in range(3):
            px_, py = x + k * (4 + u * 14 + j * 3), y - 2 - j * 2 * (1 - u)
            d.rectangle((px_, py, px_ + 1, py + 1), fill=(230, 220, 200))

def legion(img, x, y, face=-1, t=0, dazed=False):
    paste(img, LEGION, x - 7, y - 20, flip=face > 0)
    d = ImageDraw.Draw(img); sx = x + (-9 if face < 0 else 8)
    d.line((sx, y - 30, sx, y - 2), fill=(120, 80, 40)); d.polygon((sx - 2, y - 30, sx, y - 35, sx + 2, y - 30), fill=(200, 200, 210))
    if dazed:
        for k in range(3):
            a = t * 6 + k * 2.1; text(img, '*', int(x + math.cos(a) * 8) - 2, int(y - 26 + math.sin(a) * 3), (255, 230, 60), shadow=None)

# ------------------------------------------------------------------ scenes
def S0_open(t):   # 7 s: glitch -> portal -> hero drops into Rome
    img = Image.new('RGB', (W, H)); fact = None
    if t < 1.2:
        rnd = random.Random(int(t * 20)); d = ImageDraw.Draw(img)
        for _ in range(140):
            x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.choice([(40, 40, 60), (90, 30, 120), (30, 200, 240), (15, 15, 20)])
            d.rectangle((x, y, x + rnd.randrange(2, 30), y + 1), fill=c)
        return dict(img=img, hx=160)
    sky(img); clouds(img, t * 10); hills(img, 0); road(img, 0)
    if t < 3.4: portal(img, 150, 56, t, r=min(26, (t - 1.2) * 30))
    if t < 2.4: hy, st = None, 'jump'
    elif t < 3.0: hy, st = lerp(56, GY, seg(t, 2.4, 3.0) ** 2), 'jump'
    elif t < 3.25: hy, st = GY + arc(seg(t, 3.0, 3.25), 6), 'jump'
    else: hy, st = GY, 'stand'
    face = 1
    if 3.6 < t < 4.2: face = -1
    if hy is not None: hero(img, 150, hy, st, t, face)
    if 3.0 < t < 3.5: dust(img, 150, GY, seg(t, 3.0, 3.5))
    if 3.5 < t < 4.6: bang(img, 150, 108, '?')
    if t > 4.4:
        u = seg(t, 4.4, 4.9); y = int(lerp(-40, 26, u))
        box(img, 52, y - 6, 268, y + 40, fill=(160, 25, 35), border=(240, 190, 60))
        ctext(img, 'STICKMAN', y, (255, 255, 255), 2); ctext(img, 'VS. HISTORY', y + 17, (250, 205, 70), 2)
    if t > 5.2: ctext(img, 'EPISODE 1', 92, (255, 255, 255))
    return dict(img=img, hx=150, fact=fact)

def card(title, sub, t):
    img = Image.new('RGB', (W, H), (8, 8, 14))
    ctext(img, title, 62, (255, 255, 255), 2); ctext(img, sub, 88, (250, 205, 70), 1)
    paste(img, HERO['stand'], 138, 112); text(img, 'X 3', 156, 124)
    return dict(img=img, hx=160)

def S1_card(t): return card('LEVEL 1-1', 'ANCIENT ROME . 80 AD', t)

# street: block at 262, legionary patrol, then a road stretch
def S2_street(t):   # 20 s
    # hero x timeline
    if t < 3: hx = lerp(60, 240, t / 3); hy = GY; st = 'run'
    elif t < 4: u = seg(t, 3, 4); hx = lerp(240, 268, u); hy = GY + arc(u, 34); st = 'jump'
    elif t < 7: hx = lerp(268, 430, seg(t, 4, 7)); hy = GY; st = 'run'
    elif t < 7.8: u = seg(t, 7, 7.8); hx = lerp(430, 511, u); hy = lerp(GY, GY - 20, u) + arc(u, 30); st = 'jump'
    elif t < 9.2: u = seg(t, 7.8, 9.2); hx = lerp(511, 600, u); hy = lerp(GY - 20, GY, u) + arc(u, 50); st = 'jump'
    elif t < 16: hx = lerp(600, 960, seg(t, 9.2, 16)); hy = GY; st = 'run'
    elif t < 17: u = seg(t, 16, 17); hx = lerp(960, 1040, u); hy = GY + arc(u, 46); st = 'jump'
    else: hx = lerp(1040, 1140, seg(t, 17, 19)); hy = GY; st = 'run' if t < 19 else 'cheer'
    cam = max(0, min(hx - 120, 1300 - W))
    img = Image.new('RGB', (W, H)); sky(img); clouds(img, cam); hills(img, cam); road(img, cam)
    block(img, 262 - cam, 92, used=t > 3.5)
    if 3.5 < t < 4.4: coin(img, 270 - cam, 86 - seg(t, 3.5, 4.0) * 22 + seg(t, 4.0, 4.4) * 10, t)
    # patrol legionary near 470; bounced at 7.8 -> dazed
    lx = 620 - (t * 14 if t < 7.8 else 7.8 * 14)
    legion(img, lx - cam, GY, -1, t, dazed=t > 7.8)
    for k, bx in enumerate((990, 1010)): legion(img, bx - cam, GY, -1, t)
    hero(img, hx - cam, hy, st, t, 1)
    fact = None
    if 4.0 < t < 8.5: fact = "DENARIUS: ROME'S EVERYDAY SILVER COIN."
    if 10 < t < 15.5: fact = 'ROMAN ROADS: MORE THAN 80,000 KM WERE PAVED.'
    return dict(img=img, hx=hx - cam, fact=fact, label='1-1 THE STREETS' if t < 2.5 else None)
S2_SFX = [(3.5, 'coin'), (3.0, 'jump'), (7.0, 'jump'), (7.8, 'bounce'), (16, 'jump'), (19, 'yay')]

def aqueduct(img, cam, t):
    d = ImageDraw.Draw(img)
    def cy(x): return 66 + (x - 250) * 0.012          # gentle slope down to the right
    stone, light = (215, 190, 140), (240, 220, 175)
    for ax in range(250, 701, 40):                     # piers + arch spandrels (background shows through)
        X = ax - cam; top = cy(ax) + 7; bottom = H if 300 < ax < 640 else GY
        d.rectangle((X - 4, top, X + 4, bottom), fill=stone); d.line((X - 4, top, X - 4, bottom), fill=light)
        d.polygon((X - 14, top + 9, X - 4, top + 9, X - 4, top + 20), fill=stone)
        d.polygon((X + 4, top + 9, X + 14, top + 9, X + 4, top + 20), fill=stone)
    for x in range(250, 700, 2):                       # arcade band under the channel
        X = x - cam; d.rectangle((X, cy(x) + 7, X + 2, cy(x) + 16), fill=stone)
    for x in range(250, 700, 2):                       # water channel
        X = x - cam; y = cy(x)
        d.rectangle((X, y, X + 2, y + 7), fill=(180, 155, 110))
        d.rectangle((X, y + 1, X + 2, y + 4), fill=(70, 150, 230) if (x // 6 + int(t * 10)) % 3 else (150, 210, 255))
    return cy

def S3_aqueduct(t):   # 25 s
    cam_target = 0; fact = None; blink = False; face = 1
    if t < 3: hx, hy, st = lerp(80, 280, t / 3), GY, 'run'
    elif t < 3.4: hx, hy, st = 284, GY, 'stand'
    elif t < 4.1: u = seg(t, 3.4, 4.1); hx, hy, st = lerp(284, 340, u), GY + arc(u * .5, 30), 'jump'
    elif t < 4.7: hx, hy, st = 340, GY - 30, 'jump'   # freeze-frame over the gap
    elif t < 6.2: u = seg(t, 4.7, 6.0); hx, hy, st = 340 + u * 10, GY - 30 + u * u * 120, 'jump'
    elif t < 7.5: hx, hy, st, blink = 200, GY, 'stand', True
    elif t < 9: hx, hy, st = 200 + seg(t, 7.5, 9) * 40, GY, 'run' if t < 8.6 else 'stand'
    elif t < 11.5: hx, hy, st = 241, lerp(GY, 66, seg(t, 9, 11.5)), 'jump'
    elif t < 13: hx, hy, st = 252, 66, 'stand'
    elif t < 19: u = seg(t, 13, 19); u = u * u * (3 - 2 * u); hx = lerp(252, 690, u); hy = 66 + (hx - 250) * 0.012; st = 'jump'
    elif t < 20.4: u = seg(t, 19, 20.4); hx, hy, st = lerp(690, 760, u), lerp(71, GY, u) + arc(u, 30), 'jump'
    elif t < 22.5: hx, hy, st = 760, GY, 'cheer'
    else: hx, hy, st = lerp(760, 900, seg(t, 22.5, 25)), GY, 'run'
    cam = max(0, min(hx - 140, 1000 - W))
    img = Image.new('RGB', (W, H)); sky(img); clouds(img, cam); hills(img, cam)
    d = ImageDraw.Draw(img)
    d.rectangle((300 - cam, GY, 620 - cam, H), fill=(80, 130, 190))       # valley + river
    d.rectangle((300 - cam, 168, 620 - cam, H), fill=(60, 110, 200))
    road(img, cam, -10, 300); road(img, cam, 620, 1100)
    aqueduct(img, cam, t)
    for y in range(70, GY, 6): d.line((236 - cam, y, 246 - cam, y), fill=(130, 90, 50))  # ladder
    d.line((236 - cam, 66, 236 - cam, GY), fill=(130, 90, 50)); d.line((246 - cam, 66, 246 - cam, GY), fill=(130, 90, 50))
    if hy < H + 30: hero(img, hx - cam, hy, st, t, face, blink=blink)
    if 4.1 < t < 4.7: bang(img, hx - cam, hy - 34)
    if 5.2 < t < 7.0: ctext(img, '-1 LIFE', 70, (255, 80, 80), 2)
    if 7.8 < t < 9.2: bang(img, hx - cam, GY - 34); text(img, '>', int(236 - cam) - 2, int(GY - 50 + math.sin(t * 10) * 2), (255, 230, 60))
    if 13 < t < 19:
        for k in range(5):
            sx = hx - cam - 8 - k * 4; d.rectangle((sx, hy - 3 - (k % 2) * 3, sx + 1, hy - 2 - (k % 2) * 3), fill=(200, 235, 255))
        fact = 'AQUEDUCTS: WATER FLOWED BY GRAVITY ALONE, DOWN A VERY GENTLE SLOPE.'
    if 20.2 < t < 20.8: dust(img, hx - cam, GY, seg(t, 20.2, 20.8))
    return dict(img=img, hx=hx - cam, fact=fact, label='1-2 THE AQUEDUCT' if t < 2.5 else None)
S3_SFX = [(3.0, 'skid'), (3.4, 'jump'), (4.7, 'fall'), (6.0, 'lose'), (9.0, 'climb'), (13, 'slide'), (19, 'jump'), (20.4, 'splash'), (20.6, 'yay')]

# top-down Circus Maximus crossing
LANES = [(150, 1, 70, 0), (124, -1, 95, 40), (98, 1, 120, 90), (72, -1, 85, 10)]   # y, dir, speed, phase
def chariot_xs(lane, t):
    y, dr, sp, ph = LANES[lane]; xs = []
    for k in range(3):
        x = (ph + k * 150 + sp * t) % 450 - 60
        xs.append(x if dr > 0 else W - x)
    return xs

def top_hero(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.ellipse((x - 6, y - 3, x + 6, y + 5), fill=(205, 35, 45))      # shoulders
    d.ellipse((x - 6, y - 7, x + 6, y + 5), fill=(22, 22, 28))       # hat brim
    d.ellipse((x - 4, y - 5, x + 4, y + 3), fill=(205, 35, 45)); d.ellipse((x - 3, y - 4, x + 3, y + 2), fill=(30, 30, 36))
    d.point((x + 3, y - 1), fill=(235, 185, 60))

def top_chariot(img, x, y, dr, t):
    d = ImageDraw.Draw(img); f = 1 if dr > 0 else -1
    hx0 = x + 6 * f
    for k in (-3, 3): d.rectangle((hx0, y + k - 2, hx0 + 14 * f, y + k + 1) if f > 0 else (hx0 + 14 * f, y + k - 2, hx0, y + k + 1), fill=(130, 80, 40))
    d.rectangle((x - 10, y - 7, x + 6, y + 7) if f > 0 else (x - 6, y - 7, x + 10, y + 7), fill=(185, 40, 40))
    d.rectangle((x - 8, y - 5, x + 4, y + 5) if f > 0 else (x - 4, y - 5, x + 8, y + 5), fill=(235, 185, 60))
    d.ellipse((x - 5, y - 3, x + 1, y + 3) if f > 0 else (x - 1, y - 3, x + 5, y + 3), fill=(185, 125, 55))

def S4_circus(t):   # 16 s
    img = Image.new('RGB', (W, H), (215, 185, 130)); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 30), fill=(150, 120, 90))                      # stands
    rnd = random.Random(3)
    for i in range(500):
        x, y = rnd.randrange(W), rnd.randrange(2, 26)
        c = rnd.choice([(230, 60, 60), (250, 250, 250), (60, 90, 200), (240, 200, 60), (90, 160, 90)])
        if (i + int(t * 6)) % 7: d.point((x, y + (1 if (i + int(t * 8)) % 5 == 0 else 0)), fill=c)
    d.rectangle((0, 30, W, 58), fill=(200, 175, 125))                    # spina strip (finish)
    d.rectangle((20, 40, 300, 48), fill=(170, 150, 120))
    for ox in (60, 160, 260): d.polygon((ox - 3, 48, ox, 30, ox + 3, 48), fill=(230, 220, 200))   # obelisks
    for y, *_ in LANES: d.line((0, y + 13, W, y + 13), fill=(195, 165, 115))
    d.rectangle((0, 163, W, H), fill=(110, 165, 85))                     # start grass
    # plan hops: lane 0 and 1 by hops, ride lane-2 chariot, wrap, drop into lane 3, finish
    hops = [2.5, 4.4]; ride0 = 6.2
    rx = None
    if t < hops[0]: hy = 170
    elif t < hops[1]: hy = 150 if t > hops[0] + .15 else lerp(170, 150, seg(t, hops[0], hops[0] + .15))
    elif t < ride0: hy = 124 if t > hops[1] + .15 else lerp(150, 124, seg(t, hops[1], hops[1] + .15))
    else: hy = 98
    hx = 160
    # chariots, but make sure nothing hits our hero: hide chariot overlapping hero lane before ride
    for li in range(4):
        y, dr, sp, ph = LANES[li]
        for x in chariot_xs(li, t):
            if li in (0, 1, 3) and abs(x - 160) < 24 and abs(hy - y) < 14: continue
            if li == 2 and t >= ride0: continue
            top_chariot(img, x, y, dr, t)
    if t >= ride0:   # riding lane 2: carried right, wraps around the screen edge back to centre
        u = t - ride0
        cx = (160 + 120 * u) % (W + 40) if u < 3.0 else 160 + 120 * (u - 3.0)
        cx = cx if cx <= W + 20 else cx - (W + 40)
        top_chariot(img, cx, 98, 1, t)
        if u < 3.0: hx = cx
        else:
            hx = 160
            hy = lerp(98, 72, seg(u, 3.0, 3.2)) if u < 3.6 else lerp(72, 44, seg(u, 3.6, 3.8))
    top_hero(img, hx, hy - 1, t)
    fact = 'CIRCUS MAXIMUS: CHARIOT RACES COULD DRAW AROUND 150,000 FANS.' if 7 < t < 15 else None
    if 10.0 < t < 11.6: ctext(img, 'SAFE!', 66, (255, 255, 255), 2)
    if 11.6 < t < 15: ctext(img, 'LAP BONUS +5000', 66, (250, 205, 70), 1)
    return dict(img=img, hx=hx, fact=fact, label='1-3 CIRCUS MAXIMUS' if t < 2.5 else None)
S4_SFX = [(2.5, 'hop'), (4.4, 'hop'), (6.2, 'hop'), (6.4, 'zoom'), (7.9, 'warp'), (9.2, 'hop'), (9.8, 'hop'), (10.0, 'yay'), (11.6, 'coin')]

def arena_bg(img, t, crowd=1.0):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 16), fill=(230, 210, 170))
    for i in range(0, W, 20): d.polygon((i, 0, i + 10, 0, i + 5, 14), fill=(200, 60, 50))   # velarium awning
    for tier, y0 in enumerate((16, 52, 88)):
        d.rectangle((0, y0, W, y0 + 36), fill=(205, 180, 135))
        rnd = random.Random(tier)
        for i in range(380):
            x, y = rnd.randrange(W), rnd.randrange(y0 + 4, y0 + 30)
            c = rnd.choice([(230, 60, 60), (250, 250, 250), (60, 90, 200), (240, 200, 60), (90, 160, 90), (225, 170, 125)])
            jump = 1 if crowd > .5 and (i + int(t * 10)) % 4 == 0 else 0
            d.rectangle((x, y - jump, x + 1, y + 1 - jump), fill=c)
        d.line((0, y0 + 35, W, y0 + 35), fill=(170, 145, 105))
    d.rectangle((0, 124, W, GY), fill=(180, 150, 105)); d.rectangle((0, GY, W, H), fill=(230, 205, 150))
    # emperor's box
    d.rectangle((140, 62, 180, 82), fill=(120, 30, 120)); d.rectangle((143, 65, 177, 79), fill=(150, 50, 150))

def glad(img, x, y, face=-1, sword=True, swing=0):
    paste(img, GLAD, x - 14, y - 38, flip=face > 0, scale=2)
    if sword:
        d = ImageDraw.Draw(img); sx = x + (18 if face > 0 else -18); a = -0.6 + swing * 1.8
        ex, ey = sx + math.sin(a) * 18 * (1 if face > 0 else -1), y - 24 - math.cos(a) * 18
        d.line((sx, y - 22, ex, ey), fill=(220, 225, 235), width=2)

def hp(img, x, val, mx, col, label):
    text(img, label, x, 4, (255, 255, 255))
    d = ImageDraw.Draw(img); d.rectangle((x, 13, x + 60, 18), fill=(0, 0, 0)); d.rectangle((x + 1, 14, x + 1 + 58 * val / mx, 17), fill=col)

def S5_colosseum(t):   # 35 s
    img = Image.new('RGB', (W, H)); arena_bg(img, t, crowd=1)
    d = ImageDraw.Draw(img); fact = None
    trap_open = 13.2 < t < 17.5
    d.rectangle((182, GY, 222, GY + 4), fill=(20, 15, 10) if trap_open else (150, 120, 80))   # trapdoor
    d.rectangle((40, GY - 18, 43, GY), fill=(90, 60, 40))                                       # lever post
    lever_a = -0.8 if t < 13 else 0.8
    d.line((41, GY - 18, 41 + math.sin(lever_a) * 10, GY - 18 - math.cos(lever_a) * 10), fill=(200, 60, 50), width=2)
    # boss
    bface, bsw, bsword = -1, 0, True
    if t < 5: bx, by = 250, GY
    elif t < 7.5: bx, by = lerp(250, 40, seg(t, 5, 7.5)), GY
    elif t < 8: bx, by, bface = 40, GY, 1
    elif t < 10.5: bx, by, bface = lerp(40, 202, seg(t, 8, 10.5)), GY, 1
    elif t < 13.2: bx, by, bface, bsw = 202, GY, -1, (math.sin((t - 10.5) * 6) + 1) / 2
    elif t < 14.2: bx, by = 202, GY + seg(t, 13.2, 14.2) ** 2 * 60
    elif t < 17.5: bx, by = 202, 999
    elif t < 20: bx, by = 202, lerp(GY + 40, GY, seg(t, 17.5, 20))
    elif t < 23: bx, by, bsw = 202, GY, (math.sin((t - 20) * 8) + 1) / 2
    elif t < 24: bx, by, bsword = 202, GY, False
    else: bx, by, bsword = lerp(202, 120, seg(t, 24, 26)), GY, False
    # hero
    hface, st, hx, hy = 1, 'stand', 70, GY
    if t < 5: hx = 70
    elif t < 6.6: u = seg(t, 5.6, 6.6); hx, hy, st = lerp(70, 260, u), GY + arc(u, 60), 'jump' if t > 5.6 else 'stand'
    elif t < 8: hx, hface = 260, -1
    elif t < 9.6: u = seg(t, 8.6, 9.6); hx, hy, st, hface = lerp(260, 70, u), GY + arc(u, 60), 'jump' if t > 8.6 else 'stand', -1
    elif t < 11: hx, hface = 70, 1
    elif t < 12.8: hx, st, hface = lerp(70, 48, seg(t, 11, 12.8)), 'run', -1
    elif t < 13.2: hx, hface = 48, -1
    elif t < 17.5: hx, st = 60, 'cheer' if t > 14.5 else 'stand'
    elif t < 20: hx = 60
    elif t < 23: hx = 60 + math.sin(t * 20) * (1 if t < 21.5 else 0)
    elif t < 26: hx = lerp(60, 98, seg(t, 24, 26)); st = 'run' if 24 < t < 26 else 'stand'
    else: hx, st = 98, 'cheer' if t > 30 else 'stand'
    if by < 900: glad(img, bx, by, bface, bsword, bsw)
    if 17.5 < t < 20:   # lift platform rising
        py = lerp(GY + 40, GY, seg(t, 17.5, 20)); d.rectangle((182, py, 222, py + 3), fill=(120, 90, 60))
    hero(img, hx, hy, st, t, hface, wreath=t > 32.5)
    if t > 31 and t < 32.5:
        wy = lerp(-10, GY - 26, seg(t, 31, 32.5)); paste(img, WREATH, hx - 7, wy)
    if 11.6 < t < 12.8: bang(img, hx, GY - 34)
    if 17.6 < t < 18.8: bang(img, hx, GY - 34)
    if 24 < t < 30: d.rectangle((150, 66, 170, 78), fill=(150, 50, 150)); text(img, '+', 157, 68, (255, 230, 60))  # emperor: thumbs-up sign
    if 26.4 < t < 30: ctext(img, 'RESPECT!', 52, (255, 255, 255), 2)
    hp(img, 8, 3, 3, (60, 220, 90), 'YOU')
    bhp = 3 if t < 14 else (2 if t < 22 else 1)
    hp(img, 250, bhp, 3, (230, 60, 60), 'BOSS')
    if 0 < t < 5.5: fact = 'COLOSSEUM: OPENED IN 80 AD AND HELD ABOUT 50,000 PEOPLE.'
    if 17.5 < t < 23: fact = 'LATER, HIDDEN LIFTS UNDER THE FLOOR RAISED ANIMALS AND SCENERY INTO THE ARENA.'
    if 24 < t < 31: fact = 'TWIST: MOST GLADIATOR FIGHTS DID NOT END IN DEATH. TRAINED FIGHTERS WERE TOO VALUABLE.'
    label = '1-4 BOSS: THE GLADIATOR' if t < 2.5 else None
    return dict(img=img, hx=hx, fact=fact, label=label)
S5_SFX = [(0.2, 'crowd'), (5.0, 'charge'), (5.6, 'jump'), (8.6, 'jump'), (10.6, 'swing'), (11.6, 'swing'), (13.1, 'clunk'), (13.3, 'fall'), (14.3, 'crowd'),
          (17.5, 'rumble'), (20.2, 'swing'), (21.0, 'swing'), (23.0, 'drop'), (26.4, 'crowd'), (31.0, 'coin'), (32.5, 'yay')]

def S6_end(t):   # 14 s
    img = Image.new('RGB', (W, H)); sky(img, (40, 30, 90), (120, 70, 140)); hills(img, 0); road(img, 0)
    d = ImageDraw.Draw(img)
    if t < 5.5:
        ctext(img, 'LEVEL COMPLETE!', 34, (255, 230, 70), 2)
        if t > 1.2: ctext(img, 'DENARII  X 12', 60)
        if t > 2.2: ctext(img, 'FACTS LEARNED  X 6', 72)
        if t > 3.2: ctext(img, 'SCORE  ' + str(int(min(1, (t - 3.2) / 1.2) * 80000)).zfill(6), 84, (120, 230, 255))
        hero(img, 150, GY, 'cheer', t, 1, wreath=True)
    elif t < 11:
        portal(img, 260, 120, t, 26)
        u = seg(t, 6.0, 9.5); hx = lerp(150, 258, u)
        if t < 9.8: hero(img, hx, GY, 'run' if 6 < t < 9.5 else 'stand', t, 1 if t < 9.5 else -1, wreath=True)
        if 9.5 < t < 9.8: bang(img, hx, GY - 36, '!')
    else:
        img = Image.new('RGB', (W, H), (8, 8, 14))
        ctext(img, 'NEXT LEVEL', 52, (255, 255, 255), 2); ctext(img, 'TITANIC . 1912', 78, (120, 210, 255), 2)
        ctext(img, 'SUBSCRIBE TO UNLOCK IT', 112, (250, 205, 70))
    return dict(img=img, hx=160)
S6_SFX = [(0.0, 'fanfare'), (1.2, 'coin'), (2.2, 'coin'), (3.2, 'tally'), (6.0, 'portal'), (9.8, 'warp')]

SCENES = [  # (fn, seconds, sfx, music)
    (S0_open, 7.0, [(1.2, 'portal'), (3.0, 'land')], 'intro'),
    (S1_card, 3.0, [], 'card'),
    (S2_street, 20.0, S2_SFX, 'street'),
    (S3_aqueduct, 25.0, S3_SFX, 'street'),
    (S4_circus, 16.0, S4_SFX, 'circus'),
    (S5_colosseum, 35.0, S5_SFX, 'boss'),
    (S6_end, 14.0, S6_SFX, 'end'),
]
