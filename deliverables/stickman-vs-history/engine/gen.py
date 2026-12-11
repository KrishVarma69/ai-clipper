"""Compose frames (16:9 long + 9:16 Shorts), synthesize chiptune music + SFX, encode with ffmpeg."""
import math, subprocess, sys, numpy as np
from PIL import Image, ImageDraw
from px import *
import importlib, os
rome = importlib.import_module(os.environ.get('EP', 'rome'))
ERA = getattr(rome, 'ERA', 'ANCIENT ROME . 80 AD')

FPS, SR = 30, 44100

# ------------------------------------------------------------------ overlays
def overlay_long(r, t):
    img = r['img'].copy()
    if r.get('label'):
        w = text_w(r['label']) + 10; box(img, 4, 24, 4 + w, 38, fill=(160, 25, 35), border=(240, 190, 60)); text(img, r['label'], 9, 28)
    if r.get('fact'):
        lines = wrap(r['fact'], 50); h = len(lines) * 9 + 8; y0 = 178 - h
        box(img, 6, y0, 314, 177, fill=(15, 20, 60), border=(250, 205, 70))
        for i, ln in enumerate(lines): text(img, ln, 12, y0 + 5 + i * 9, (255, 255, 255))
    return img

def overlay_short(r, t, hook, sub):
    can = Image.new('RGB', (180, 320), (12, 10, 20)); d = ImageDraw.Draw(can)
    d.rectangle((0, 0, 180, 62), fill=(150, 22, 32)); d.rectangle((0, 62, 180, 64), fill=(240, 190, 60))
    if t < 2.8:
        for i, ln in enumerate(wrap(hook, 14)[:3]): ctext(can, ln, 6 + i * 18, (255, 255, 255), 2, 180)
    else:
        ctext(can, 'STICKMAN', 8, (255, 255, 255), 2, 180); ctext(can, 'VS. HISTORY', 26, (250, 205, 70), 2, 180)
        ctext(can, sub, 48, (255, 230, 200), 1, 180)
    world = r['img']; cx = int(min(max(r['hx'] - 90, 0), 140))
    can.paste(world.crop((cx, 0, cx + 180, 180)), (0, 66))
    if r.get('fact'):
        lines = wrap(r['fact'], 27)[:6]
        for i, ln in enumerate(lines): ctext(can, ln, 252 + i * 10, (255, 255, 255), 1, 180)
    else:
        ctext(can, ERA, 262, (250, 205, 70), 1, 180)
    return can

# ------------------------------------------------------------------ audio
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def hz(midi): return 440 * 2 ** ((midi - 69) / 12)
def sq(f, n, duty=.25):
    t = np.arange(n) / SR; return np.where((t * f) % 1 < duty, 1.0, -1.0)
def tri(f, n):
    t = np.arange(n) / SR; return 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
def env(n, a=.005, r=.06):
    e = np.ones(n); A = int(a * SR); R = min(int(r * SR), n)
    if A: e[:A] = np.linspace(0, 1, A)
    e[-R:] *= np.linspace(1, 0, R); return e
def noise(n, seed=0): return np.random.default_rng(seed).uniform(-1, 1, n)

PROG = {'street': ([0, 9, 5, 7], 60, 150, 'maj'), 'circus': ([9, 5, 0, 7], 60, 172, 'min'),
        'boss': ([9, 9, 5, 4], 57, 160, 'min'), 'intro': ([0, 5, 7, 7], 60, 140, 'maj'),
        'card': ([0, 0, 7, 7], 60, 140, 'maj'), 'end': ([0, 5, 7, 0], 60, 132, 'maj'), 'night': ([9, 5, 0, 4], 57, 112, 'min')}
LEAD = [0, 2, 4, 2, 1, 2, 4, 6, 4, 2, 1, 0, 1, 2, 3, 4]       # chord-tone indices per 16th (rests = -1 applied)
RHY = [1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1]

def music(kind, dur):
    if kind == 'quiet': return np.zeros(int(dur * SR))
    roots, base, bpm, q = PROG[kind]; st = 60 / bpm / 4; n = int(dur * SR); out = np.zeros(n)
    third = 4 if q == 'maj' else 3
    steps = int(dur / st) + 1
    for k in range(steps):
        bar, s16 = (k // 16) % 4, k % 16; root = base + roots[bar] - 12 * (roots[bar] > 7)
        if roots[bar] == 4 and q == 'min': chord = [root, root + 4, root + 7, root + 11]   # E major in boss
        else: chord = [root, root + third, root + 7, root + 12]
        i0 = int(k * st * SR); L = int(st * SR)
        if i0 >= n: break
        seg_ = slice(i0, min(n, i0 + L))
        m = seg_.stop - seg_.start
        if kind in ('card',) and k > 24: continue
        if RHY[(s16 + bar * 3) % 16] or kind == 'boss':                       # lead
            idx = LEAD[(s16 + bar * 5) % 16]; f = hz(chord[idx % 4] + 12 * (idx // 4) + 12)
            out[seg_] += .10 * sq(f, m, .25 if kind != 'boss' else .125)[:m] * env(m, r=.05)
        if s16 % 2 == 0:                                                       # bass
            f = hz(chord[0] - 12 + (7 if s16 % 8 == 4 else 0)); out[seg_] += .20 * tri(f, m)[:m] * env(m, r=.03)
        if kind not in ('card', 'night') or (kind == 'night' and False):                                              # drums
            if s16 % 8 == 0: kk = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 40, m)) / SR) * env(m, r=.08); out[seg_] += .35 * kk
            if s16 % 8 == 4: out[seg_] += .14 * noise(m, k) * env(m, r=.07)
            if s16 % 2 == 1: out[seg_] += .05 * noise(m, k + 7) * env(m, r=.02)
    return out

def sweep(f0, f1, d, wav='sq', v=.3):
    n = int(d * SR); f = np.linspace(f0, f1, n); ph = np.cumsum(f) / SR
    w = np.where(ph % 1 < .5, 1., -1.) if wav == 'sq' else np.sin(2 * np.pi * ph)
    return v * w * env(n, r=min(.05, d / 2))

def notes(seq, d=.08, v=.25):
    return np.concatenate([v * sq(hz(m), int(d * SR), .5) * env(int(d * SR), r=.03) for m in seq])

def sfx(name):
    if name == 'jump': return sweep(300, 900, .14)
    if name == 'hop': return sweep(500, 1000, .07, v=.2)
    if name == 'coin': return notes([83, 88], .07)
    if name == 'bounce': return sweep(200, 700, .18)
    if name == 'land': return .4 * noise(int(.1 * SR), 3) * env(int(.1 * SR), r=.08)
    if name == 'skid': return .25 * noise(int(.3 * SR), 4) * np.linspace(1, 0, int(.3 * SR))
    if name == 'fall': return sweep(1200, 150, 1.2, 'sin', .25)
    if name == 'lose': return notes([67, 64, 60, 55], .14)
    if name == 'climb': return np.concatenate([sweep(400 + i * 40, 500 + i * 40, .05, v=.12) for i in range(12)] + [np.zeros(int(.12 * SR))] * 0)
    if name == 'slide': return .18 * noise(int(5.8 * SR), 9) * np.linspace(.6, 1, int(5.8 * SR))
    if name == 'splash': return .4 * noise(int(.5 * SR), 5) * env(int(.5 * SR), r=.45)
    if name == 'yay': return notes([72, 76, 79, 84], .09)
    if name == 'zoom': return sweep(200, 90, .9, 'sq', .15)
    if name == 'warp': return sweep(300, 1500, .4, 'sin', .25)
    if name == 'portal': return np.concatenate([sweep(200, 600, .25, 'sin', .2), sweep(600, 200, .25, 'sin', .2)] * 3)
    if name == 'crowd':
        n = int(2.5 * SR); x = noise(n, 11); x = np.convolve(x, np.ones(30) / 30, 'same'); return .5 * x * env(n, a=.4, r=1.2)
    if name in ('charge', 'rumble'):
        n = int(1.5 * SR); return .35 * np.convolve(noise(n, 12), np.ones(80) / 80, 'same') * env(n, a=.2, r=.5)
    if name == 'swing': return .3 * noise(int(.15 * SR), 13) * np.linspace(0, 1, int(.15 * SR))
    if name == 'clunk': return .5 * np.sin(2 * np.pi * 90 * np.arange(int(.2 * SR)) / SR) * env(int(.2 * SR), r=.15)
    if name == 'drop': return notes([60, 55], .12, .2)
    if name == 'fanfare': return notes([60, 64, 67, 72, 67, 72], .12, .22)
    if name == 'tally': return np.concatenate([notes([84], .03, .12)] * 30)
    if name == 'horn':
        n = int(1.4 * SR); tt = np.arange(n) / SR
        w = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (110, 138.6)) * .5
        return .22 * np.convolve(w, np.ones(12) / 12, 'same') * env(n, a=.08, r=.3)
    if name == 'bell':
        n = int(.5 * SR); tt = np.arange(n) / SR; return .3 * (np.sin(2 * np.pi * 1760 * tt) + .4 * np.sin(2 * np.pi * 4400 * tt)) * np.exp(-tt * 7)
    if name == 'shovel':
        return np.concatenate([.3 * noise(int(.1 * SR), 21) * env(int(.1 * SR), r=.08), sfx('clunk') * .5])
    if name == 'water':
        n = int(3.0 * SR); return .3 * np.convolve(noise(n, 31), np.ones(40) / 40, 'same') * env(n, a=.6, r=1.0)
    if name == 'scrape':
        n = int(1.6 * SR); tt = np.arange(n) / SR
        return .3 * (noise(n, 41) * .6 + np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(90, 40, n)) / SR)) * .4) * env(n, a=.05, r=.5)
    return np.zeros(1)

def scene_audio(sc):
    fn, dur, events, kind = sc; out = music(kind, dur) * .55
    for t0, name in events:
        s = sfx(name); i = int(t0 * SR); e = min(len(out), i + len(s)); out[i:e] += s[:e - i]
    return out

def write_wav_raw(a, path):
    a = np.clip(a, -1, 1); open(path, 'wb').write((a * 30000).astype(np.int16).tobytes())

# ------------------------------------------------------------------ encode
def encode(frames, audio, out, size):
    raw = out + '.raw'; write_wav_raw(audio, raw)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-',
                          '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw,
                          '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    import os; os.remove(raw)

def long_frames():
    for sc in rome.SCENES:
        fn, dur = sc[0], sc[1]
        for i in range(int(dur * FPS)):
            t = i / FPS; yield overlay_long(fn(t), t).resize((1920, 1080), Image.NEAREST)

def short_frames(sc, hook, sub, cover):
    fn, dur = sc[0], sc[1]
    for _ in range(15): yield cover
    for i in range(int(dur * FPS)):
        t = i / FPS; yield overlay_short(fn(t), t, hook, sub).resize((1080, 1920), Image.NEAREST)

def short_cover(sc, hook, t_pick):
    r = sc[0](t_pick); c = overlay_short(r, 0, hook, '')
    return c.resize((1080, 1920), Image.NEAREST)

SHORTS_ROME = [  # scene index, hook, subtitle, cover moment
    (3, "HE CAN'T JUMP THIS GAP...", 'LEVEL 1-2 . THE AQUEDUCT', 15.0),
    (4, 'CROSS THE CHARIOT RACE!', 'LEVEL 1-3 . CIRCUS MAXIMUS', 7.0),
    (5, 'BOSS FIGHT: THE GLADIATOR', 'LEVEL 1-4 . THE COLOSSEUM', 6.0),
]

SHORTS = getattr(rome, 'SHORTS', SHORTS_ROME)
PREFIX = getattr(rome, 'PREFIX', 'ep1'); LONG = getattr(rome, 'LONG', 'ep1-rome-LONG.mp4')

if __name__ == '__main__':
    outdir = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    if what in ('all', 'long'):
        audio = np.concatenate([scene_audio(sc) for sc in rome.SCENES])
        encode(long_frames(), audio, f'{outdir}/{LONG}', (1920, 1080)); print('long done')
    if what in ('all', 'shorts'):
        for k, (si, hook, sub, tc) in enumerate(SHORTS, 1):
            sc = rome.SCENES[si]; cover = short_cover(sc, hook, tc)
            cover.save(f'{outdir}/{PREFIX}-short{k}-cover.jpg', quality=92)
            audio = np.concatenate([np.zeros(int(.5 * SR)), scene_audio(sc)])
            encode(short_frames(sc, hook, sub, cover), audio, f'{outdir}/{PREFIX}-short{k}.mp4', (1080, 1920)); print('short', k)
