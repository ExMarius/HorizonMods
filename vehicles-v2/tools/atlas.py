#!/usr/bin/env python3
"""Procedural 512x512 atlas painter for the v2 sedan.

Every region is painted with plain PIL drawing primitives; no external assets.
Regions are looked up by name and referenced from the generated model JSON.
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
    'side':       (0,   252, 256, 84),   # paint + door seams + handles (long side faces)
    'grille':     (256, 252, 128, 84),
    'alloy':      (384, 252, 128, 84),
    'lamp':       (0,   336, 128, 44),
    'tail':       (128, 336, 128, 44),
    'tire':       (256, 336, 128, 88),
    'plate':      (384, 336, 128, 88),
    'shadow':     (0,   424, 128, 88),
    'interior':   (512, 0,   256, 112),  # dash / door cards / tunnel plastic
    'dash_dark':  (768, 0,   256, 112),  # instrument cluster hump + steering leather
    'carpet':     (512, 112, 128, 84),   # floor carpet
    'seat':       (640, 112, 200, 84),   # two-tone leather (charcoal + red insert)
    'console':    (840, 112, 184, 84),   # centre console + armrest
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

def paint(img, box, top=(198, 57, 62), bottom=(140, 27, 33), seed=11):
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    h = y1 - y0
    band_y = y0 + int(h * 0.30)
    amp = int(h * 0.085)
    for i in range(-amp, amp + 1):
        t = 1 - abs(i) / (amp + 1)
        bg = _blend(top, bottom, (band_y + i - y0) / max(1, h - 1))
        d.line([(x0, band_y + i), (x1 - 1, band_y + i)], fill=_blend(bg, (255, 235, 235), 0.26 * t))
    _speckle(img, box, seed)

def paint_dark(img, box, top=(150, 33, 40), bottom=(103, 17, 22), seed=13):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def side(img, box, top=(187, 46, 51), bottom=(125, 21, 27), seed=17):
    """Body side: gradient, wheel arches, fender/door shut lines, handles, character line."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    # soft top highlight (shoulder line)
    for yy in range(y0 + int(h*0.16), y0 + int(h*0.22)):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1 - 1, yy)], fill=_blend(bg, (255, 214, 214), 0.30))
    d.rectangle([x0, y0 + int(h*0.27), x1, y0 + int(h*0.30)], fill=(74, 10, 15))  # character crease shadow
    # wheel arches (wheels at z = +/-24.5 of a 76-unit body, front = +z)
    for cx in (0.178, 0.822):
        ax, ay = x0 + int(w * cx), y0 + h
        rx = int(w * 0.074)
        ry = int(h * 0.62)
        d.ellipse([ax - rx, ay - ry, ax + rx, ay + ry], fill=(6, 6, 9))
        d.ellipse([ax - rx, ay - ry, ax + rx, ay], outline=(26, 26, 32), width=2)
    # shut lines: fender|door_f at z=24 (0.184), door_f|door_r at z=1.5 (0.480), door_r|quarter at z=-20 (0.763)
    seam = (24, 6, 9)
    for frac in (0.184, 0.480, 0.763):
        sx = x0 + int(w * frac)
        d.line([(sx, y0 + int(h * 0.10)), (sx, y0 + int(h * 0.97))], fill=seam, width=2)
    d.rounded_rectangle([x0 + int(w * 0.055), y0 + int(h * 0.33), x0 + int(w * 0.055) + 16, y0 + int(h * 0.41)], 2, fill=(216, 138, 22))   # side indicator (amber), front fender
    # door handles (near B-pillar): z = 3.5 (0.454), z = -2.0 (0.526)
    hy = y0 + int(h * 0.36)
    for f in (0.454, 0.526):
        x = x0 + int(w * f)
        d.rounded_rectangle([x - 9, hy - 3, x + 9, hy + 3], 3, fill=(38, 13, 16))
        d.rounded_rectangle([x - 9, hy - 3, x + 9, hy], 3, fill=(126, 58, 63))
    # waist chrome strip (beltline trim under the windows)
    d.rectangle([x0, y0, x1, y0 + 4], fill=(171, 178, 192))
    d.rectangle([x0, y0, x1, y0 + 1], fill=(240, 244, 250))
    # lower rocker shadow
    for yy in range(y0 + int(h * 0.80), y1):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1 - 1, yy)], fill=_blend(bg, (26, 4, 6), 0.55))
    _speckle(img, box, seed)

def paint_roof(img, box, top=(216, 66, 72), bottom=(157, 33, 40), seed=19):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def paint_light(img, box, top=(232, 92, 94), bottom=(168, 47, 50), seed=23):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed)

def trim(img, box):
    _grad(img, box, (23, 24, 29), (10, 10, 14))

def chrome(img, box):
    _grad(img, box, (240, 244, 250), (150, 158, 172))
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(x0, y0 + (y1 - y0)//3), (x1, y0 + (y1 - y0)//3)], fill=(255, 255, 255, 200), width=3)
    d.line([(x0, y0 + 2*(y1 - y0)//3), (x1, y0 + 2*(y1 - y0)//3)], fill=(90, 96, 110, 220), width=3)

def grille(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(8, 8, 11))
    for x in range(x0 + 5, x1 - 4, 9):
        d.rectangle([x, y0 + 4, x + 4, y1 - 5], fill=(44, 47, 56))
        d.rectangle([x, y0 + 4, x + 1, y1 - 5], fill=(70, 74, 86))
    d.rectangle([x0, y0, x1, y0 + 3], fill=(30, 30, 36))

def interior(img, box, top=(40, 39, 45), bottom=(22, 21, 26), seed=29):
    """Dash/door plastic: vertical gradient + fine grain + handle highlight bars."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    for i in range(0, h, 3):
        t = (y0 + i - y0) / max(1, h - 1)
        bg = _blend(top, bottom, t)
        d.line([(x0, y0 + i), (x1 - 1, y0 + i)], fill=_blend(bg, (0, 0, 0), 0.08 * (i % 6 == 0)), width=1)
    # door pull highlight (two bars; reads as both door handles when stretched)
    for frac in (0.31, 0.72):
        hx = x0 + int(w * frac)
        hy = y0 + int(h * 0.42)
        d.rounded_rectangle([hx - 12, hy - 3, hx + 12, hy + 3], 3, fill=(66, 65, 73))
        d.rounded_rectangle([hx - 12, hy - 3, hx + 12, hy], 2, fill=(84, 83, 92))
    # speaker dots low corners
    for frac in (0.18, 0.85):
        hx = x0 + int(w * frac)
        hy = y0 + int(h * 0.78)
        for dy in range(-3, 4, 3):
            for dx in range(-3, 4, 3):
                d.ellipse([hx + dx - 1, hy + dy - 1, hx + dx + 1, hy + dy + 1], fill=(20, 20, 24))
    _speckle(img, box, seed, amount=500, alpha=10)

def dash_dark(img, box, top=(34, 33, 40), bottom=(16, 16, 20), seed=31):
    """Cluster hump + steering leather: near-black with a soft centre sheen."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    cx = (x0 + x1) // 2
    for i, w in enumerate((150, 110, 70)):
        d.ellipse([cx - w//2, y0 - 8, cx + w//2, y0 + 30], outline=(52 + i*10, 52 + i*10, 60 + i*10), width=3)
    _speckle(img, box, seed, amount=400, alpha=8)

def carpet(img, box, top=(26, 26, 30), bottom=(17, 17, 21), seed=37):
    _grad(img, box, top, bottom)
    _speckle(img, box, seed, amount=1400, alpha=18)

def seat(img, box, top=(36, 35, 41), bottom=(22, 22, 27), seed=41):
    """Two-tone leather: charcoal with red inserts and light stitching."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    # red centre insert
    pad = int((x1 - x0) * 0.18)
    d.rectangle([x0 + pad, y0 + 6, x1 - pad, y1 - 6], fill=(122, 28, 34))
    d.rectangle([x0 + pad, y0 + 6, x1 - pad, y0 + 12], fill=(150, 38, 45))
    # stitch lines around the insert
    for yy in (y0 + 3, y1 - 3):
        for x in range(x0 + pad + 2, x1 - pad - 2, 8):
            d.line([(x, yy), (x + 4, yy)], fill=(208, 190, 170), width=1)
    for xx in (x0 + pad - 3, x1 - pad + 3):
        for y in range(y0 + 8, y1 - 8, 8):
            d.line([(xx, y), (xx, y + 4)], fill=(208, 190, 170), width=1)
    # perforation dots
    for y in range(y0 + 18, y1 - 10, 6):
        for x in range(x0 + pad + 6, x1 - pad - 6, 6):
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(60, 12, 16))
    _speckle(img, box, seed, amount=350, alpha=8)

def console(img, box, top=(48, 47, 54), bottom=(30, 29, 35), seed=43):
    """Centre console / armrest: mid grey with stitched seam border."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=(96, 94, 104), width=2)
    for x in range(x0 + 10, x1 - 10, 12):
        d.line([(x, y0 + 8), (x + 6, y0 + 8)], fill=(150, 146, 156), width=1)
        d.line([(x, y1 - 8), (x + 6, y1 - 8)], fill=(150, 146, 156), width=1)
    _speckle(img, box, seed, amount=400, alpha=9)

def lamp(img, box):
    x0, y0, x1, y1 = box
    _grad(img, box, (235, 240, 247), (158, 166, 178))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([x0 + 6, y0 + 6, x0 + (x1-x0)//2 - 3, y1 - 6], 4, fill=(255, 255, 255, 255))   # inner lens
    d.ellipse([x0 + 10, y0 + 10, x0 + 26, y0 + 22], fill=(255, 255, 255, 255))                          # highlight
    d.rectangle([x0 + (x1-x0)//2 + 2, y0 + 8, x1 - 8, y1 - 8], fill=(208, 214, 224, 255))                # reflector block
    d.rounded_rectangle([x1 - 30, y0 + 10, x1 - 12, y1 - 10], 4, fill=(216, 138, 22, 255))               # amber corner
    d.line([(x0, y0), (x1, y0)], fill=(90, 96, 108, 255), width=2)

def tail(img, box):
    _grad(img, box, (96, 14, 18), (54, 6, 9))
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0 + 2, y0 + (y1-y0)//2 - 7, x1 - 2, y0 + (y1-y0)//2 + 7], fill=(255, 59, 48, 255))      # light band
    d.rectangle([x0 + 2, y0 + (y1-y0)//2 - 2, x1 - 2, y0 + (y1-y0)//2 + 2], fill=(255, 150, 140, 255))    # hot core
    d.rectangle([x0, y1 - 4, x1, y1], fill=(20, 3, 4, 255))

def alloy(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(9, 9, 12))                                  # tire backdrop at corners
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    R = (x1 - x0) // 2 - 2
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(14, 14, 17))     # tire ring zone
    r_rim = int(R * 0.78)
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], fill=(206, 211, 222))
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], outline=(120, 126, 140), width=2)
    # 5 spokes
    for k in range(5):
        a = math.radians(k * 72 - 90)
        tip = (cx + int(r_rim * 0.94 * math.cos(a)), cy + int(r_rim * 0.94 * math.sin(a)))
        left = (cx + int(r_rim * 0.30 * math.cos(a - 0.42)), cy + int(r_rim * 0.30 * math.sin(a - 0.42)))
        right = (cx + int(r_rim * 0.30 * math.cos(a + 0.42)), cy + int(r_rim * 0.30 * math.sin(a + 0.42)))
        d.polygon([left, tip, right], fill=(228, 232, 240))
        d.line([left, tip], fill=(140, 146, 160), width=1)
    # brake disc + caliper (behind spokes, offset to one side so spin reads visually)
    disc_r = int(r_rim * 0.62)
    d.ellipse([cx - disc_r, cy - disc_r, cx + disc_r, cy + disc_r], outline=(105, 108, 118), width=2)
    d.ellipse([cx + int(r_rim * 0.28), cy - 7, cx + int(r_rim * 0.58), cy + 7], fill=(198, 158, 32))   # yellow caliper
    hub = int(r_rim * 0.34)
    d.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=(60, 64, 74))
    d.ellipse([cx - hub//2, cy - hub//2, cx + hub//2, cy + hub//2], fill=(188, 193, 204))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(30, 30, 36))

def tire(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(11, 11, 14))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    R = (x1 - x0) // 2 - 2
    for i, rr in enumerate((R, int(R*0.86), int(R*0.72))):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=((22, 22, 28) if i else (30, 30, 38)), width=4)

def plate(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(58, 64, 158))          # EU band background block
    d.rectangle([x0 + 14, y0, x1, y1], fill=(245, 245, 245))
    d.rectangle([x0, y0, x0 + 14, y1], fill=(43, 47, 137))
    for i in range(4):
        d.ellipse([x0 + 4 + (i % 2) * 5, y0 + 8 + (i // 2) * 10, x0 + 8 + (i % 2) * 5, y0 + 12 + (i // 2) * 10], fill=(255, 214, 64))
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', 26)
    except OSError:
        font = ImageFont.load_default()
    d.text((x0 + 22, y0 + 18), 'HZN V2', fill=(24, 24, 24), font=font)

def shadow(img, box):
    _grad(img, box, (5, 6, 10), (2, 2, 4))

def build_atlas():
    img = Image.new('RGBA', (WIDTH, SIZE), (255, 0, 255, 255))
    painters = {
        'paint': paint, 'paint_dark': paint_dark, 'side': side, 'paint_roof': paint_roof,
        'paint_light': paint_light, 'trim': trim, 'chrome': chrome, 'grille': grille,
        'lamp': lamp, 'tail': tail,
        'alloy': alloy, 'tire': tire, 'plate': plate, 'shadow': shadow,
        'interior': interior, 'dash_dark': dash_dark, 'carpet': carpet,
        'seat': seat, 'console': console,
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
