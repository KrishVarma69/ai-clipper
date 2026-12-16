"""Tobacco Chocolat story Reel: 'Two men bought the same bottle.'
Kling clips + hero still, local Kokoro VO (vo*.wav from vo.py), pill labels on top, burned subtitles,
synth ambient pad + whoosh on cuts. python3 render.py out.mp4"""
import json, subprocess, sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100
OUT = sys.argv[1]
I = '/usr/share/fonts/opentype/inter/'
def F(w, s): return ImageFont.truetype(I + f'Inter-{w}.otf', s)
beats = json.load(open('beats.json'))
PAD = 0.55

def read_vo(i):
    with wave.open(f'vo{i}.wav') as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767
    x = np.linspace(0, len(a) - 1, int(len(a) * SR / 24000)); return np.interp(x, np.arange(len(a)), a)

def frames_of(clip, d):
    """Decode a clip to exactly round(d*FPS) frames, re-timed to fit d (speed clamped, trimmed if needed)."""
    n = round(d * FPS)
    if clip == 'hero':
        im = Image.open('../s01-hero.png').convert('RGB')
        for k in range(n):
            z = 1.0 + 0.06 * k / n; w, h = int(W * z), int(H * z)
            yield np.asarray(im.resize((w, h), Image.LANCZOS).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H)))
        return
    src = f'clips/{clip}.mp4'
    L = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    sp = L / d; ss = 0.0
    if sp > 1.6: sp = 1.6; ss = L - d * sp          # too fast: keep the end of the clip (the action)
    vf = f'setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3); yield last
    else:
        p.wait(); return
    for _ in range(n - _): yield last                 # hold last frame if the clip ran short
    p.wait()

def pill(d, text):
    f = F('ExtraBold', 60); tw = d.textlength(text, font=f); x0 = (W - tw) / 2 - 44
    d.rounded_rectangle((x0, 240, x0 + tw + 88, 352), 56, fill=(24, 14, 8, 215), outline=(214, 170, 110, 255), width=4)
    d.text((W / 2, 296), text, font=f, fill=(244, 222, 186, 255), anchor='mm')

def chunks(vo):
    for a, b in [('Tobacco Chocolat', 'Tobacco~Chocolat'), ('first guy', 'first~guy'), ('gave it', 'gave~it'), ('in to', 'in~to'), ('Neck, shirt', 'Neck,~shirt')]:
        vo = vo.replace(a, b)
    words = vo.replace('...', ' ...').split(); out, cur = [], []
    for w in words:
        if w == '...': out.append(cur); cur = []; continue
        if cur and len(' '.join(cur + [w])) > 22:
            carry = [cur.pop()] if len(cur) > 1 and cur[-1].lower() in ('the', 'a', 'to', 'from', 'of', 'in', 'is', 'on', 'it') else []
            out.append(cur); cur = carry
        cur.append(w)
        if w[-1] in '.?!,': out.append(cur); cur = []
    if cur: out.append(cur)
    return [' '.join(c).replace('~', ' ') for c in out if c]

def sub(d, text):
    f = F('ExtraBold', 70); y = 1440
    for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-3, -3), (3, 3), (-3, 3), (3, -3)]:
        d.text((W / 2 + dx, y + dy), text, font=f, fill=(15, 8, 4, 255), anchor='mm')
    d.text((W / 2, y), text, font=f, fill=(255, 248, 236, 255), anchor='mm')

def endcard(d, a):
    al = int(255 * a)
    d.rounded_rectangle((150, 1500, W - 150, 1700), 36, fill=(20, 11, 6, int(200 * a)), outline=(214, 170, 110, al), width=3)
    d.text((W / 2, 1560), 'Tobacco Chocolat', font=F('SemiBold', 58), fill=(244, 222, 186, al), anchor='mm')
    d.text((W / 2, 1640), '2 sprays or 12? Comment below', font=F('Medium', 44), fill=(255, 248, 236, al), anchor='mm')

# ---------- timeline ----------
durs = [max(2.6, b['vo_dur'] + PAD) for b in beats]
durs[-1] += 1.6                                        # hold the end card
total = sum(durs); NT = int(total * SR)
vo = np.zeros(NT); starts = np.cumsum([0] + durs[:-1])
for i, s in enumerate(starts):
    a = read_vo(i); i0 = int((s + 0.25) * SR); vo[i0:i0 + len(a)] += a[:NT - i0]

def music(n):
    t = np.arange(n) / SR; out = np.zeros(n)
    chords = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]]   # Am F G Em, low and warm
    bar = 4.0
    for b in range(int(n / SR / bar) + 1):
        i0 = int(b * bar * SR); L = min(int(bar * 1.5 * SR), n - i0)
        if L <= 0: break
        tt = np.arange(L) / SR; env = np.minimum(tt / 0.8, 1) * np.exp(-tt * 0.35)
        for m in chords[b % 4]:
            f = 440 * 2 ** ((m - 69) / 12)
            out[i0:i0 + L] += .03 * env * (np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 2.003 * f * tt))
    for k in range(int(n / SR / 2) + 1):               # soft heartbeat kick every 2s
        i0 = int(k * 2 * SR); L = min(int(.3 * SR), n - i0)
        if L <= 0: break
        tt = np.arange(L) / SR; out[i0:i0 + L] += .18 * np.sin(2 * np.pi * np.cumsum(np.linspace(80, 38, L)) / SR) * np.exp(-tt * 14)
    return out

def whoosh(L):
    r = np.random.default_rng(L).uniform(-1, 1, L); tt = np.arange(L) / SR
    sm = np.convolve(r, np.ones(30) / 30, 'same'); env = np.sin(np.pi * tt / tt[-1]) ** 2
    return .25 * sm * env

mus = music(NT)
for s in starts[1:]:
    L = int(.6 * SR); i0 = max(0, int((s - .35) * SR)); mus[i0:i0 + L] += whoosh(L)[:NT - i0]
duck = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same')
mix = vo * 1.0 + mus * (1 - .55 * np.clip(duck * 3, 0, 1))
mix = np.clip(mix / max(1e-6, np.abs(mix).max()) * .92, -1, 1)
raw = OUT + '.pcm'; open(raw, 'wb').write((mix * 32767).astype(np.int16).tobytes())

enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i, b in enumerate(beats):
    d = durs[i]; cs = chunks(b['vo']); lens = np.array([len(c) for c in cs], float)
    vd = b['vo_dur']; edges = 0.25 + np.concatenate([[0], np.cumsum(lens / lens.sum() * vd)])
    for k, fr in enumerate(frames_of(b['clip'], d)):
        t = k / FPS
        im = Image.fromarray(fr).convert('RGBA'); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        pill(dr, b['pill'])
        j = int(np.searchsorted(edges, t, 'right') - 1)
        if 0 <= j < len(cs) and t < 0.25 + vd + 0.3: sub(dr, cs[j])
        if i == len(beats) - 1 and t > vd + 0.4: endcard(dr, min(1, (t - vd - 0.4) / 0.5))
        im = Image.alpha_composite(im, ov).convert('RGB')
        enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
print(OUT, f'{total:.1f}s')
