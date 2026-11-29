"""List-countdown Short template (Power Through Time).
python render.py [--still T ...] -> renders frames at times T to still_T.png, else full video frames to stdout (raw RGB)."""
import json, sys, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

P = '/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad/pilot'
ART = '/home/user/ai-clipper/deliverables/thumbnails-final'
FD = '/usr/share/fonts/opentype/inter/'
W, H, FPS = 1080, 1920, 30
YEL, RED, GOLD, BG = (255, 212, 48), (225, 29, 42), (212, 168, 67), (14, 15, 18)

M = json.load(open(f'{P}/marks.json'))
marks = M['marks']
END = M['total'] + 0.9

# era label, card title, made-from text, art key, hero centre (0..1), ingredient time fraction within line
ITEMS = [
    ('Rome', 'FIRE PUMP', 'WINE BARREL', 'ep1-rome', .60, .62),
    ('Titanic', 'TELESCOPE', 'A PAIR OF GLASSES', 'ep2-titanic', .70, .62),
    ('Black Death', 'FLEA TRAP', 'CANDLE + SOAPY WATER', 'ep3-black-death', .64, .62),
    ('Pompeii', 'EARTHQUAKE ALARM', 'A BOWL OF WINE', 'ep4-pompeii', .66, .62),
    ('Antarctica', '800-MILE NAVIGATION', 'A CLOCK + A MIRROR', 'ep5-antarctica', .68, .66),
    ('Castle Siege', 'TUNNEL DETECTOR', 'DRUM + DRIED PEAS', 'ep6-castle', .40, .64),
    ('Apollo 13', 'AIR FILTER', 'DUCT TAPE + CARDBOARD', 'ep7-apollo13', .62, .62),
    ('Dunkirk', 'A PIER', 'ARMY TRUCKS', 'ep8-dunkirk', .62, .60),
    ('Egypt', 'TRUE NORTH', 'A STICK + ONE STAR', 'ep9-egypt', .60, .60),
    ('Thermopylae', 'SECRET PATH', 'OAK LEAVES', 'ep10-thermopylae', .76, .62),
]
SUGGEST = ['VIKINGS', 'SAMURAI JAPAN', 'THE AZTECS', 'MOON LANDING']

def font(name, size): return _font(name, int(size))
@lru_cache(None)
def _font(name, size): return ImageFont.truetype(FD + name, size)
BI, BK, BD, SB = 'InterDisplay-BlackItalic.otf', 'Inter-Black.otf', 'Inter-Bold.otf', 'Inter-SemiBold.otf'

def ease_out(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

@lru_cache(None)
def text_sprite(txt, fname, size, fill, stroke=0, shadow=0):
    f = font(fname, size)
    b = f.getbbox(txt, stroke_width=stroke)
    pad = 20 + shadow
    im = Image.new('RGBA', (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((pad - b[0] + shadow, pad - b[1] + shadow), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    d.text((pad - b[0], pad - b[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im, pad

def put(canvas, sprite, x, y, anchor='lt', scale=1.0, alpha=1.0):
    im, pad = sprite
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        pad = pad * scale
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    w, h = im.width - 2 * pad, im.height - 2 * pad
    ox = {'l': 0, 'm': w / 2, 'r': w}[anchor[0]]
    oy = {'t': 0, 'm': h / 2, 'b': h}[anchor[1]]
    canvas.alpha_composite(im, (int(x - ox - pad), int(y - oy - pad)))

def fit_size(txt, fname, size, maxw):
    while size > 20 and font(fname, size).getlength(txt) > maxw: size -= 2
    return size

# ---------- static layers ----------
def make_bg():
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(24, 26, 31), width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(24, 26, 31), width=2)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * np.clip(np.hypot((xx - W / 2) / W, (yy - H * .45) / H) * 1.6, 0, 1)
    a = (np.asarray(im).astype(np.float32) * v[..., None]).astype(np.uint8)
    return Image.fromarray(a).convert('RGBA')
BGL = make_bg()

CX0, CW, CY0, CH = 486, 470, 470, 640   # card box (kept clear of the Shorts right-hand buttons)
def make_card(key, cx, num, title):
    src = Image.open(f'{ART}/{key}-raw.jpg').convert('RGB')
    sw, sh = src.size
    ch = sh * 0.94; cw = ch * CW / CH
    x0 = min(max(0, cx * sw - cw / 2), sw - cw)
    art = src.crop((int(x0), int(sh * 0.02), int(x0 + cw), int(sh * 0.02 + ch))).resize((CW, CH), Image.LANCZOS)
    art = art.convert('RGBA')
    # bottom gradient for the title
    g = Image.new('L', (1, CH)); g.putdata([int(235 * max(0, (y - CH * .55) / (CH * .45)) ** 1.3) for y in range(CH)])
    shade = Image.new('RGBA', (CW, CH), (0, 0, 0, 255)); shade.putalpha(g.resize((CW, CH)))
    art.alpha_composite(shade)
    d = ImageDraw.Draw(art)
    words = title.split(' '); lines = [title]
    if font(BI, 64).getlength(title) > CW - 50 and len(words) > 1:
        lines = [' '.join(words[:len(words) // 2 + len(words) % 2]), ' '.join(words[len(words) // 2 + len(words) % 2:])]
    y = CH - 40
    for ln in reversed(lines):
        s = fit_size(ln, BI, 64, CW - 50)
        put(art, text_sprite(ln, BI, s, (255, 255, 255), 0, 4), CW / 2, y, 'mb'); y -= s * 1.08
    # pill
    pill = f'{num}/10'
    d.rounded_rectangle([22, 22, 22 + 118, 22 + 54], 27, fill=YEL)
    put(art, text_sprite(pill, BK, 32, (0, 0, 0)), 22 + 59, 22 + 27, 'mm')
    mask = Image.new('L', (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, CW - 1, CH - 1], 30, fill=255)
    card = Image.new('RGBA', (CW + 16, CH + 16), (0, 0, 0, 0))
    border = Image.new('L', (CW + 16, CH + 16), 0); ImageDraw.Draw(border).rounded_rectangle([0, 0, CW + 15, CH + 15], 38, fill=255)
    card.paste(Image.new('RGBA', card.size, GOLD + (255,)), (0, 0), border)
    art.putalpha(mask); card.alpha_composite(art, (8, 8))
    # drop shadow
    sh_ = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
    sm = Image.new('L', sh_.size, 0); ImageDraw.Draw(sm).rounded_rectangle([40, 52, 40 + card.width, 52 + card.height], 38, fill=170)
    sh_.putalpha(sm.filter(ImageFilter.GaussianBlur(22)))
    sh_.alpha_composite(card, (40, 40))
    return sh_
CARDS = [make_card(k, cx, i + 1, t) for i, (_, t, _, k, cx, _) in enumerate(ITEMS)]

def make_hook_bg():
    tiles = [Image.open(f'{ART}/{it[3]}-raw.jpg').convert('RGB') for it in ITEMS]
    tw, th = W // 2, H // 5
    im = Image.new('RGB', (W, H))
    for i, t in enumerate(tiles):
        sw, sh = t.size; r = max(tw / sw, th / sh)
        t = t.resize((int(sw * r) + 1, int(sh * r) + 1), Image.LANCZOS)
        cx = ITEMS[i][4] * t.width
        x0 = int(min(max(0, cx - tw / 2), t.width - tw)); y0 = (t.height - th) // 2
        im.paste(t.crop((x0, y0, x0 + tw, y0 + th)), ((i % 2) * tw, (i // 2) * th))
    im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.55)
    return im.convert('RGBA')
HOOKBG = make_hook_bg()
LOGO = Image.open('/home/user/ai-clipper/deliverables/brand/ptt-logo-gold.png').convert('RGBA')
LOGO = LOGO.resize((70, int(LOGO.height * 70 / LOGO.width)), Image.LANCZOS)

LIST_X, LIST_Y, ROW = 58, 492, 62

def frame(t):
    first = marks[1]['start']
    if t < first - 0.12:
        return hook(t)
    c = BGL.copy()
    # header
    hin = ease_out((t - first + 0.12) / 0.3)
    put(c, text_sprite('10 GENIUS HACKS', BI, 96, (255, 255, 255), 3, 6), W / 2, 150, 'mt', alpha=hin)
    put(c, text_sprite('THAT CHANGED HISTORY', BI, 70, YEL, 3, 6), W / 2, 262, 'mt', alpha=hin)
    put(c, text_sprite('(if you had infinite IQ)', SB, 38, (175, 178, 186)), W / 2, 360, 'mt', alpha=hin)
    # which item is active
    cur = -1
    for i in range(10):
        if t >= marks[i + 1]['start'] - 0.05: cur = i
    outro = t >= marks[11]['start'] - 0.1
    # list
    for i in range(10):
        y = LIST_Y + i * ROW
        if i <= cur:
            era = ITEMS[i][0]
            if i == cur and not outro:
                p = ease_out((t - marks[i + 1]['start'] + .05) / .22)
                f = font(BD, 40); w = f.getlength(f'{i + 1}. {era}')
                d = ImageDraw.Draw(c)
                d.rounded_rectangle([LIST_X - 12, y - 8, LIST_X - 12 + (w + 26) * p, y + 50], 10, fill=YEL)
                put(c, text_sprite(f'{i + 1}. {era}', BD, 40, (0, 0, 0)), LIST_X, y, 'lt', alpha=p)
            else:
                put(c, text_sprite(f'{i + 1}. {era}', BD, 40, (238, 238, 240)), LIST_X, y)
        else:
            put(c, text_sprite(f'{i + 1}.', BD, 40, (90, 93, 100)), LIST_X, y)
    if cur >= 0 and not outro:
        m = marks[cur + 1]; k = (t - m['start'] + 0.05) / 0.32
        s = 0.86 + 0.14 * back(k); a = ease_out(k * 1.5)
        cd = CARDS[cur]
        if s != 1: cd = cd.resize((int(cd.width * s), int(cd.height * s)), Image.BILINEAR)
        if a < 1:
            cd = cd.copy(); cd.putalpha(cd.getchannel('A').point(lambda v: int(v * a)))
        dx = int(60 * (1 - ease_out(k)))
        c.alpha_composite(cd, (int(CX0 + CW / 2 - cd.width / 2 + dx), int(CY0 + CH / 2 - cd.height / 2)))
        # made-from
        ti = m['start'] + m['dur'] * ITEMS[cur][5]
        kk = (t - ti) / 0.25
        if kk > 0:
            put(c, text_sprite('MADE FROM', BD, 34, (175, 178, 186)), CX0 + CW / 2, CY0 + CH + 44, 'mt', alpha=ease_out(kk))
            txt = ITEMS[cur][2]
            parts = txt.split(' + ') if ' + ' in txt else [txt]
            if len(parts) == 1 and font(BI, 78).getlength(txt) > CW + 40 and ' ' in txt:
                ws = txt.split(' '); parts = [' '.join(ws[:-1]), ws[-1]]
            y = CY0 + CH + 96
            for j, pt in enumerate(parts):
                lab = pt + (' +' if j < len(parts) - 1 and ' + ' in txt else '')
                sz = fit_size(lab, BI, 78, CW + 60)
                put(c, text_sprite(lab, BI, sz, YEL, 3, 5), CX0 + CW / 2, y, 'mt', scale=0.7 + 0.3 * back(kk), alpha=ease_out(kk * 2))
                y += sz * 1.12
        # progress dots
        for i in range(10):
            x = W / 2 - 9 * 22 + i * 44
            ImageDraw.Draw(c).ellipse([x - 8, 1478 - 8, x + 8, 1478 + 8], fill=YEL if i <= cur else (60, 62, 68))
    if outro:
        outro_layer(c, t - marks[11]['start'] + 0.1)
    # handle
    c.alpha_composite(LOGO, (W // 2 - 230, 1555 - LOGO.height // 2))
    put(c, text_sprite('POWER THROUGH TIME', BK, 34, GOLD), W // 2 - 145, 1555, 'lm')
    return c

def hook(t):
    z = 1.0 + 0.05 * t / 3
    bg = HOOKBG.resize((int(W * z), int(H * z)), Image.BILINEAR)
    c = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    beats = [(0.0, '10', BI, 330, YEL, 640), (0.35, 'GENIUS HACKS', BI, 112, (255, 255, 255), 920),
             (1.05, 'THAT WOULD HAVE', BI, 74, (255, 255, 255), 1090), (1.6, 'CHANGED', BI, 150, YEL, 1190),
             (1.95, 'HISTORY', BI, 150, YEL, 1350)]
    for t0, txt, f, sz, col, y in beats:
        k = (t - t0) / 0.22
        if k <= 0: continue
        if txt in ('CHANGED', 'HISTORY'):
            pass
        put(c, text_sprite(txt, f, sz, col, 5, 10), W / 2, y, 'mt', scale=0.6 + 0.4 * back(k), alpha=ease_out(k * 2))
    return c

def outro_layer(c, u):
    dim = Image.new('RGBA', (W, H), (0, 0, 0, int(170 * ease_out(u / 0.3)))); c.alpha_composite(dim)
    a = ease_out(u / 0.25)
    put(c, text_sprite('COMMENT THE ERA', BI, 92, (255, 255, 255), 3, 6), W / 2, 520, 'mt', scale=0.8 + 0.2 * back(u / .3), alpha=a)
    put(c, text_sprite('FOR EPISODE 11', BI, 92, YEL, 3, 6), W / 2, 630, 'mt', scale=0.8 + 0.2 * back((u - .12) / .3), alpha=ease_out((u - .12) / .25))
    # comment box
    d = ImageDraw.Draw(c)
    bx0, by0, bx1, by1 = 110, 800, 970, 1420
    k = ease_out((u - 0.2) / 0.3)
    oy = int(80 * (1 - k))
    box = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([bx0, by0 + oy, bx1, by1 + oy], 34, fill=(28, 30, 36, int(250 * k)), outline=(70, 72, 80, int(255 * k)), width=3)
    c.alpha_composite(box)
    if k > 0.05:
        put(c, text_sprite('Comments', BD, 40, (240, 240, 242)), bx0 + 44, by0 + 40 + oy, alpha=k)
        d.rounded_rectangle([bx0 + 40, by1 - 120 + oy, bx1 - 40, by1 - 40 + oy], 40, outline=(90, 92, 100), width=3)
        put(c, text_sprite('Which era next? ↓', SB, 36, (160, 163, 170)), bx0 + 76, by1 - 80 + oy, 'lm', alpha=k)
    for j, s in enumerate(SUGGEST):
        kj = (u - 0.45 - j * 0.28) / 0.22
        if kj <= 0: continue
        y = by0 + 130 + j * 92 + oy
        f = font(BK, 44); w = f.getlength(s)
        sc = back(kj)
        d.rounded_rectangle([bx0 + 44, y, bx0 + 44 + (w + 56) * sc, y + 72], 36, fill=YEL if j == 0 else (52, 55, 62))
        put(c, text_sprite(s, BK, 44, (0, 0, 0) if j == 0 else (240, 240, 242)), bx0 + 72, y + 36, 'lm', alpha=ease_out(kj * 2))

if __name__ == '__main__':
    if '--still' in sys.argv:
        for ts in sys.argv[sys.argv.index('--still') + 1:]:
            frame(float(ts)).convert('RGB').save(f'{P}/still_{ts}.png')
    else:
        n = int(END * FPS)
        out = sys.stdout.buffer
        for i in range(n):
            out.write(frame(i / FPS).convert('RGB').tobytes())
