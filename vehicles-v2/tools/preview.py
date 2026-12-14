#!/usr/bin/env python3
"""Textured offscreen preview of the generated sedan (painter's algorithm).

Understands vanilla element 'rotation' (single axis; any angle) so the
generated 22.5-degree slabs render exactly as the game would draw them.
"""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / 'pack' / 'build'

FACE_CORNERS = {
    'north': [(1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)],
    'south': [(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)],
    'east':  [(1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)],
    'west':  [(0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)],
    'up':    [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)],
    'down':  [(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)],
}
FACE_NORMALS = {
    'north': (0, 0, -1), 'south': (0, 0, 1),
    'east':  (1, 0, 0),  'west':  (-1, 0, 0),
    'up':    (0, 1, 0),  'down':  (0, -1, 0),
}
# Minecraft flat entity lighting: no azimuth, pure axis shading.
SHADE = {'north': 0.80, 'south': 0.80, 'east': 0.60, 'west': 0.60, 'up': 1.00, 'down': 0.50}

def load(name):
    model = json.loads((BUILD / 'assets/horizonv2/models/item' / f'{name}.json').read_text())
    atlas = Image.open(BUILD / 'assets/horizonv2/textures/item/v2_sedan_atlas.png').convert('RGB')
    return model, atlas

def rotate_point(p, origin, axis, angle_deg):
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    px, py, pz = p[0] - origin[0], p[1] - origin[1], p[2] - origin[2]
    if axis == 'x':
        y = py * c - pz * s
        z = py * s + pz * c
        return (px + origin[0], y + origin[1], z + origin[2])
    if axis == 'y':
        x = px * c + pz * s
        z = -px * s + pz * c
        return (x + origin[0], py + origin[1], z + origin[2])
    if axis == 'z':
        x = px * c - py * s
        y = px * s + py * c
        return (x + origin[0], y + origin[1], pz + origin[2])
    raise ValueError(axis)

def rotate_vec(v, axis, angle_deg):
    return rotate_point(v, (0, 0, 0), axis, angle_deg)

def iter_faces(model, offset=(0, 0, 0)):
    for e in model['elements']:
        a, b = e['from'], e['to']
        span = [b[i] - a[i] for i in range(3)]
        rot = e.get('rotation')
        for fname, corners in FACE_CORNERS.items():
            spec = e['faces'].get(fname)
            if not spec:
                continue
            uv = [float(v) for v in spec['uv']]
            pts = []
            for cnr in corners:
                q = (a[0] + cnr[0] * span[0],
                     a[1] + cnr[1] * span[1],
                     a[2] + cnr[2] * span[2])
                if rot:
                    q = rotate_point(q, rot['origin'], rot['axis'], rot['angle'])
                pts.append((q[0] + offset[0], q[1] + offset[1], q[2] + offset[2]))
            n = FACE_NORMALS[fname]
            if rot:
                n = rotate_vec(n, rot['axis'], rot['angle'])
            yield pts, n, SHADE[fname], uv

def affine_from_points(dst, src):
    (x0, y0), (x1, y1), (x2, y2) = dst
    (u0, v0), (u1, v1), (u2, v2) = src

    def solve(rhs):
        A = [[x0, y0, 1.0], [x1, y1, 1.0], [x2, y2, 1.0]]
        M = [row + [bb] for row, bb in zip(A, rhs)]
        for col in range(3):
            piv = max(range(col, 3), key=lambda r: abs(M[r][col]))
            if abs(M[piv][col]) < 1e-12:
                return (0.0, 0.0, 0.0)
            M[col], M[piv] = M[piv], M[col]
            pv = M[col][col]
            M[col] = [v / pv for v in M[col]]
            for r in range(3):
                if r == col:
                    continue
                k = M[r][col]
                if k:
                    M[r] = [rv - k * cv for rv, cv in zip(M[r], M[col])]
        return (M[0][3], M[1][3], M[2][3])

    a = solve((u0, u1, u2))
    b = solve((v0, v1, v2))
    return (a[0], a[1], a[2], b[0], b[1], b[2])

def paste_face(layer, atlas, pts, uv, shade):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = int(math.floor(min(xs))), int(math.floor(min(ys)))
    x1, y1 = int(math.ceil(max(xs))), int(math.ceil(max(ys)))
    if x1 <= x0 or y1 <= y0:
        return
    u0, v0, u1, v1 = uv
    cu0, cu1 = (u0, u1) if u0 <= u1 else (u1, u0)
    cv0, cv1 = (v0, v1) if v0 <= v1 else (v1, v0)
    crop = atlas.crop((int(cu0), int(cv0), int(cu1) + 1, int(cv1) + 1))
    w, h = crop.size
    if u0 > u1:
        crop = crop.transpose(Image.FLIP_LEFT_RIGHT)
    if v0 > v1:
        crop = crop.transpose(Image.FLIP_TOP_BOTTOM)
    dst = [(p[0] - x0, p[1] - y0) for p in pts]
    area = ((dst[1][0] - dst[0][0]) * (dst[3][1] - dst[0][1])
            - (dst[3][0] - dst[0][0]) * (dst[1][1] - dst[0][1]))
    if abs(area) < 0.5:
        return
    coeffs = affine_from_points((dst[0], dst[1], dst[3]), [(0, 0), (w - 1, 0), (0, h - 1)])
    warped = crop.transform((x1 - x0, y1 - y0), Image.AFFINE, coeffs,
                            resample=Image.BILINEAR)
    if shade != 1.0:
        warped = ImageEnhance.Brightness(warped).enhance(shade)
    mask = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).polygon(dst, fill=255)
    layer.paste(warped, (x0, y0), mask)

WHEEL_OFFSET = (12.9, 5.2, 24.5)   # matches P in gen_sedan.py

def render(eye, target, out, w=1100, h=760, zoom=1.0, with_wheels=True):
    model, atlas = load('v2_sedan_body')
    wheel, _ = load('v2_sedan_wheel')
    fwd = [target[i] - eye[i] for i in range(3)]
    fl = math.dist(eye, target)
    fwd = [v / fl for v in fwd]
    right = [-fwd[2], 0.0, fwd[0]]
    rl = math.dist((0, 0, 0), right)
    right = [v / rl for v in right]
    up = [right[1] * fwd[2] - right[2] * fwd[1],
          right[2] * fwd[0] - right[0] * fwd[2],
          right[0] * fwd[1] - right[1] * fwd[0]]
    def proj(p):
        d = [p[i] - eye[i] for i in range(3)]
        return (sum(d[i] * right[i] for i in range(3)),
                sum(d[i] * up[i] for i in range(3)),
                sum(d[i] * fwd[i] for i in range(3)))
    quads = list(iter_faces(model))
    if with_wheels:
        for sx in (-1, 1):
            for sz in (-1, 1):
                quads.extend(iter_faces(wheel, (sx * WHEEL_OFFSET[0], WHEEL_OFFSET[1], sz * WHEEL_OFFSET[2])))
    polys = []
    for pts, normal, shade, uv in quads:
        centroid = tuple(sum(p[i] for p in pts) / 4 for i in range(3))
        vx, vy, vz = (centroid[i] - eye[i] for i in range(3))
        if normal[0] * vx + normal[1] * vy + normal[2] * vz >= 0:
            continue  # back face
        pr = [proj(p) for p in pts]
        depth = sum(p[2] for p in pr) / 4
        polys.append((depth, [(p[0], p[1]) for p in pr], shade, uv))
    polys.sort(key=lambda p: -p[0])
    xs = [x for _, pts, _, _ in polys for x, _ in pts]
    ys = [y for _, pts, _, _ in polys for _, y in pts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    fit = min((w - 60) / (maxx - minx), (h - 60) / (maxy - miny)) * zoom
    cx, cy, _ = proj(target)
    layer = Image.new('RGB', (w, h), (30, 32, 38))
    for depth, pts, shade, uv in polys:
        sp = [(w / 2 + (x - cx) * fit, h / 2 - (y - cy) * fit) for x, y in pts]
        paste_face(layer, atlas, sp, uv, shade)
    layer.save(out)
    print('saved', out)

if __name__ == '__main__':
    render((34, 22, 40), (0, 9, 0), ROOT / 'previews' / 'sedan_front3.png')
    render((0, 9, 56), (0, 9, 0), ROOT / 'previews' / 'sedan_front.png')
    render((56, 8, 0), (0, 9, 0), ROOT / 'previews' / 'sedan_side.png')
    render((0, 58, 7), (0, 7, 0), ROOT / 'previews' / 'sedan_top.png', zoom=1.05)
    render((-32, 19, -38), (0, 8, -4), ROOT / 'previews' / 'sedan_rear3.png')
    render((0, 10, -62), (0, 9, 0), ROOT / 'previews' / 'sedan_rear.png')
