"""Original flat 2.5D illustrations drawn with Pillow, returned as moving layers.

Each scene returns a list of layers, back to front. A layer is (image, x, y) where
x and y are FFmpeg overlay expressions in `t` (seconds) and `d` (shot length).
Layers are rigid: they move but never warp or morph.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920


def _rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _layer(w=W, h=H):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _gradient(top, bottom):
    strip = Image.new("RGB", (1, H))
    a, b = _rgb(top), _rgb(bottom)
    for y in range(H):
        k = y / (H - 1)
        strip.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return strip.resize((W, H)).convert("RGBA")


def _figure(draw, x, y, s, color=(12, 10, 14, 255), running=True):
    """The recurring lone figure ("you"), feet at (x, y)."""
    draw.ellipse([x - 16 * s, y - 150 * s, x + 16 * s, y - 118 * s], fill=color)
    width = max(2, int(20 * s))
    draw.line([x + 4 * s, y - 118 * s, x - 6 * s, y - 62 * s], fill=color, width=int(28 * s))
    lean = 1 if running else 0.35
    draw.line([x - 6 * s, y - 62 * s, x - 44 * s * lean, y - 30 * s, x - 62 * s * lean, y], fill=color, width=width, joint="curve")
    draw.line([x - 6 * s, y - 62 * s, x + 30 * s * lean, y - 40 * s, x + 24 * s * lean, y], fill=color, width=width, joint="curve")
    draw.line([x, y - 104 * s, x + 48 * s * lean, y - 92 * s, x + 58 * s * lean, y - 120 * s], fill=color, width=int(14 * s), joint="curve")
    draw.line([x, y - 104 * s, x - 42 * s * lean, y - 74 * s], fill=color, width=int(14 * s))


def _skyline(draw, rng, base, color, min_h, max_h, windows):
    x = -100
    while x < 1500:
        w, h = rng.randint(120, 230), rng.randint(min_h, max_h)
        draw.rectangle([x, base - h, x + w, H], fill=color)
        draw.rectangle([x - 8, base - h - 18, x + w + 8, base - h], fill=color)
        for wy in range(base - h + 40, base - 40, 90):
            for wx in range(x + 24, x + w - 40, 60):
                if rng.random() < 0.55:
                    draw.rectangle([wx, wy, wx + 26, wy + 46], fill=windows)
        x += w + rng.randint(6, 26)


def _particles(rng, color, count, size, w=W, h=H * 2):
    img, draw = _layer(w, h)
    for _ in range(count):
        x, y, r = rng.randrange(w), rng.randrange(h // 2), rng.randint(*size)
        for yy in (y, y + h // 2):  # tiles vertically so it can scroll forever
            draw.ellipse([x - r, yy - r, x + r, yy + r], fill=color)
    return img


def _fall(img, speed):
    return (img, "0", f"-mod(-t*{speed},{H})-0" if speed < 0 else f"mod(t*{speed},{H})-{H}")


def _wave_shape(draw, rng, crest, body, shine, width, height, top, front=True):
    """A surge travelling left to right; with `front` its leading edge curls forward."""
    nose = width - 420 if front else width
    points = [(x, top + (x / width) * 260 + math.sin(x / 130) * 45 + math.sin(x / 47) * 18)
              for x in range(0, nose + 1, 20)]
    if front:
        x0, y0 = points[-1]
        for dx, dy in ((70, -30), (150, -20), (225, 45), (262, 130), (235, 185), (205, 140), (175, 150),
                       (190, 260), (250, 420), (320, 640), (400, 900)):
            points.append((x0 + dx, min(height, y0 + dy)))
    draw.polygon([(0, height), *points, (points[-1][0], height)], fill=body)
    draw.line(points, fill=crest, width=34, joint="curve")
    for _ in range(46):
        x = rng.randrange(0, nose - 200)
        y = rng.randrange(int(top + x / width * 260) + 110, height - 70)
        draw.arc([x, y, x + rng.randint(90, 200), y + 60], 200, 340, fill=shine, width=10)


# ------------------------------------------------------------------ history ---

def wave(rng, accent, p):
    tone = p.get("tone", "molasses")
    body, crest, shine = {
        "molasses": ((66, 32, 12, 255), (150, 84, 30, 255), (112, 60, 22, 255)),
        "water": ((18, 58, 92, 255), (170, 215, 235, 255), (60, 120, 160, 255)),
        "lava": ((170, 46, 8, 255), (255, 186, 40, 255), (255, 110, 20, 255)),
    }[tone]
    sky = _gradient("#2a1024", "#e8702a")
    far, d = _layer(1500)
    _skyline(d, rng, 1250, (58, 26, 40, 255), 260, 560, (255, 190, 90, 150))
    street, d = _layer()
    d.polygon([(0, 1420), (W, 1420), (W, H), (0, H)], fill=(28, 16, 22, 255))
    d.polygon([(470, 1420), (610, 1420), (980, H), (100, H)], fill=(52, 32, 34, 255))
    person, d = _layer()
    _figure(d, 760, 1600, 2.1)
    surge, d = _layer(1700, 1500)
    _wave_shape(d, rng, crest, body, shine, 1700, 1500, 120)
    reach = float(p.get("reach", 0.55))
    return [(sky, "0", "0"), (far, "-200-18*t", "0"), (street, "0", "0"),
            (person, f"26*t", "7*abs(sin(9*t))"),
            (surge, f"-1640+{int(1080 * reach)}+{int(260 / max(p.get('_d', 3), 1))}*t", "640+16*sin(5*t)"),
            _fall(_particles(rng, (*crest[:3], 190), 70, (4, 13)), 520)]


def tank(rng, accent, p):
    bg = _gradient("#10141f", "#3b2030")
    tank_img, d = _layer()
    d.rounded_rectangle([150, 460, 830, 1360], 40, fill=(92, 100, 112, 255), outline=(200, 205, 215, 255), width=10)
    d.rectangle([185, 660, 795, 1330], fill=(78, 38, 14, 255))
    for y in range(520, 1340, 140):
        d.line([150, y, 830, y], fill=(150, 158, 170, 255), width=6)
        for x in range(180, 830, 62):
            d.ellipse([x - 7, y - 20, x + 7, y - 6], fill=(215, 218, 226, 255))
    d.ellipse([150, 400, 830, 520], fill=(120, 128, 140, 255), outline=(200, 205, 215, 255), width=8)
    for x in (230, 490, 750):
        d.rectangle([x - 22, 1360, x + 22, 1480], fill=(80, 86, 96, 255))
    cracks, d = _layer()
    path = [(490, 660)]
    for y in range(720, 1340, 70):
        path.append((path[-1][0] + rng.randint(-55, 55), y))
    d.line(path, fill=(*_rgb(accent), 255), width=13, joint="curve")
    arrows, d = _layer()
    for y in (820, 1000, 1180):
        for x0, sign in ((380, -1), (600, 1)):
            d.line([x0, y, x0 + sign * 130, y], fill=(255, 92, 60, 255), width=20)
            d.polygon([(x0 + sign * 180, y), (x0 + sign * 122, y - 36), (x0 + sign * 122, y + 36)], fill=(255, 92, 60, 255))
    ground, d = _layer()
    d.rectangle([0, 1470, W, H], fill=(26, 18, 22, 255))
    _figure(d, 930, 1540, 0.9, (230, 226, 214, 255), running=False)
    return [(bg, "0", "0"), (ground, "0", "0"), (tank_img, "5*sin(31*t)", "0"),
            (cracks, "5*sin(31*t)", "3*sin(23*t)"), (arrows, "0", "12*sin(7*t)"),
            _fall(_particles(rng, (255, 200, 150, 120), 50, (2, 6)), 190)]


def cutaway(rng, accent, p):
    """Cross-section: a building sliced open while the flood climbs inside it."""
    bg = _gradient("#1b1b30", "#8a3f22")
    house, d = _layer()
    d.rectangle([140, 420, 940, 1500], fill=(216, 190, 158, 255), outline=(60, 34, 26, 255), width=18)
    d.polygon([(110, 430), (540, 220), (970, 430)], fill=(122, 44, 34, 255))
    for y in (780, 1140):
        d.rectangle([140, y, 940, y + 34], fill=(96, 62, 42, 255))
    for x, y in ((240, 500), (640, 500), (240, 860), (640, 860), (240, 1220)):
        d.rectangle([x, y, x + 190, y + 200], fill=(90, 130, 160, 255), outline=(60, 34, 26, 255), width=12)
        d.line([x + 95, y, x + 95, y + 200], fill=(60, 34, 26, 255), width=10)
    _figure(d, 740, 778, 1.5)
    flood, d = _layer(1320, 1200)
    pts = [(0, 1200)] + [(x, 60 + math.sin(x / 90) * 28) for x in range(0, 1321, 30)] + [(1320, 1200)]
    d.polygon(pts, fill=(70, 34, 12, 225))
    d.line(pts[1:-1], fill=(170, 100, 38, 255), width=18)
    rise = int(p.get("rise", 150))
    return [(bg, "0", "0"), (house, "7*sin(17*t)", "0"),
            (flood, "-120+90*sin(2.3*t)", f"{int(p.get('level', 1330))}-{rise}*t"),
            _fall(_particles(rng, (150, 90, 40, 170), 36, (5, 12)), 340)]


def city_map(rng, accent, p):
    bg = Image.new("RGBA", (W, H), (222, 205, 170, 255))
    d = ImageDraw.Draw(bg)
    for x in range(-200, W + 200, 170):
        d.line([x, 0, x + 220, H], fill=(186, 166, 130, 255), width=22)
    for y in range(120, H, 210):
        d.line([0, y, W, y - 90], fill=(186, 166, 130, 255), width=22)
    d.polygon([(760, 0), (W, 0), (W, H), (600, H), (700, 1200)], fill=(92, 140, 160, 255))
    spread, d = _layer(1400, 1400)
    for r, a in ((640, 70), (470, 110), (300, 170)):
        pts = [(700 + math.cos(k / 36 * math.tau) * r * rng.uniform(0.78, 1.15),
                700 + math.sin(k / 36 * math.tau) * r * rng.uniform(0.78, 1.15)) for k in range(36)]
        d.polygon(pts, fill=(96, 46, 14, a))
    pin, d = _layer()
    d.polygon([(430, 930), (370, 820), (490, 820)], fill=(*_rgb(accent), 255))
    d.ellipse([360, 730, 500, 870], fill=(*_rgb(accent), 255), outline=(40, 20, 10, 255), width=10)
    d.ellipse([405, 775, 455, 825], fill=(40, 20, 10, 255))
    grow = f"{int(p.get('speed', 90))}*t"
    return [(bg, "0", "0"), (spread, f"-470+{grow}*0.35", f"230+{grow}"),
            (pin, "0", "-22*abs(sin(5*t))")]


def debris(rng, accent, p):
    bg = _gradient("#2a1420", "#c05a24")
    layers = [(bg, "0", "0")]
    variant = p.get("variant", "")
    if variant != "rescue":
        rail, d = _layer(1400)
        steel, edge = (30, 24, 30, 255), (190, 170, 160, 255)
        d.rectangle([0, 620, 1400, 700], fill=steel)
        d.line([0, 622, 1400, 622], fill=edge, width=8)
        for x in range(60, 1400, 190):
            d.line([x, 700, x + 190, 780], fill=steel, width=16)
        d.line([0, 782, 1400, 782], fill=steel, width=26)
        for x, lean in ((200, 10), (560, 150), (900, -110), (1240, 20)):
            knee = (x + lean, 1040)
            d.line([x, 780, *knee, x + lean // 3, 1460], fill=steel, width=54, joint="curve")
            d.line([x - 20, 780, knee[0] - 20, knee[1], x + lean // 3 - 20, 1460], fill=edge, width=6, joint="curve")
        layers.append((rail, "-160+8*sin(33*t)", "34*min(t,2)+5*sin(27*t)"))
    for depth, (count, scale, speed, shade) in enumerate(((9, 0.6, 130, 70), (7, 1.0, 260, 40), (4, 1.7, 430, 18))):
        img, d = _layer(2400)
        for _ in range(count):
            x, y = rng.randrange(0, 2300), rng.randrange(420, 1600)
            w, h = int(rng.randint(120, 320) * scale), int(rng.randint(34, 70) * scale)
            tilt = rng.randint(-90, 90)
            d.line([x, y, x + w, y + tilt], fill=(shade + 24, shade, shade - 8, 255), width=h)
            d.ellipse([x + w - h, y + tilt - h, x + w + h // 3, y + tilt + h // 3], outline=(shade + 60, shade + 30, shade, 255), width=int(12 * scale))
        layers.append((img, f"-1300+{speed}*t", f"{14 + depth * 9}*sin({3 + depth}*t)"))
    if variant == "rescue":
        people, d = _layer(1500)
        for x, s in ((260, 2.1), (640, 2.5), (1060, 1.9)):
            _figure(d, x, 1360, s, (240, 232, 214, 255), running=False)
        layers.append((people, "-420+120*t", "14*sin(3*t)"))
    surf, d = _layer(1700, 900)
    _wave_shape(d, rng, (150, 84, 30, 255), (66, 32, 12, 245), (112, 60, 22, 255), 1700, 900, 80, front=False)
    layers.append((surf, "-520+110*t", "1180+20*sin(4*t)"))
    return layers


def trapped(rng, accent, p):
    bg = _gradient("#0d0a10", "#4a2413")
    beams, d = _layer()
    for x0, y0, x1, y1, w in ((-60, 560, 700, 900, 90), (1160, 480, 420, 940, 76), (60, 1200, 1100, 1060, 64)):
        d.line([x0, y0, x1, y1], fill=(46, 28, 20, 255), width=w)
    person, d = _layer()
    _figure(d, 540, 1360, 3.4, (232, 222, 200, 255), running=False)
    goo, d = _layer(1320, 1200)
    pts = [(0, 1200)] + [(x, 70 + math.sin(x / 70) * 22) for x in range(0, 1321, 24)] + [(1320, 1200)]
    d.polygon(pts, fill=(52, 24, 8, 250))
    d.line(pts[1:-1], fill=(160, 94, 34, 255), width=20)
    return [(bg, "0", "0"), (beams, "0", "9*sin(2*t)"), (person, "5*sin(13*t)", f"{int(p.get('sink', 22))}*t"),
            (goo, "-120+70*sin(1.7*t)", f"{int(p.get('level', 1180))}-{int(p.get('rise', 55))}*t"),
            _fall(_particles(rng, (255, 170, 90, 110), 30, (3, 8)), -120)]


def clock(rng, accent, p):
    """A speed / count readout: one big number with a wave racing behind it."""
    bg = _gradient("#21101c", "#a3461c")
    text, d = _layer()
    _big_text(d, str(p.get("number", "")), 520, 300, accent, p["_font"])
    _big_text(d, str(p.get("label", "")), 820, 92, "#FFFFFF", p["_font"])
    surf, d = _layer(1700, 1000)
    _wave_shape(d, rng, (150, 84, 30, 255), (66, 32, 12, 255), (112, 60, 22, 255), 1700, 1000, 90)
    return [(bg, "0", "0"), (surf, "-1350+330*t", "1020+18*sin(6*t)"),
            (text, "9*sin(29*t)", "-16*t"),
            _fall(_particles(rng, (255, 220, 170, 130), 50, (3, 9)), 610)]


def _big_text(draw, text, y, size, color, font_path, center=500, max_width=820):
    if not text:
        return
    font = ImageFont.truetype(str(font_path), size)
    width = draw.textlength(text, font=font)
    if width > max_width:
        font = ImageFont.truetype(str(font_path), int(size * max_width / width))
        width = draw.textlength(text, font=font)
    draw.text((center - width / 2, y), text, font=font, fill=color, stroke_width=8, stroke_fill="#000000")


# ------------------------------------------------------------------- gaming ---

def _voxel_field(rng, width, horizon, block, tear):
    img, d = _layer(width, H)
    for col in range(width // block + 1):
        x = col * block
        height = horizon + int(math.sin(col / 2.3) * block * 0.8) // block * block
        if tear and rng.random() < tear:
            height -= rng.randint(3, 8) * block
        for y in range(height, H, block):
            if y == height:
                color = (72, 160, 66, 255)
            elif y < height + 3 * block:
                color = (124, 86, 52, 255)
            else:
                color = (96, 100, 108, 255)
            shade = rng.randint(-12, 12)
            d.rectangle([x, y, x + block - 3, y + block - 3], fill=tuple(max(0, min(255, c + shade)) for c in color[:3]) + (255,))
    return img


def _scanlines(accent):
    img, d = _layer(W, H + 40)
    for y in range(0, H + 40, 8):
        d.line([0, y, W, y], fill=(0, 0, 0, 46), width=2)
    d.rectangle([0, 0, W, 12], fill=(*_rgb(accent), 200))
    return (img, "0", "mod(t*60,8)-8")


def _glitch_bars(rng, accent):
    img, d = _layer(1600, H)
    for _ in range(16):
        y, x = rng.randrange(200, 1500), rng.randrange(0, 1400)
        color = rng.choice([(*_rgb(accent), 170), (40, 230, 255, 140), (255, 40, 140, 130)])
        d.rectangle([x, y, x + rng.randint(90, 460), y + rng.randint(6, 34)], fill=color)
    return (img, "-260+260*sin(41*t)", "18*sin(17*t)")


def voxel_wall(rng, accent, p):
    """Terrain tearing into huge repeating walls."""
    bg = _gradient("#05060f", "#2b1b45")
    ground = _voxel_field(rng, 1500, 1140, 60, 0.0)
    walls, d = _layer(900, H)
    block = 60
    for col in range(900 // block):
        x = col * block
        top = 160 + (col % 3) * 120 + rng.randint(0, 1) * block
        for y in range(top, 1500, block):
            if (y // block + col * 2) % 7 < 2 and rng.random() < 0.7:
                continue
            base = (118, 122, 130) if (y // block) % 5 else (124, 86, 52)
            if y == top:
                base = (72, 160, 66)
            shade = 1 - (col % 4) * 0.16
            d.rectangle([x, y, x + block - 3, y + block - 3], fill=tuple(int(c * shade) for c in base) + (255,))
    person, d = _layer()
    _figure(d, 300, 1150, 1.7, (240, 236, 224, 255))
    return [(bg, "0", "0"), (ground, "-60*t", "0"), (walls, f"{int(p.get('from', 620))}-{int(p.get('speed', 95))}*t", "8*sin(19*t)"),
            (person, "22*t", "9*abs(sin(8*t))"), _glitch_bars(rng, accent), _scanlines(accent)]


def walker(rng, accent, p):
    bg = _gradient(p.get("sky_top", "#0b1030"), p.get("sky_bottom", "#e06a2c"))
    far = _voxel_field(rng, 1900, 920, 40, 0.0)
    far.putalpha(far.getchannel("A").point(lambda a: a * 110 // 255))
    near = _voxel_field(rng, 2400, 1120, 70, 0.0)
    person, d = _layer()
    _figure(d, 500, 1130, 2.0)
    return [(bg, "0", "0"), (far, "-40*t", "0"), (near, "-230*t", "0"),
            (person, "0", "-16*abs(sin(9*t))"), _scanlines(accent)]


def hud(rng, accent, p):
    bg = _gradient("#04070d", "#13202e")
    grid, d = _layer(W, H + 120)
    for y in range(0, H + 120, 120):
        d.line([0, y, W, y], fill=(40, 90, 120, 120), width=3)
    for x in range(0, W, 120):
        d.line([x, 0, x, H + 120], fill=(40, 90, 120, 120), width=3)
    panel, d = _layer()
    accent_rgb = (*_rgb(accent), 255)
    d.rounded_rectangle([110, 520, 890, 1080], 36, fill=(6, 12, 20, 235), outline=accent_rgb, width=10)
    _big_text(d, str(p.get("label", "")), 570, 66, "#8FE9FF", p["_font"])
    _big_text(d, str(p.get("number", "")), 700, 190, "#FFFFFF", p["_font"], max_width=700)
    d.rectangle([170, 960, 830, 1000], outline=(143, 233, 255, 255), width=5)
    bar, d = _layer(660, 30)
    d.rectangle([0, 0, 660, 30], fill=accent_rgb)
    cover, d = _layer()
    d.rectangle([60, 940, 170, 1020], fill=(6, 12, 20, 0))
    return [(bg, "0", "0"), (grid, "0", "mod(t*150,120)-120"), (panel, "6*sin(27*t)", "0"),
            (bar, f"-482+min(1,t/{max(float(p.get('_d', 3)), .5):.2f})*652", "965"), _glitch_bars(rng, accent), _scanlines(accent)]


def prop(rng, accent, p):
    """The case-file prop reveal (also the FFmpeg stand-in for Blender shots)."""
    bg = _gradient("#0a0712", "#35161a")
    rays, d = _layer(1600, 2200)
    for k in range(18):
        a = k / 18 * math.tau
        d.polygon([(800, 1100), (800 + math.cos(a) * 1500, 1100 + math.sin(a) * 1500),
                   (800 + math.cos(a + .12) * 1500, 1100 + math.sin(a + .12) * 1500)], fill=(*_rgb(accent), 26))
    card, d = _layer()
    d.rounded_rectangle([190, 560, 810, 1270], 44, fill=(238, 226, 196, 255), outline=(*_rgb(accent), 255), width=18)
    d.rounded_rectangle([190, 500, 500, 600], 26, fill=(*_rgb(accent), 255))
    for y in range(880, 1190, 70):
        d.line([260, y, 260 + rng.randint(330, 480), y], fill=(70, 56, 40, 255), width=18)
    _big_text(d, str(p.get("text", "CASE FILE")), 660, 118, "#B5231B", p["_font"], max_width=560)
    return [(bg, "0", "0"), (rays, "-260+30*sin(.9*t)", "-140+40*t"), (card, "12*sin(2.1*t)", "230-min(t*900,230)+10*sin(4*t)"),
            _fall(_particles(rng, (*_rgb(accent), 170), 40, (3, 9)), -260), _scanlines(accent)]


SCENES = {
    "history": {"wave": wave, "tank": tank, "cutaway": cutaway, "map": city_map,
                "debris": debris, "trapped": trapped, "number": clock},
    "gaming": {"voxel_wall": voxel_wall, "walker": walker, "hud": hud, "prop": prop},
}


def build(kit, scene, seed, accent, params):
    scenes = SCENES[kit]
    fallback = "wave" if kit == "history" else "prop"
    return scenes.get(scene, scenes[fallback])(random.Random(seed), accent, params)
