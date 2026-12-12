#!/usr/bin/env python3
"""Procedural 512x512 atlas painter for the v2 sedan.

Every region is painted with plain PIL drawing primitives; no external assets.
Regions are looked up by name and referenced from the generated model JSON.
"""
from PIL import Image, ImageDraw, ImageFont
import math, random

SIZE = 512
REGIONS = {
    'paint':      (0,   0,   256, 168),
    'paint_dark': (256, 0,   256, 168),
    'side':       (0,   168, 256, 168),   # paint + door seams + handles (used on long side faces)
    'paint_roof': (256, 168, 128, 84),
    'paint_light':(256, 252, 128, 84),
    'trim':       (384, 168, 128, 84),
    'chrome':     (384, 252, 64,  84),
    'grille':     (448, 252, 64,  84),
    'glass':      (0,   336, 128, 88),    # side glass WITH B-pillar painted in
    'glass_plain':(128, 336, 128, 88),    # windshield / rear glass
    'lamp':       (256, 336, 128, 44),
    'tail':       (256, 380, 128, 44),
    'alloy':      (384, 336, 128, 88),
    'tire':       (384, 424, 128, 88),
    'plate':      (0,   424, 128, 88),
    'shadow':     (128, 424, 128, 88),
    'amber':      (256, 424, 128, 88),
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
    """Body side: gradient + painted wheel-arch shadows, door seams, handles, character line."""
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    # soft top highlight (shoulder line), pre-blended opaque
    for yy in range(y0 + int(h*0.16), y0 + int(h*0.21)):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1 - 1, yy)], fill=_blend(bg, (255, 214, 214), 0.30))
    d.rectangle([x0, y0 + int(h*0.25), x1, y0 + int(h*0.27)], fill=(74, 10, 15))  # character crease shadow
    # wheel arches (front/rear) — dark crescents sized for ~76-unit body
    for cx in (0.173, 0.827):
        ax, ay = x0 + int(w * cx), y0 + h
        rx = int(w * 0.072)
        ry = int(h * 0.60)
        d.ellipse([ax - rx, ay - ry, ax + rx, ay + ry], fill=(6, 6, 9))
        d.ellipse([ax - rx, ay - ry, ax + rx, ay], outline=(26, 26, 32), width=3)
    # door seams (front/rear doors)
    seam = (24, 6, 9)
    for frac in (0.335, 0.62):
        sx = x0 + int(w * frac)
        d.line([(sx, y0 + int(h * 0.06)), (sx, y0 + int(h * 0.96))], fill=seam, width=2)
    d.rounded_rectangle([x0 + 182, y0 + int(h * 0.40), x0 + 198, y0 + int(h * 0.46)], 2, fill=(216, 138, 22))   # front side indicator (amber)
    # door handles
    hx = [x0 + int(w * f) for f in (0.28, 0.555)]
    hy = y0 + int(h * 0.38)
    for x in hx:
        d.rounded_rectangle([x - 10, hy - 4, x + 10, hy + 4], 3, fill=(38, 13, 16))
        d.rounded_rectangle([x - 10, hy - 4, x + 10, hy], 3, fill=(126, 58, 63))
    # waist chrome strip (beltline trim under the windows)
    d.rectangle([x0, y0 + 1, x1, y0 + 5], fill=(171, 178, 192))
    d.rectangle([x0, y0 + 1, x1, y0 + 2], fill=(240, 244, 250))
    # lower rocker shadow
    for yy in range(y0 + int(h * 0.86), y1):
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

def glass(img, box, with_pillar=True):
    top, bottom = (26, 34, 44), (7, 10, 16)
    _grad(img, box, top, bottom)
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    h = y1 - y0
    # diagonal sun streak, pre-blended opaque
    streak = [(x0 + 8, y1), (x0 + 44, y0), (x0 + 64, y0), (x0 + 28, y1)]
    for yy in range(y0, y1):
        bg = _blend(top, bottom, (yy - y0) / max(1, h - 1))
        d.line([(x0, yy), (x1, yy)], fill=bg)  # solid scanline base stays
    d.polygon(streak, fill=(70, 86, 106))
    d.polygon([(x0 + 12, y1), (x0 + 46, y0), (x0 + 54, y0), (x0 + 20, y1)], fill=(98, 118, 142))
    d.line([(x0, y0 + 2), (x1, y0 + 2)], fill=(120, 143, 161), width=1)
    if with_pillar:
        px = x0 + int((x1 - x0) * 0.46)
        d.rectangle([px - 6, y0, px + 6, y1], fill=(12, 12, 17))   # B-pillar

def glass_plain(img, box):
    return glass(img, box, with_pillar=False)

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

def amber(img, box):
    _grad(img, box, (238, 164, 28), (150, 92, 8))

def build_atlas():
    img = Image.new('RGBA', (SIZE, SIZE), (255, 0, 255, 255))
    painters = {
        'paint': paint, 'paint_dark': paint_dark, 'side': side, 'paint_roof': paint_roof,
        'paint_light': paint_light, 'trim': trim, 'chrome': chrome, 'grille': grille,
        'glass': glass, 'glass_plain': glass_plain, 'lamp': lamp, 'tail': tail,
        'alloy': alloy, 'tire': tire, 'plate': plate, 'shadow': shadow, 'amber': amber,
    }
    for name, (x, y, w, h) in REGIONS.items():
        tile = Image.new('RGBA', (w, h), (255, 0, 255, 255))
        painters[name](tile, (0, 0, w, h))
        img.paste(tile, (x, y))
    # plate_flip: horizontally flipped plate, stamped into the shadow region is NOT
    # acceptable (shadow is used elsewhere), so we repaint plate flipped into its own
    # free tile: there is no free space in this atlas — so plate_flip lives at the
    # amber region's right half? No: keep atlas invariant; instead the rear plate
    # face simply uses the normal plate texture rotated 90/180 in the model UV.
    return img

def uv_rect(name, pad=2):
    x, y, w, h = REGIONS[name]
    return [x + pad, y + pad, x + w - pad, y + h - pad]

if __name__ == '__main__':
    build_atlas().save('sedan_atlas.png')
    print('atlas written sedan_atlas.png')
