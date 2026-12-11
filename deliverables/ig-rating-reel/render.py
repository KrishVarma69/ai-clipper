"""'Rating my collection' Reel for @scentedbykrisshna, built from the user's own bottle photos.
Format: shelf intro -> one bottle at a time on the same oak table, score to the right climbing to 10/10,
name at the bottom -> comment prompt. Usage: python3 render.py <cutout_dir> <out.mp4>"""
import subprocess, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
CUT, OUT = sys.argv[1], sys.argv[2]
I = '/usr/share/fonts/opentype/inter/'
def F(w, s): return ImageFont.truetype(I + f'Inter-{w}.otf', s)

BOTTLES = [  # (cutout, brand, name, score)
    ('c2', 'GIVENCHY', 'Gentleman Society Sport', '7.5/10'),
    ('c4', 'BDK PARFUMS', 'Velvet Tonka', '8/10'),
    ('c6', 'DIOR', 'Tobacolor', '8.5/10'),
    ('c5', 'AMOUAGE', 'Outlands', '9/10'),
    ('c3', 'TOM FORD', 'Ombre Leather Parfum', '10/10'),
]
INTRO, EACH, OUTRO = 1.8, 1.75, 2.2

def oak():
    rng = np.random.default_rng(7); h, w = 2600, 2600
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    k = np.ones(301, np.float32) / 301                     # stretch noise along the grain
    fib = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), 1, n[:, ::4])
    fib = np.repeat(fib, 4, 1)[:, :w] * 9
    y = np.arange(h)[:, None].astype(np.float32); x = np.arange(w)[None, :].astype(np.float32)
    warp = 3 * np.sin(x / 420 + y / 900) + 1.5 * np.sin(x / 130)
    rings = .5 + .5 * np.sin((y + warp) / 5.0 + 2.5 * np.sin(y / 61)) ** 3
    g = .55 + .18 * rings + .5 * fib + rng.normal(0, .025, (h, w))
    plank = (y // 360).astype(int); g += ((plank * 37) % 5 - 2) * .025
    g -= .25 * (np.abs((y % 360) - 0) < 2)                 # plank seams
    g = np.clip(g, 0, 1)
    base = np.array([205, 160, 108.]); dark = np.array([150, 106, 64.])
    img = (dark + (base - dark) * g[..., None]).astype(np.uint8)
    im = Image.fromarray(img).rotate(-28, resample=Image.BICUBIC).crop((760, 340, 760 + W, 340 + H))
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-380, -240, W + 380, H + 240), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(im, Image.blend(im, Image.new('RGB', (W, H), (40, 26, 16)), .6), v)

def load(k, hmax):
    im = Image.open(f'{CUT}/{k}_cut.png').convert('RGBA')
    a = im.getchannel('A').point(lambda v: 255 if v > 128 else 0); im.putalpha(a); im = im.crop(a.getbbox())
    s = hmax / im.height; return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

def put(can, spr, cx, cy, ang=0, sh=True):
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - spr.width / 2), int(cy - spr.height / 2)
    if sh:   # soft contact shadow, offset down-right like window light
        P = 80; a = Image.new('L', (spr.width + 2 * P, spr.height + 2 * P), 0)
        a.paste(spr.getchannel('A').point(lambda v: int(v * .5)), (P, P)); a = a.filter(ImageFilter.GaussianBlur(26))
        shadow = Image.new('RGBA', a.size, (20, 10, 4, 0)); shadow.putalpha(a)
        can.alpha_composite(shadow, (max(0, x + 30 - P), max(0, y + 36 - P)))
    can.paste(spr, (x, y), spr)

def txt(d, s, xy, f, anchor='mm', fill=(255, 255, 255)):
    d.text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, 120), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

BG = oak()
SPR = {k: load(k, 760) for k, *_ in BOTTLES}
SMALL = {k: load(k, 330) for k, *_ in BOTTLES}

def frame(t):
    can = BG.copy().convert('RGBA'); d = ImageDraw.Draw(can)
    if t < INTRO:   # all five lined up
        for i, (k, *_ ) in enumerate(BOTTLES):
            put(can, SMALL[k], 140 + i * 200, 1010 + (i % 2) * 70)
        txt(d, 'Rating my collection', (540, 700), F('SemiBold', 54))
        txt(d, 'Part 1', (540, 772), F('Regular', 40))
        return can
    t2 = t - INTRO
    if t2 < EACH * len(BOTTLES):
        i = int(t2 // EACH); u = t2 - i * EACH; k, brand, name, score = BOTTLES[i]
        slide = max(0, 1 - u / .18) ** 2                               # quick swap in from the left, like a hand
        bob = 6 * math.sin(t * 2.3); ang = 4 * math.sin(t * 1.7) - 3
        put(can, SPR[k], 470 - slide * 700, 930 + bob, ang)
        if u > .25:
            big = score == '10/10'; f = F('Bold', 74 if big else 58)
            col = (255, 214, 120) if big else (255, 255, 255)
            txt(d, score, (900, 930), f, fill=col)
        txt(d, brand, (540, 1420), F('SemiBold', 38)); txt(d, name, (540, 1470), F('Regular', 36))
        return can
    put(can, SPR['c3'], 470, 930 + 6 * math.sin(t * 2.3), 4 * math.sin(t * 1.7) - 3)
    txt(d, '10/10', (900, 930), F('Bold', 74), fill=(255, 214, 120))
    txt(d, "What's your 10/10?", (540, 1400), F('SemiBold', 58))
    txt(d, 'Comment below', (540, 1475), F('Regular', 40))
    return can

def audio(dur):   # soft lo-fi: warm chords + kick/hat, a click on every bottle swap
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]
    bar = EACH * 2
    for b in range(int(dur / bar) + 1):
        i0 = int(b * bar * SR); L = min(int(bar * SR), n - i0)
        if L <= 0: break
        tt = np.arange(L) / SR; env = np.exp(-tt * 1.1)
        for m in chords[b % 4]:
            f = 440 * 2 ** ((m - 69) / 12); out[i0:i0 + L] += .045 * env * (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt))
    beat = EACH / 2
    for k in range(int(dur / beat) + 1):
        i0 = int(k * beat * SR); L = min(int(.25 * SR), n - i0)
        if L <= 0: break
        tt = np.arange(L) / SR
        if k % 2 == 0: out[i0:i0 + L] += .35 * np.sin(2 * np.pi * np.cumsum(np.linspace(110, 45, L)) / SR) * np.exp(-tt * 18)
        else: out[i0:i0 + L] += .07 * np.random.default_rng(k).uniform(-1, 1, L) * np.exp(-tt * 40)
    for i in range(len(BOTTLES)):
        i0 = int((INTRO + i * EACH) * SR); L = int(.05 * SR)
        out[i0:i0 + L] += .2 * np.random.default_rng(i + 50).uniform(-1, 1, L) * np.exp(-np.arange(L) / SR * 90)
    i0 = int((INTRO + 4 * EACH + .25) * SR); L = int(.6 * SR); tt = np.arange(L) / SR   # 10/10 sparkle
    for m in (84, 88, 91, 96):
        out[i0:i0 + L] += .05 * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * np.exp(-tt * 5)
    return np.clip(out, -1, 1)

dur = INTRO + EACH * len(BOTTLES) + OUTRO
raw = OUT + '.raw'; open(raw, 'wb').write((audio(dur) * 30000).astype(np.int16).tobytes())
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5',
                      '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                      '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait()
import os; os.remove(raw)
