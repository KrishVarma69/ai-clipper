"""'Only 1% can pause at the right time' Reel for @scentedbykrisshna.
A perfume bottle slides across; it lines up with the red outline on exactly one frame.
That frame carries the call to action. Frames near it say 'SOOO CLOSE, N frames off'."""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, N = 1080, 1920, 30, 60          # 2 seconds
HIT = 30                                    # the one aligned frame
CX, CY = 540, 1040                          # outline centre
OUT = sys.argv[1] if len(sys.argv) > 1 else 'pause-challenge.mp4'
BOTTLE = sys.argv[2] if len(sys.argv) > 2 else None   # cut-out PNG of a real bottle
I = '/usr/share/fonts/opentype/inter/'
def F(w, s): return ImageFont.truetype(I + f'Inter-{w}.otf', s)
CTA = ["YOU DID IT!", "Comment  PAUSED", "+ send me this screenshot", "I'll DM you my No. 1", "compliment-getter"]

def bottle():
    bw, bh = 380, 640
    im = Image.new('RGBA', (bw, bh), 0); d = ImageDraw.Draw(im)
    # cap + collar + neck
    d.rounded_rectangle((120, 0, 260, 130), 18, fill=(18, 16, 14, 255))
    d.rectangle((135, 130, 245, 170), fill=(196, 160, 88, 255))
    d.rectangle((150, 170, 230, 200), fill=(150, 112, 50, 255))
    # glass body with amber gradient
    body = Image.new('RGBA', (bw, 440)); g = np.zeros((440, bw, 4), np.uint8)
    t = np.linspace(0, 1, 440)[:, None]
    g[..., 0] = (235 - 90 * t); g[..., 1] = (165 - 95 * t); g[..., 2] = (60 - 40 * t); g[..., 3] = 255
    body = Image.fromarray(g, 'RGBA')
    m = Image.new('L', (bw, 440), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, 439), 46, fill=255)
    im.paste(body, (0, 200), m)
    # highlight + label
    hl = Image.new('RGBA', (bw, bh), 0); ImageDraw.Draw(hl).rounded_rectangle((34, 230, 70, 600), 18, fill=(255, 245, 220, 110))
    im = Image.alpha_composite(im, hl.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    d.rectangle((95, 360, 285, 480), fill=(20, 16, 12, 230)); d.rectangle((95, 360, 285, 480), outline=(196, 160, 88, 255), width=3)
    d.line((125, 405, 255, 405), fill=(196, 160, 88, 255), width=3); d.line((145, 435, 235, 435), fill=(196, 160, 88, 160), width=2)
    return im

def real_bottle(path, h=620):
    b = Image.open(path).convert('RGBA'); b = b.crop(b.getbbox())
    b = b.resize((round(b.width * h / b.height), h), Image.LANCZOS)
    pad = 40; c = Image.new('RGBA', (b.width + 2 * pad, h + 2 * pad), 0)
    glow = Image.new('RGBA', c.size, (255, 180, 90, 0)); ga = Image.new('L', c.size, 0); ga.paste(b.split()[3], (pad, pad))
    glow.putalpha(ga.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
    c.alpha_composite(glow); c.alpha_composite(b, (pad, pad)); return c, b, pad

if BOTTLE:
    B, _raw, _pad = real_bottle(BOTTLE)
    _shape = Image.new('L', B.size, 0); _shape.paste(_raw.split()[3].point(lambda v: 255 if v > 128 else 0), (_pad, _pad))
else:
    B = bottle(); _shape = None
BW, BH = B.size
# outline from the bottle's alpha: dilate minus original, in red
a = _shape if _shape is not None else B.split()[3].point(lambda v: 255 if v > 0 else 0)
ring = Image.fromarray(np.clip(np.array(a.filter(ImageFilter.MaxFilter(17))).astype(int) - np.array(a.filter(ImageFilter.MaxFilter(3))).astype(int), 0, 255).astype(np.uint8))
OUTLINE = Image.new('RGBA', B.size, (235, 30, 30, 255)); OUTLINE.putalpha(ring)

def background():
    g = np.zeros((H, W, 3), np.float32); y = np.linspace(0, 1, H)[:, None]
    g[..., 0] = 40 + 30 * y; g[..., 1] = 26 + 14 * y; g[..., 2] = 20 + 6 * y
    im = Image.fromarray(g.astype(np.uint8)).convert('RGBA')
    bok = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(bok); rng = np.random.default_rng(7)
    for _ in range(26):
        x, yy, r = rng.integers(0, W), rng.integers(300, H - 200), rng.integers(30, 110)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 190, 110, int(rng.integers(18, 50))))
    im = Image.alpha_composite(im, bok.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, CY + BH // 2 + 10, 990, CY + BH // 2 + 30), 10, fill=(15, 11, 9, 160))  # shelf shadow
    return im
BG = background()

def ctext(d, y, s, f, fill, stroke=6):
    w = d.textlength(s, font=f); d.text(((W - w) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def header(d):
    f = F('ExtraBold', 76); parts = [("Only ", 'w'), ("1%", 'y'), (" can pause", 'w')]
    tw = sum(d.textlength(p, font=f) for p, _ in parts); x = (W - tw) / 2
    for p, c in parts:
        d.text((x, 190), p, font=f, fill=(255, 214, 0) if c == 'y' else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(p, font=f)
    ctext(d, 285, "at the right time!", F('ExtraBold', 76), (255, 255, 255), 7)

def frame(i):
    im = BG.copy()
    x = int(round(-250 + i * (CX + 250) / HIT))
    im.alpha_composite(B, (x - BW // 2, CY - BH // 2))
    im.alpha_composite(OUTLINE, (CX - BW // 2, CY - BH // 2))
    d = ImageDraw.Draw(im); header(d)
    off = abs(i - HIT)
    if off == 0:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((70, 1440, 1010, 1790), 36, fill=(0, 0, 0, 170))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        ctext(d, 520, CTA[0], F('ExtraBold', 96), (60, 230, 90), 8)
        ctext(d, 1465, CTA[1], F('ExtraBold', 74), (255, 214, 0), 6)
        for k, s in enumerate(CTA[2:]): ctext(d, 1565 + k * 66, s, F('Bold', 52), (255, 255, 255), 4)
    elif off <= 6:
        ctext(d, 560, "SOOO CLOSE", F('ExtraBold', 92), (255, 255, 255), 8)
        ctext(d, 670, f"{off} frame{'s' if off > 1 else ''} off", F('Bold', 58), (255, 214, 0), 5)
    ctext(d, 1830, "@scentedbykrisshna", F('SemiBold', 40), (235, 220, 200), 3)
    return im.convert('RGB')

def audio(path):   # soft clock tick under the clip; swap for trending audio in the app
    sr = 44100; a = np.zeros(int(sr * N / FPS), np.float32)
    for k in range(8):
        s = int(k * sr / 4); n = 1800; t = np.arange(n) / sr
        a[s:s + n] += 0.35 * np.sin(2 * np.pi * (2200 if k % 2 else 1600) * t) * np.exp(-t * 900)
    open(path, 'wb').write((a * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    audio('/tmp/tick.raw')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 's16le', '-ar', '44100', '-ac', '1', '-i', '/tmp/tick.raw',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        f = frame(i); p.stdin.write(f.tobytes())
        if i in (HIT - 2, HIT, 50): f.save(OUT.replace('.mp4', f'-f{i:02d}.png'))
    p.stdin.close(); p.wait(); print('done', OUT)
