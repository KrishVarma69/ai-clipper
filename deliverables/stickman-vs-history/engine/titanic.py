"""Stickman vs. History, Ep 2: Titanic, 1912. Same engine as rome.py: each scene is a function of local time t
returning a 320x180 world frame, the hero's screen x, the fact on screen and the level label.
Tone: a real tragedy. Nobody is shown dying; the episode ends with a memorial card."""
import math, random
from PIL import Image, ImageDraw
from px import *
from rome import sky, clouds, hero, bang, portal, dust, hp, card, W, H, GY

PREFIX, LONG, ERA = 'ep2', 'ep2-titanic-LONG.mp4', 'TITANIC . 1912'

def grad(img, y0, y1, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(int(y0), int(y1)):
        u = (y - y0) / max(1, y1 - y0); d.line((0, y, W, y), fill=tuple(int(lerp(a, b, u)) for a, b in zip(top, bot)))

def sea(img, y0, t, top=(60, 120, 180), bot=(20, 50, 100), cam=0, glint=50):
    grad(img, y0, H, top, bot); d = ImageDraw.Draw(img)
    for i in range(16):
        x = (i * 47 - cam * 0.6 + t * 10) % (W + 40) - 20; y = y0 + 3 + (i * 13) % max(1, int(H - y0 - 5))
        d.line((x, y, x + 5, y), fill=tuple(min(255, c + glint) for c in top))

def stars(img, t, n=70):
    d = ImageDraw.Draw(img); rnd = random.Random(5)
    for i in range(n):
        x, y = rnd.randrange(W), rnd.randrange(105)
        if (i + int(t * 3)) % 9: d.point((x, y), fill=(230, 230, 255) if i % 3 else (150, 160, 210))

def planks(img, cam, y0=GY, col=(150, 105, 60), line=(110, 75, 40)):
    d = ImageDraw.Draw(img); d.rectangle((0, y0, W, H), fill=col)
    for yy in range(y0 + 7, H, 7): d.line((0, yy, W, yy), fill=line)
    for row, yy in enumerate(range(y0, H, 7)):
        off = (row * 23) % 40; x = math.floor((cam - off) / 40) * 40 + off
        while x - cam < W:
            d.line((x - cam, yy, x - cam, yy + 6), fill=line); x += 40
    d.line((0, y0, W, y0), fill=(190, 145, 95))

def liner(img, x0, cam, wl, t, smoke=True):
    """Side view of the liner, stern at world x0, bow to the right, waterline y wl."""
    d = ImageDraw.Draw(img); X = int(x0 - cam); L = 540
    d.rectangle((X + 40, wl - 84, X + L - 80, wl - 62), fill=(238, 236, 228))            # superstructure
    for k in range(X + 46, X + L - 86, 7): d.rectangle((k, wl - 79, k + 3, wl - 76), fill=(70, 70, 80))
    for k in range(X + 46, X + L - 86, 7): d.rectangle((k, wl - 71, k + 3, wl - 68), fill=(70, 70, 80))
    d.polygon((X, wl - 62, X + L - 24, wl - 62, X + L, wl - 72, X + L - 12, wl, X + 10, wl), fill=(16, 16, 20))   # hull
    d.line((X, wl - 62, X + L - 24, wl - 62), fill=(225, 190, 90))                        # gold line
    for row in (wl - 52, wl - 40):
        for k in range(X + 14, X + L - 24, 9): d.point((k, row), fill=(250, 230, 150))
    for i, fx in enumerate((X + 130, X + 210, X + 290, X + 370)):                         # buff funnels, black tops
        d.rectangle((fx, wl - 134, fx + 18, wl - 84), fill=(215, 160, 75)); d.rectangle((fx, wl - 134, fx + 18, wl - 124), fill=(18, 18, 20))
        if smoke and i < 3:
            for j in range(4):
                u = (t * 0.5 + j / 4 + i * .13) % 1; r = 3 + u * 7
                cx, cy = fx + 9 - u * 22, wl - 138 - u * 34
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 120, 125))
    d.line((X + 70, wl - 84, X + 70, wl - 150), fill=(60, 50, 40)); d.line((X + L - 60, wl - 72, X + L - 60, wl - 150), fill=(60, 50, 40))

def crate(img, x, y, s=16):
    d = ImageDraw.Draw(img); d.rectangle((x, y - s, x + s, y), fill=(150, 100, 50), outline=(90, 55, 25))
    d.line((x, y - s, x + s, y), fill=(110, 70, 35)); d.line((x + s, y - s, x, y), fill=(110, 70, 35))

def qblock(img, x, y, used=False):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + 15, y + 15), fill=(110, 70, 20)); d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=(240, 180, 50) if not used else (140, 110, 70))
    if not used: text(img, '?', x + 5, y + 4, (120, 40, 10), shadow=None)

def ticket(img, x, y):
    d = ImageDraw.Draw(img); d.rectangle((x - 7, y - 4, x + 7, y + 4), fill=(250, 245, 225), outline=(150, 120, 60))
    d.rectangle((x - 7, y - 1, x + 7, y), fill=(200, 50, 50))

def person(img, x, y, col, t=0, moving=False, face=1):
    d = ImageDraw.Draw(img); s = int(t * 8) % 2 if moving else 0
    d.ellipse((x - 3, y - 22, x + 3, y - 16), fill=(225, 170, 125)); d.rectangle((x - 3, y - 23, x + 3, y - 21), fill=(80, 50, 30))
    d.rectangle((x - 3, y - 16, x + 3, y - 7), fill=col)
    d.line((x - 1, y - 7, x - 1 - s * 2, y), fill=(40, 40, 50)); d.line((x + 1, y - 7, x + 1 + s * 2, y), fill=(40, 40, 50))

def lifeboat(img, x, y, w=36):
    d = ImageDraw.Draw(img)
    d.polygon((x, y - 8, x + w, y - 8, x + w - 4, y, x + 4, y), fill=(245, 245, 240), outline=(120, 110, 100))
    d.line((x + 2, y - 8, x + w - 2, y - 8), fill=(150, 90, 50))

def shake(img, amp, t):
    if amp <= 0: return img
    out = Image.new('RGB', img.size, (0, 0, 0)); out.paste(img, (int(math.sin(t * 53) * amp), int(math.cos(t * 41) * amp))); return out

# ------------------------------------------------------------------ 0. open, 1. card
def S0_open(t):   # 7 s
    img = Image.new('RGB', (W, H))
    if t < 1.2:
        rnd = random.Random(int(t * 20)); d = ImageDraw.Draw(img)
        for _ in range(140):
            x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.choice([(40, 40, 60), (90, 30, 120), (30, 200, 240), (15, 15, 20)])
            d.rectangle((x, y, x + rnd.randrange(2, 30), y + 1), fill=c)
        return dict(img=img, hx=160)
    sky(img); clouds(img, t * 10); sea(img, 112, t); liner(img, 200, 0, GY, t); planks(img, 0)
    if t < 3.4: portal(img, 110, 56, t, r=min(26, (t - 1.2) * 30))
    if t < 2.4: hy, st = None, 'jump'
    elif t < 3.0: hy, st = lerp(56, GY, seg(t, 2.4, 3.0) ** 2), 'jump'
    elif t < 3.25: hy, st = GY + arc(seg(t, 3.0, 3.25), 6), 'jump'
    else: hy, st = GY, 'stand'
    if hy is not None: hero(img, 110, hy, st, t, 1 if not 3.6 < t < 4.2 else -1)
    if 3.0 < t < 3.5: dust(img, 110, GY, seg(t, 3.0, 3.5))
    if 3.5 < t < 4.6: bang(img, 110, 108, '?')
    if t > 4.4:
        y = int(lerp(-40, 26, seg(t, 4.4, 4.9)))
        box(img, 52, y - 6, 268, y + 40, fill=(160, 25, 35), border=(240, 190, 60))
        ctext(img, 'STICKMAN', y, (255, 255, 255), 2); ctext(img, 'VS. HISTORY', y + 17, (250, 205, 70), 2)
    if t > 5.2: ctext(img, 'EPISODE 2', 92, (255, 255, 255))
    return dict(img=img, hx=110)

def S1_card(t): return card('LEVEL 2-1', 'TITANIC . 1912', t)

# ------------------------------------------------------------------ 2. Southampton dock
CRATES = [(200, 1), (320, 2)]
QB = (424, GY - 44)
def S2_dock(t):   # 18 s
    if t < 2: hx, hy, st = lerp(40, 180, t / 2), GY, 'run'
    elif t < 2.8: u = seg(t, 2, 2.8); hx, hy, st = lerp(180, 236, u), GY + arc(u, 30), 'jump'
    elif t < 4.4: hx, hy, st = lerp(236, 296, seg(t, 2.8, 4.4)), GY, 'run'
    elif t < 5.4: u = seg(t, 4.4, 5.4); hx, hy, st = lerp(296, 362, u), GY + arc(u, 50), 'jump'
    elif t < 6.8: hx, hy, st = lerp(362, 432, seg(t, 5.4, 6.8)), GY, 'run'
    elif t < 7.5: u = seg(t, 6.8, 7.5); hx, st = 432, 'jump'; hy = GY - (math.sin(u * math.pi) * 22)
    elif t < 9: hx, hy, st = 432, GY, 'cheer' if t > 7.8 else 'stand'
    elif t < 11: hx, hy, st = lerp(432, 520, seg(t, 9, 11)), GY, 'run'
    elif t < 13: hx = lerp(520, 600, seg(t, 11, 13)); hy, st = lerp(GY, GY - 28, (hx - 520) / 80), 'run'
    else: hx, hy, st = 600, GY - 28, 'cheer' if t > 14 else 'stand'
    cam = min(max(hx - 130, 0), 470)
    img = Image.new('RGB', (W, H)); sky(img); clouds(img, cam + t * 6); sea(img, 112, t, cam=cam)
    liner(img, 480, cam, GY, t); planks(img, cam)
    d = ImageDraw.Draw(img)
    d.rectangle((604 - cam, GY - 46, 616 - cam, GY - 28), fill=(40, 40, 46))                     # hull door
    d.line((520 - cam, GY, 604 - cam, GY - 28), fill=(170, 130, 80), width=3)                    # gangway
    for k in range(4): d.line((530 + k * 20 - cam, GY - 3 - k * 7, 530 + k * 20 - cam, GY - 12 - k * 7), fill=(120, 90, 60))
    for x, n in CRATES:
        for k in range(n): crate(img, x - cam, GY - k * 16)
    qblock(img, QB[0] - cam, QB[1], used=t > 7.15)
    if 7.15 < t < 9: ticket(img, QB[0] + 8 - cam, QB[1] - 6 - seg(t, 7.15, 7.6) * 10)
    if 7.6 < t < 9: ctext(img, 'TICKET GET!', 52, (255, 230, 80), 2)
    hero(img, hx - cam, hy, st, t, 1)
    fact = None
    if 2.5 < t < 9: fact = 'TITANIC SET SAIL FROM SOUTHAMPTON ON 10 APRIL 1912.'
    if 10 < t < 18: fact = 'SHE WAS THE LARGEST SHIP AFLOAT: ABOUT 269 METRES LONG.'
    return dict(img=img, hx=hx - cam, fact=fact, label='2-1 SOUTHAMPTON' if t < 2.5 else None)
S2_SFX = [(2.0, 'jump'), (4.4, 'jump'), (6.8, 'jump'), (7.15, 'bounce'), (7.6, 'yay'), (14.0, 'horn'), (15.6, 'horn')]

# ------------------------------------------------------------------ 3. boiler room
FX = (118, 163, 208); PILE = 58
TRIPS, _t0 = [], 1.5
for i, dur in enumerate([2.6, 2.2, 1.7, 1.3, 1.0, 0.8, 0.7]):
    TRIPS.append((_t0, _t0 + dur, FX[i % 3])); _t0 += dur
BOIL_END = _t0

def S3_boiler(t):   # 18 s
    img = Image.new('RGB', (W, H), (62, 26, 20)); d = ImageDraw.Draw(img)
    for y in range(0, GY, 20): d.line((0, y, W, y), fill=(78, 36, 28))
    for x in range(0, W, 40):
        for y in range(6, GY, 20): d.point((x + 3, y), fill=(115, 62, 46))
    d.rectangle((0, 12, W, 17), fill=(110, 100, 95)); d.rectangle((250, 12, 255, GY), fill=(110, 100, 95))
    d.rectangle((0, GY, W, H), fill=(44, 40, 40))
    for x in range(0, W, 8): d.line((x, GY, x, H), fill=(58, 54, 54))
    d.polygon((0, GY, 0, GY - 30, 18, GY - 38, 40, GY - 24, PILE, GY), fill=(24, 24, 28))       # coal pile
    for k in range(9): d.point(((k * 7) % 50 + 3, GY - 6 - (k * 5) % 24), fill=(70, 70, 80))
    n = sum(1 for a, b, f in TRIPS if t > (a + b) / 2)                                          # deliveries so far
    heat = min(1, n / len(TRIPS))
    for i, fx in enumerate(FX):
        d.rounded_rectangle((fx - 20, 42, fx + 20, GY), 6, fill=(80, 80, 86), outline=(50, 50, 55))
        h = min(1, sum(1 for a, b, f in TRIPS if f == fx and t > (a + b) / 2) / 3 + heat * .3)
        glow = tuple(int(lerp(a, b, h)) for a, b in zip((90, 30, 12), (255, 205, 70)))
        d.rectangle((fx - 9, GY - 34, fx + 9, GY - 14), fill=glow, outline=(30, 30, 30))
    # speed gauge
    gx, gy = 163, 34; d.pieslice((gx - 18, gy - 18, gx + 18, gy + 18), 180, 360, fill=(235, 230, 215), outline=(40, 40, 40))
    d.pieslice((gx - 18, gy - 18, gx + 18, gy + 18), 330, 360, fill=(220, 60, 50))
    a = lerp(-1.4, 1.4, heat if t < BOIL_END + .3 else 1) + (math.sin(t * 30) * .05 if heat > .8 else 0)
    d.line((gx, gy, gx + math.sin(a) * 15, gy - math.cos(a) * 15), fill=(20, 20, 20), width=2)
    text(img, 'SPEED', gx - 14, gy + 3, (255, 255, 255))
    # hero shuttling coal
    hx, st, face, carry = 80, 'stand', 1, False
    for a, b, fx in TRIPS:
        if a <= t < b:
            u = (t - a) / (b - a); st = 'run'
            if u < .5: hx, face, carry = lerp(PILE + 8, fx - 14, u * 2), 1, True
            else: hx, face = lerp(fx - 14, PILE + 8, (u - .5) * 2), -1
            if abs(u - .5) < .06:
                for k in range(5): d.point((fx - 4 + k * 2, GY - 36 - (k % 3) * 3), fill=(255, 200, 60))
    if t >= BOIL_END: hx, st = 90, 'cheer' if t > BOIL_END + .3 else 'stand'
    hero(img, hx, GY, st, t, face)
    if t < BOIL_END:   # shovel
        sx = hx + 7 * face; d.line((hx + 2 * face, GY - 12, sx + 3 * face, GY - 6), fill=(140, 110, 70)); d.rectangle((sx + 2 * face - 2, GY - 7, sx + 2 * face + 2, GY - 4), fill=(150, 150, 160))
        if carry: d.rectangle((sx + 2 * face - 2, GY - 10, sx + 2 * face + 1, GY - 8), fill=(20, 20, 24))
    if 8.0 < t < 10: ctext(img, 'SPEED UP!', 60, (255, 230, 80), 1)
    if BOIL_END + .3 < t < BOIL_END + 4: ctext(img, 'FULL STEAM AHEAD!', 62, (255, 230, 80), 2)
    fact = None
    if 1 < t < 7.5: fact = '29 BOILERS AND 159 FURNACES POWERED TITANIC.'
    if 8.5 < t < 14.5: fact = 'STOKERS SHOVELLED THE COAL BY HAND, IN SHIFTS, DAY AND NIGHT.'
    img = shake(img, 1 if BOIL_END < t < BOIL_END + 3 else 0, t)
    return dict(img=img, hx=118, fact=fact, label='2-2 BOILER ROOM' if t < 2 else None)
S3_SFX = [(round((a + b) / 2, 2), 'shovel') for a, b, f in TRIPS] + [(8.0, 'zoom'), (round(BOIL_END, 2), 'rumble'), (round(BOIL_END + .3, 2), 'yay'), (round(BOIL_END + .5, 2), 'horn')]

# ------------------------------------------------------------------ 4. crow's nest
MX = 120
def S4_crow(t):   # 22 s
    tt = t if t < 13.8 else (13.8 if t < 14.6 else t - 0.8)    # freeze frame
    img = Image.new('RGB', (W, H)); grad(img, 0, 118, (4, 8, 26), (18, 28, 60)); stars(img, t)
    sea(img, 118, tt, (14, 26, 52), (6, 12, 28), glint=14)
    d = ImageDraw.Draw(img)
    # iceberg growing as it approaches, then sliding along the side
    if tt > 8.5:
        s = lerp(.25, 1.0, seg(tt, 8.5, 14.7)); ix = lerp(300, 252, seg(tt, 8.5, 14.7)) - seg(tt, 14.7, 21) * 50
        base = 118 + s * 28; hgt = 74 * s
        pts = [(-26, 0), (-20, -.55), (-8, -.8), (0, -1), (9, -.7), (18, -.45), (28, 0)]
        poly = [(ix + px_ * s, base + py * hgt) for px_, py in pts]
        d.polygon(poly, fill=(205, 222, 235)); d.polygon([poly[3], poly[4], poly[5], poly[6], (ix, base)], fill=(160, 185, 205))
    # deck, rail, mast, nest
    planks(img, 0, GY, (110, 80, 50), (80, 58, 36))
    d.line((0, GY - 9, W, GY - 9), fill=(200, 200, 200))
    for x in range(4, W, 14): d.line((x, GY - 9, x, GY), fill=(170, 170, 170))
    d.rectangle((MX - 2, 30, MX + 2, GY), fill=(150, 110, 60))
    for y in range(54, GY, 7): d.line((MX - 5, y, MX + 5, y), fill=(190, 150, 90))
    by = 30; swing = math.sin((t - 12.4) * 25) * 2 if 12.4 < t < 13.8 else 0
    d.line((MX + 10, by - 6, MX + 10 + swing, by), fill=(90, 80, 60)); d.ellipse((MX + 7 + swing, by - 1, MX + 13 + swing, by + 5), fill=(225, 190, 70))
    # hero
    if tt < 4: hy = lerp(GY, 50, seg(tt, 0.4, 4)); st = 'run' if tt > .4 else 'stand'
    elif tt < 18: hy, st = 50, 'stand'
    elif tt < 19.4: hy, st = lerp(50, GY, seg(tt, 18, 19.4)), 'jump'
    else: hy, st = GY, 'run'
    hx = MX if tt < 19.4 else lerp(MX, -20, seg(tt, 19.4, 21.2))
    face = -1 if tt > 19.4 else 1
    hero(img, hx, hy, st, t, face)
    if 4 <= tt < 18 or (tt < 4 and hy < 64): d.rectangle((MX - 12, 38, MX + 12, 50), fill=(170, 120, 60), outline=(110, 75, 40))
    if 5 < tt < 6.2: bang(img, MX, 18, '?')
    if 5.6 < tt < 8.4:   # binoculars, crossed out
        bx = MX + 26; d.ellipse((bx, 14, bx + 7, 21), fill=(40, 40, 46), outline=(200, 200, 200)); d.ellipse((bx + 9, 14, bx + 16, 21), fill=(40, 40, 46), outline=(200, 200, 200))
        d.line((bx - 2, 12, bx + 18, 23), fill=(230, 50, 50), width=2); d.line((bx + 18, 12, bx - 2, 23), fill=(230, 50, 50), width=2)
    if 11.8 < tt < 13.0: bang(img, MX, 18, '!')
    if 13.8 <= t < 14.6:
        box(img, 70, 62, 250, 84, fill=(160, 25, 35), border=(255, 255, 255)); ctext(img, 'ICEBERG, RIGHT AHEAD!', 69, (255, 255, 255))
    if tt > 14.7:   # ice falling on deck
        for k in range(6):
            x = 236 + k * 9; fy = min(GY - 2, 60 + (tt - 14.7 - k * .08) * 160)
            if tt - 14.7 > k * .08: d.rectangle((x, fy - 3, x + 4, fy), fill=(225, 238, 248))
    if 15.4 < tt < 16.6: bang(img, MX, 18, '!')
    fact = None
    if 4.5 < tt < 8.4: fact = 'THE LOOKOUTS HAD NO BINOCULARS: THE KEY TO THEIR LOCKER HAD BEEN LEFT BEHIND.'
    if 8.6 < tt < 12.4: fact = 'THE SEA WAS FLAT CALM WITH NO MOON, SO THE ICEBERG WAS HARD TO SPOT.'
    if 15.2 < tt < 21.2: fact = '11:40 PM, 14 APRIL 1912: TITANIC STRUCK THE ICEBERG.'
    img = shake(img, 2 if 14.7 < tt < 16.2 else 0, t)
    return dict(img=img, hx=190, fact=fact, label="2-3 CROW'S NEST" if t < 2.5 else None)
S4_SFX = [(0.4, 'climb'), (5.0, 'drop'), (11.8, 'drop'), (12.5, 'bell'), (13.0, 'bell'), (13.5, 'bell'), (14.6, 'scrape'), (15.6, 'land'), (18.0, 'slide')]

# ------------------------------------------------------------------ 5. boss: the rising water
UP = 92
PATH = [(180, GY), (236, GY), (284, UP), (48, UP)]
def along(u):
    segs = [(a, b, math.dist(a, b)) for a, b in zip(PATH, PATH[1:])]; L = sum(s[2] for s in segs); s = max(0, min(1, u)) * L
    for a, b, l in segs:
        if s <= l: k = s / l; return lerp(a[0], b[0], k), lerp(a[1], b[1], k), (1 if b[0] > a[0] else -1)
        s -= l
    return PATH[-1][0], PATH[-1][1], -1

def rot(x, y, a):   # rotate a world point about the screen centre (a in degrees, positive = bow down)
    r = math.radians(a); cx, cy = 160, 90
    return cx + (x - cx) * math.cos(r) - (y - cy) * math.sin(r), cy + (y - cy) * math.cos(r) + (x - cx) * math.sin(r)

def water_y(t): return lerp(H + 6, GY - 4, seg(t, 0, 14)) if t < 14 else lerp(GY - 4, UP + 14, seg(t, 14, 24))

def S5_flood(t):   # 24 s
    a = lerp(0, 5, seg(t, 13, 24))
    world = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(world)
    d.rectangle((40, UP + 4, W, GY), fill=(205, 192, 165))                                    # interior wall
    for x in range(56, W, 26): d.ellipse((x, UP + 18, x + 7, UP + 25), fill=(30, 40, 70), outline=(120, 100, 70))
    for x in range(60, W, 60): d.rectangle((x, UP + 34, x + 3, GY), fill=(170, 150, 120))       # pillars
    d.rectangle((40, GY, W, GY + 4), fill=(140, 95, 55)); d.rectangle((40, GY + 4, W, H), fill=(16, 16, 20))
    d.rectangle((40, UP, W, UP + 4), fill=(150, 105, 60))
    d.line((40, UP - 9, W, UP - 9), fill=(210, 210, 210))
    for x in range(44, W, 14): d.line((x, UP - 9, x, UP), fill=(180, 180, 180))
    for k in range(7): d.line((236 + k * 7, GY - k * 8.7, 246 + k * 7, GY - k * 8.7), fill=(120, 85, 50), width=2)   # stairs
    d.line((236, GY, 284, UP), fill=(100, 70, 40))
    d.rectangle((40, UP - 30, 44, UP), fill=(200, 200, 205)); d.line((44, UP - 30, 30, UP - 30), fill=(200, 200, 205))   # davit
    for fx in (120, 200, 280): d.rectangle((fx, 8, fx + 18, UP - 10), fill=(215, 160, 75)); d.rectangle((fx, 8, fx + 18, 18), fill=(18, 18, 20))
    world = world.rotate(-a, resample=Image.NEAREST, fillcolor=(0, 0, 0))
    img = Image.new('RGB', (W, H)); grad(img, 0, H, (4, 8, 26), (18, 28, 60)); stars(img, t, 50)
    mask = world.convert('L').point(lambda v: 255 if v > 0 else 0); img.paste(world, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # people
    hu = seg(t, 4, 10.0); hx, hy, hf = along(hu) if t >= 4 else (lerp(20, 180, seg(t, 0, 3)), GY, 1)
    pcols = [(70, 90, 170), (170, 70, 110)]; pstart = [(200, GY), (214, GY)]
    boat_y = lerp(UP - 2, water_y(t) + 2, seg(t, 11.5, 15)) if t < 15 else water_y(t) + 2
    boat_x = 6 if t < 15 else (6 - seg(t, 15, 17) * 60 if t < 18.5 else lerp(-54, 6, seg(t, 18.5, 20.2)) - seg(t, 21.6, 24) * 80)
    for i, (c, p0) in enumerate(zip(pcols, pstart)):
        if t < 4: px_, py, pf, mv = p0[0], p0[1], -1, False
        elif t < 10.6: px_, py, pf = along(seg(t, 4.6 + i * .5, 10.6 + i * .3))[0:3]; mv = True
        elif t < 11.2: k = seg(t, 10.6 + i * .15, 11.2); px_, py, pf, mv = lerp(48, 16 + i * 12, k), UP + arc(k, 12), -1, False
        else: px_, py, pf, mv = boat_x + 10 + i * 12, boat_y - 6, 1, False
        X, Y = rot(px_, py, a) if t < 11.2 else (px_, py)
        if t < 11.2 or boat_x > -40: person(img, X, Y, c, t, mv, pf)
    lifeboat(img, boat_x, boat_y)
    if t < 11.5: d.line((boat_x + 18, boat_y - 8, 30, UP - 30), fill=(200, 200, 205))
    # hero
    hst = 'run' if (t < 3 or 4 < t < 10) else 'stand'
    if 10 <= t < 20.4: hx, hy, hf, hst = 52, UP, -1, ('cheer' if 15 < t < 16.6 else 'stand')
    if 20.4 <= t < 21.6: k = seg(t, 20.4, 21.6); hx, hy, hf, hst = lerp(52, boat_x + 26, k), lerp(UP, boat_y - 6, k) + arc(k, 26), -1, 'jump'
    if t >= 21.6: hx, hy, hf, hst = boat_x + 26, boat_y - 6, -1, 'cheer'
    X, Y = rot(hx, hy, a) if t < 20.4 else (hx, hy)
    if t >= 20.4 and t < 21.6: X0, Y0 = rot(52, UP, a); X, Y = lerp(X0, boat_x + 26, seg(t, 20.4, 21.6)), lerp(Y0, boat_y - 6, seg(t, 20.4, 21.6)) + arc(seg(t, 20.4, 21.6), 26)
    hero(img, X, Y, hst, t, hf)
    if 1 < t < 3.4:
        for i in range(2): bang(img, pstart[i][0], GY - 30, '!')
    # water on top
    wy = int(water_y(t))
    if wy < H:
        water = Image.new('RGB', (W, H - wy), (30, 80, 160))
        region = img.crop((0, wy, W, H)); img.paste(Image.blend(region, water, .55), (0, wy))
        d.line((0, wy, W, wy), fill=(150, 200, 240))
    if boat_y - 9 >= wy - 2: lifeboat(img, boat_x, boat_y)    # boat floats over the water line
    if t >= 11.2 and boat_x > -40:
        for i, c in enumerate(pcols): person(img, boat_x + 10 + i * 12, boat_y - 6, c)
    if t >= 21.6: hero(img, boat_x + 26, boat_y - 6, 'cheer', t, -1)
    if 15 < t < 16.8: ctext(img, 'SAFE!', 50, (255, 255, 255), 2, W=180)
    if 18.6 < t < 20.4: ctext(img, 'COME ON!', 50, (255, 230, 80), 2, W=180)
    hp(img, 8, 3, 3, (60, 220, 90), 'YOU'); hp(img, 112, max(0, 3 * (1 - t / 24)), 3, (80, 160, 255), 'TIME')
    fact = None
    if 2.6 < t < 10: fact = 'THERE WERE 20 LIFEBOATS: ROOM FOR ONLY ABOUT HALF OF THE 2,200 PEOPLE ON BOARD.'
    if 13 < t < 20: fact = 'MANY OF THE FIRST LIFEBOATS LEFT HALF EMPTY.'
    return dict(img=img, hx=90, fact=fact, label='2-4 BOSS: RISING WATER' if t < 2.6 else None)
S5_SFX = [(0.2, 'water'), (1.0, 'drop'), (4.0, 'hop'), (10.6, 'hop'), (11.5, 'climb'), (15.0, 'splash'), (15.1, 'yay'), (16.0, 'water'), (18.6, 'drop'), (20.4, 'jump'), (21.6, 'land'), (21.8, 'yay')]

# ------------------------------------------------------------------ 6. dawn rescue
def S6_dawn(t):   # 11 s
    img = Image.new('RGB', (W, H))
    if t < 3.2:
        grad(img, 0, 118, (4, 8, 26), (18, 28, 60)); stars(img, t); sea(img, 118, t, (14, 26, 52), (6, 12, 28), glint=14)
        ctext(img, '2:20 AM', 40, (255, 255, 255), 2)
        return dict(img=img, hx=160, fact='TITANIC SANK 2 HOURS AND 40 MINUTES AFTER HITTING THE ICEBERG.')
    u = seg(t, 3.2, 4.4)
    grad(img, 0, 118, tuple(int(lerp(a, b, u)) for a, b in zip((18, 28, 60), (250, 170, 120))), tuple(int(lerp(a, b, u)) for a, b in zip((18, 28, 60), (255, 220, 170))))
    d = ImageDraw.Draw(img); d.ellipse((40, 96, 76, 132), fill=(255, 225, 140))
    sea(img, 118, t, (90, 110, 150), (40, 60, 100))
    for k in range(5): d.polygon((20 + k * 66, 132 + (k % 2) * 14, 28 + k * 66, 126 + (k % 2) * 14, 38 + k * 66, 132 + (k % 2) * 14), fill=(230, 240, 248))
    cx = lerp(380, 228, seg(t, 4, 8))                                                           # Carpathia: one red funnel
    d.rectangle((cx - 60, 106, cx + 60, 124), fill=(20, 20, 24)); d.rectangle((cx - 40, 96, cx + 30, 106), fill=(240, 238, 230))
    d.rectangle((cx - 8, 76, cx + 6, 96), fill=(200, 60, 40)); d.rectangle((cx - 8, 76, cx + 6, 81), fill=(18, 18, 20))
    by = 136 + math.sin(t * 2) * 1.5; lifeboat(img, 92, by, 40)
    for i, c in enumerate([(70, 90, 170), (170, 70, 110)]): person(img, 100 + i * 10, by - 6, c)
    hero(img, 124, by - 6, 'cheer' if t > 8 else 'stand', t, 1)
    if t > 8.2: ctext(img, 'RESCUED!', 40, (255, 255, 255), 2)
    fact = 'AT DAWN THE SHIP CARPATHIA ARRIVED AND RESCUED ABOUT 700 SURVIVORS.' if t > 4.6 else None
    return dict(img=img, hx=140, fact=fact)
S6_SFX = [(4.0, 'horn'), (8.2, 'fanfare')]

# ------------------------------------------------------------------ 7-9. end
def S7_end(t):   # 5.5 s
    img = Image.new('RGB', (W, H)); grad(img, 0, 118, (250, 170, 120), (255, 220, 170)); sea(img, 118, t, (90, 110, 150), (40, 60, 100))
    planks(img, 0)
    ctext(img, 'LEVEL COMPLETE!', 30, (255, 255, 255), 2)
    if t > 1.0: ctext(img, 'TICKET  X 1', 56)
    if t > 1.8: ctext(img, 'PASSENGERS HELPED  X 2', 68)
    if t > 2.6: ctext(img, 'FACTS LEARNED  X 10', 80)
    hero(img, 160, GY, 'cheer', t, 1)
    return dict(img=img, hx=160)

def S8_memorial(t):   # 3.5 s
    img = Image.new('RGB', (W, H), (6, 6, 10))
    ctext(img, 'IN MEMORY OF THE', 62, (200, 200, 210)); ctext(img, 'MORE THAN 1,500 PEOPLE', 78, (255, 255, 255), 1)
    ctext(img, 'LOST ON 15 APRIL 1912', 94, (200, 200, 210))
    return dict(img=img, hx=160)

def S9_next(t):   # 7 s
    img = Image.new('RGB', (W, H))
    if t < 4:
        grad(img, 0, 118, (250, 170, 120), (255, 220, 170)); sea(img, 118, t, (90, 110, 150), (40, 60, 100)); planks(img, 0)
        portal(img, 250, 120, t, 26); hx = lerp(120, 248, seg(t, .6, 3.2))
        if t < 3.4: hero(img, hx, GY, 'run' if .6 < t < 3.2 else 'stand', t, 1)
        return dict(img=img, hx=hx)
    img.paste((8, 8, 14), (0, 0, W, H))
    ctext(img, 'NEXT LEVEL', 52, (255, 255, 255), 2); ctext(img, 'ANCIENT EGYPT', 78, (250, 205, 70), 2); ctext(img, '2560 BC', 98, (250, 205, 70))
    ctext(img, 'SUBSCRIBE TO UNLOCK IT', 122, (255, 255, 255))
    return dict(img=img, hx=160)

SCENES = [  # (fn, seconds, sfx, music)
    (S0_open, 7.0, [(1.2, 'portal'), (3.0, 'land')], 'intro'),
    (S1_card, 3.0, [], 'card'),
    (S2_dock, 18.0, S2_SFX, 'street'),
    (S3_boiler, 18.0, S3_SFX, 'circus'),
    (S4_crow, 22.0, S4_SFX, 'night'),
    (S5_flood, 24.0, S5_SFX, 'boss'),
    (S6_dawn, 11.0, S6_SFX, 'quiet'),
    (S7_end, 5.5, [(0, 'fanfare'), (1.0, 'coin'), (1.8, 'coin'), (2.6, 'coin')], 'end'),
    (S8_memorial, 3.5, [], 'quiet'),
    (S9_next, 7.0, [(0.6, 'portal'), (3.4, 'warp')], 'end'),
]
SHORTS = [  # scene index, hook, subtitle, cover moment
    (4, 'HE SAW THE ICEBERG FIRST...', "LEVEL 2-3 . CROW'S NEST", 14.0),
    (3, 'FULL STEAM AHEAD!', 'LEVEL 2-2 . BOILER ROOM', 12.0),
    (5, 'ESCAPE THE TITANIC!', 'LEVEL 2-4 . RISING WATER', 19.0),
]
