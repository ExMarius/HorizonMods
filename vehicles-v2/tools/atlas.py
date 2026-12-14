#!/usr/bin/env python3
"""Procedural 1024x512 atlas painter for the v2 sedan.

Every region is painted with plain PIL drawing primitives; no external assets.
Regions are looked up by name and referenced from the generated model JSON.

Tuned for Minecraft's flat entity lighting (up 1.0 / north-south 0.8 /
east-west 0.6 / down 0.5): even the "dark" tiles stay well above black so the
model never collapses into a silhouette.
"""
from PIL import Image, ImageDraw, ImageFont
import math, random

SIZE = 512
WIDTH = 1024
REGIONS = {
    'paint':      (0,   0,   256, 168),
    'paint_dark': (256, 0,   256, 168),
    'paint_roof': (0,   168, 128, 84),
    'paint_light':(128, 168, 128, 84),
    'trim':       (256, 168, 128, 84),
    'chrome':     (384, 168, 128, 84),
    'side':       (0,   252, 256, 84),   # paint + door seams + handles + arches
    'grille':     (256, 252, 128, 84),
    'alloy':      (384, 252, 128, 84),
    'lamp':       (0,   336, 128, 44),
    'tail':       (128, 336, 128, 44),
    'tire':       (256, 336, 128, 88),
    'plate':      (384, 336, 128, 88),
    'shadow':     (0,   424, 128, 88),
    'interior':   (512, 0,   256, 112),  # tan door cards / dash plastic
    'dash_dark':  (768, 0,   256, 112),  # instrument cluster hump + steering leather
    'carpet':     (512, 112, 128, 84),   # floor carpet (warm stone)
    'seat':       (640, 112, 200, 84),   # tan leather + red insert + cream stitch
    'console':    (840, 112, 184, 84),   # warm brown leather + cream stitch
    'headliner':  (512, 200, 256, 64),   # cream roof lining
    'wood':       (512, 268, 256, 44),   # wood veneer strip (dash / console lid)
}


def _grad(img, box, top, bottom):
    x0, y0, x1, y1 = box
    h = y1 - y0
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(a + (b - a) * t) for a, b in zip(top, bottom))
        ImageDraw.Draw(img).line([(x0, y0 + i), (x1 - 1, y0 + i)], fill=c)

def _speckle(img, box, seed=7, amount=900, alpha=14):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    px = img.load()
    for _ in range(amount):
        x, y = rnd.randrange(x0, x1), rnd.randrange(y0, y1)
        r, g, b, a = px[x, y]
        d = rnd.choice((-1, 1)) * alpha
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)

def _blend(a, b, t):
    return tuple(int(round(aa + (bb - aa) * t)) for aa, bb in zip(a, b))

def paint(img, box, top=(224, 82, 73), bottom=(170, 45, 39), seed=11):
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    h = y1 - y0
    band_y = y0 + int(h * 0.30)
    amp = int(h * 0.085)
    for i in range(-amp, amp + 1):
        t = 1 - abs(i) / (amp + 1)
        bg = _blend(top, bottom, (band_y + i - y0) / max(1, h - 1))
        d.line([(x0, band_y + i), (x1 - 1, band_y + i)], fill=_blend(bg, (255, 232, 222), 0.30 * t))
    _speckle(img, box, seed)

def paint_dark(img, box, top=(178, 53, 46), bottom=(128, 28, 24), seed=13):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def side(img, box, top=(210, 62, 55), bottom=(144, 32, 27), seed=17):
    """Body side: gradient, wheel arches, fender/door shut lines, handles, character line."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    # soft top highlight (shoulder line)
    for yy in range(y0 + int(h*0.16), y0 + int(h*0.22)):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1 - 1, yy)], fill=_blend(bg, (255, 216, 206), 0.34))
    d.rectangle([x0, y0 + int(h*0.27), x1, y0 + int(h*0.30)], fill=(88, 16, 14))  # character crease shadow
    # wheel arches (wheels at z = +/-24.5 of a 76-unit body, front = +z)
    for cx in (0.178, 0.822):
        ax, ay = x0 + int(w * cx), y0 + h
        rx = int(w * 0.074)
        ry = int(h * 0.62)
        d.ellipse([ax - rx, ay - ry, ax + rx, ay + ry], fill=(10, 10, 13))
        d.ellipse([ax - rx, ay - ry, ax + rx, ay], outline=(70, 71, 80), width=2)
    # shut lines: fender|door_f at z=24 (0.184), door_f|door_r at z=1.5 (0.480), door_r|quarter at z=-20 (0.763)
    seam = (32, 7, 6)
    for frac in (0.184, 0.480, 0.763):
        sx = x0 + int(w * frac)
        d.line([(sx, y0 + int(h * 0.10)), (sx, y0 + int(h * 0.97))], fill=seam, width=2)
    d.rounded_rectangle([x0 + int(w * 0.055), y0 + int(h * 0.33), x0 + int(w * 0.055) + 16, y0 + int(h * 0.41)], 2, fill=(232, 158, 34))   # side indicator (amber), front fender
    # door handles
    hy = y0 + int(h * 0.36)
    for f in (0.454, 0.526):
        x = x0 + int(w * f)
        d.rounded_rectangle([x - 9, hy - 3, x + 9, hy + 3], 3, fill=(44, 14, 12))
        d.rounded_rectangle([x - 9, hy - 3, x + 9, hy], 3, fill=(150, 72, 62))
    # waist chrome strip (beltline trim under the windows)
    d.rectangle([x0, y0, x1, y0 + 4], fill=(196, 203, 216))
    d.rectangle([x0, y0, x1, y0 + 1], fill=(244, 248, 255))
    # lower rocker shadow
    for yy in range(y0 + int(h * 0.80), y1):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1 - 1, yy)], fill=_blend(bg, (34, 7, 6), 0.55))
    _speckle(img, box, seed)

def paint_roof(img, box, top=(230, 88, 78), bottom=(176, 50, 42), seed=19):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def paint_light(img, box, top=(246, 122, 100), bottom=(198, 70, 56), seed=23):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def trim(img, box):
    _grad(img, box, (34, 35, 41), (17, 17, 22))

def chrome(img, box):
    _grad(img, box, (246, 249, 255), (158, 166, 182))
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(x0, y0 + (y1 - y0)//3), (x1, y0 + (y1 - y0)//3)], fill=(255, 255, 255, 210), width=3)
    d.line([(x0, y0 + 2*(y1 - y0)//3), (x1, y0 + 2*(y1 - y0)//3)], fill=(96, 102, 118, 220), width=3)

def grille(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(12, 12, 16))
    for x in range(x0 + 5, x1 - 4, 9):
        d.rectangle([x, y0 + 4, x + 4, y1 - 5], fill=(56, 60, 72))
        d.rectangle([x, y0 + 4, x + 1, y1 - 5], fill=(92, 98, 114))
    d.rectangle([x0, y0, x1, y0 + 3], fill=(36, 36, 44))

def interior(img, box, top=(206, 170, 132), bottom=(158, 124, 94), seed=29):
    """Tan leather door card / dash plastic: grain, cream stitch line, chrome pull, pocket."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    for i in range(0, h, 3):
        t = (y0 + i - y0) / max(1, h - 1)
        bg = _blend(top, bottom, t)
        d.line([(x0, y0 + i), (x1 - 1, y0 + i)], fill=_blend(bg, (120, 88, 62), 0.10 * (i % 6 == 0)), width=1)
    # cream stitch line across the card
    for x in range(x0 + 4, x1 - 4, 10):
        d.line([(x, y0 + int(h * 0.58)), (x + 5, y0 + int(h * 0.58))], fill=(240, 231, 214), width=2)
    # door pull highlight (chrome; two bars read as handles when stretched)
    for frac in (0.31, 0.72):
        hx = x0 + int(w * frac)
        hy = y0 + int(h * 0.38)
        d.rounded_rectangle([hx - 12, hy - 3, hx + 12, hy + 3], 3, fill=(96, 76, 58))
        d.rounded_rectangle([hx - 12, hy - 3, hx + 12, hy], 2, fill=(232, 236, 244))
    # map pocket shading along the bottom
    d.rectangle([x0, y0 + int(h * 0.74), x1, y0 + int(h * 0.76)], fill=(122, 90, 66))
    # speaker dots low corners
    for frac in (0.18, 0.85):
        hx = x0 + int(w * frac)
        hy = y0 + int(h * 0.85)
        for dy in range(-3, 4, 3):
            for dx in range(-3, 4, 3):
                d.ellipse([hx + dx - 1, hy + dy - 1, hx + dx + 1, hy + dy + 1], fill=(64, 46, 33))
    _speckle(img, box, seed, amount=500, alpha=10)

def dash_dark(img, box, top=(46, 45, 52), bottom=(26, 25, 31), seed=31):
    """Cluster hump + steering leather: near-black with a soft centre sheen."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    cx = (x0 + x1) // 2
    for i, w in enumerate((150, 110, 70)):
        d.ellipse([cx - w//2, y0 - 8, cx + w//2, y0 + 30], outline=(66 + i*12, 64 + i*12, 74 + i*12), width=3)
    _speckle(img, box, seed, amount=400, alpha=8)

def carpet(img, box, top=(104, 95, 89), bottom=(74, 67, 62), seed=37):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed, amount=1400, alpha=18)

def seat(img, box, top=(216, 173, 129), bottom=(170, 131, 95), seed=41):
    """Two-tone tan leather: warm tan with red inserts and cream stitching."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    # red centre insert
    pad = int((x1 - x0) * 0.18)
    d.rectangle([x0 + pad, y0 + 6, x1 - pad, y1 - 6], fill=(172, 46, 42))
    d.rectangle([x0 + pad, y0 + 6, x1 - pad, y0 + 12], fill=(204, 66, 56))
    # stitch lines around the insert
    for yy in (y0 + 3, y1 - 3):
        for x in range(x0 + pad + 2, x1 - pad - 2, 8):
            d.line([(x, yy), (x + 4, yy)], fill=(245, 236, 218), width=1)
    for xx in (x0 + pad - 3, x1 - pad + 3):
        for y in range(y0 + 8, y1 - 8, 8):
            d.line([(xx, y), (xx, y + 4)], fill=(245, 236, 218), width=1)
    # perforation dots
    for y in range(y0 + 18, y1 - 10, 6):
        for x in range(x0 + pad + 6, x1 - pad - 6, 6):
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(108, 24, 22))
    _speckle(img, box, seed, amount=350, alpha=8)

def console(img, box, top=(128, 100, 81), bottom=(88, 68, 55), seed=43):
    """Centre console / armrest: warm brown leather with cream stitch border."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=(176, 148, 124), width=2)
    for x in range(x0 + 10, x1 - 10, 12):
        d.line([(x, y0 + 8), (x + 6, y0 + 8)], fill=(243, 233, 219), width=1)
        d.line([(x, y1 - 8), (x + 6, y1 - 8)], fill=(243, 233, 219), width=1)
    _speckle(img, box, seed, amount=400, alpha=9)

def headliner(img, box, top=(240, 236, 228), bottom=(210, 205, 196), seed=47):
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    for y in range(y0 + 4, y1 - 2, 7):
        for x in range(x0 + 4, x1 - 2, 7):
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(222, 217, 208))

def wood(img, box, top=(150, 101, 56), bottom=(106, 69, 38), seed=53):
    """Wood veneer: gradient bands + grain lines + gloss highlight."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for i in range(9):
        yy = y0 + rnd.randrange(2, y1 - y0 - 2)
        amp = rnd.uniform(1.5, 4.0)
        phase = rnd.uniform(0, 6.28)
        pts = [(x, yy + int(amp * math.sin(x * 0.09 + phase))) for x in range(x0, x1)]
        d.line(pts, fill=(86, 54, 29), width=1)
    d.rectangle([x0, y0, x1, y0 + 2], fill=(236, 214, 178))

def lamp(img, box):
    x0, y0, x1, y1 = box
    _grad(img, box, (240, 244, 250), (168, 176, 190))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([x0 + 6, y0 + 6, x0 + (x1-x0)//2 - 3, y1 - 6], 4, fill=(255, 255, 255, 255))   # inner lens
    d.ellipse([x0 + 10, y0 + 10, x0 + 26, y0 + 22], fill=(255, 255, 255, 255))                          # highlight
    d.rectangle([x0 + (x1-x0)//2 + 2, y0 + 8, x1 - 8, y1 - 8], fill=(216, 222, 232, 255))                # reflector block
    d.rounded_rectangle([x1 - 30, y0 + 10, x1 - 12, y1 - 10], 4, fill=(240, 160, 40, 255))               # amber corner
    d.line([(x0, y0), (x1, y0)], fill=(96, 102, 116, 255), width=2)

def tail(img, box):
    _grad(img, box, (110, 17, 20), (64, 8, 11))
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0 + 2, y0 + (y1-y0)//2 - 7, x1 - 2, y0 + (y1-y0)//2 + 7], fill=(255, 64, 52, 255))      # light band
    d.rectangle([x0 + 2, y0 + (y1-y0)//2 - 2, x1 - 2, y0 + (y1-y0)//2 + 2], fill=(255, 158, 148, 255))    # hot core
    d.rectangle([x0, y1 - 4, x1, y1], fill=(24, 4, 5, 255))

def alloy(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(12, 12, 15))                                # tire backdrop at corners
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    R = (x1 - x0) // 2 - 2
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(17, 17, 21))     # tire ring zone
    r_rim = int(R * 0.78)
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], fill=(214, 219, 230))
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], outline=(128, 134, 150), width=2)
    # 5 spokes
    for k in range(5):
        a = math.radians(k * 72 - 90)
        tip = (cx + int(r_rim * 0.94 * math.cos(a)), cy + int(r_rim * 0.94 * math.sin(a)))
        left = (cx + int(r_rim * 0.30 * math.cos(a - 0.42)), cy + int(r_rim * 0.30 * math.sin(a - 0.42)))
        right = (cx + int(r_rim * 0.30 * math.cos(a + 0.42)), cy + int(r_rim * 0.30 * math.sin(a + 0.42)))
        d.polygon([left, tip, right], fill=(238, 242, 249))
        d.line([left, tip], fill=(150, 156, 172), width=1)
    # brake disc + caliper
    disc_r = int(r_rim * 0.62)
    d.ellipse([cx - disc_r, cy - disc_r, cx + disc_r, cy + disc_r], outline=(114, 117, 128), width=2)
    d.ellipse([cx + int(r_rim * 0.28), cy - 7, cx + int(r_rim * 0.58), cy + 7], fill=(214, 172, 40))   # yellow caliper
    hub = int(r_rim * 0.34)
    d.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=(66, 70, 82))
    d.ellipse([cx - hub//2, cy - hub//2, cx + hub//2, cy + hub//2], fill=(198, 203, 214))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(34, 34, 40))

def tire(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(13, 13, 17))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    R = (x1 - x0) // 2 - 2
    for i, rr in enumerate((R, int(R*0.86), int(R*0.72))):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=((26, 26, 33) if i else (36, 36, 45)), width=4)

def plate(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(62, 68, 168))          # EU band background block
    d.rectangle([x0 + 14, y0, x1, y1], fill=(247, 247, 247))
    d.rectangle([x0, y0, x0 + 14, y1], fill=(46, 51, 146))
    for i in range(4):
        d.ellipse([x0 + 4 + (i % 2) * 5, y0 + 8 + (i // 2) * 10, x0 + 8 + (i % 2) * 5, y0 + 12 + (i // 2) * 10], fill=(255, 218, 70))
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', 26)
    except OSError:
        font = ImageFont.load_default()
    d.text((x0 + 22, y0 + 18), 'HZN V2', fill=(24, 24, 24), font=font)

def shadow(img, box):
    _grad(img, box, (7, 8, 12), (3, 3, 6))

def build_atlas():
    img = Image.new('RGBA', (WIDTH, SIZE), (255, 0, 255, 255))
    painters = {
        'paint': paint, 'paint_dark': paint_dark, 'side': side, 'paint_roof': paint_roof,
        'paint_light': paint_light, 'trim': trim, 'chrome': chrome, 'grille': grille,
        'lamp': lamp, 'tail': tail,
        'alloy': alloy, 'tire': tire, 'plate': plate, 'shadow': shadow,
        'interior': interior, 'dash_dark': dash_dark, 'carpet': carpet,
        'seat': seat, 'console': console, 'headliner': headliner, 'wood': wood,
    }
    for name, (x, y, w, h) in REGIONS.items():
        tile = Image.new('RGBA', (w, h), (255, 0, 255, 255))
        painters[name](tile, (0, 0, w, h))
        img.paste(tile, (x, y))
    return img

def uv_rect(name, pad=2):
    x, y, w, h = REGIONS[name]
    return [x + pad, y + pad, x + w - pad, y + h - pad]

if __name__ == '__main__':
    build_atlas().save('sedan_atlas.png')
    print('atlas written sedan_atlas.png')
