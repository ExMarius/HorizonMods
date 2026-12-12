#!/usr/bin/env python3
"""Generate the v2 sedan (body + wheel) as vanilla model JSONs + item definitions.

Real-world scale: 16 units = 1 block. Front of car is +z.
All axis-aligned cuboids except the glass slabs, which are single-axis
22.5° rotated elements (the only rotation step 1.21.4 allows).
Everything is deterministic; no bbmodel, no manual editing.

Layout (units):
  length  -38..38   (76u = 4.75 blocks)   width +/-14 (28u = 1.75 blocks)
  hull    y 4.6..13.2 (body side 8.6u ~ 0.54 block)
  beltline y=13.2   roof top y~18.6 (1.16 blocks)
  wheelbase z=+24.5 / -24.5 (3.06 blocks) wheel radius 5.2 (10.4u = 0.65 block)
"""
import json
import math
import shutil
from pathlib import Path
from atlas import build_atlas, uv_rect

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / 'pack' / 'build'
NS = 'horizonv2'
BODY_ID = 'v2_sedan_body'
WHEEL_ID = 'v2_sedan_wheel'

# ---------------- parameters (E90 will override these) ----------------
P = dict(
    length=76.0,                # overall hull length
    width=28.0,                 # overall hull width
    hull_bottom=4.6, hull_top=13.2,
    chassis_bottom=2.6, chassis_top=5.0,
    cabin_width=23.0,           # glasshouse width
    cabin_x=11.5,               # cabin half width
    beltline=13.2,
    ws_base_y=13.2, ws_base_z=9.0,   # windshield slab from here...
    ws_top_y=17.9,  ws_top_z=-2.2,   # ...to here (dx/dz = tan 22.5 deg)
    roof_z_front=-2.2, roof_z_rear=-17.6, roof_thickness=1.5,
    rw_base_y=17.35, rw_base_z=-17.1,  # rear glass tucks under the roof overhang...
    rw_top_y=14.2,  rw_top_z=-25.5,   # ...down to here
    deck_z_rear=-38.0,          # trunk rear edge
    wheel_radius=5.2, wheel_width=2.8,
    wheel_z=24.5, track_half=12.2,
)

def f(region, uv=None):
    return {'texture': '#atlas', 'uv': list(uv if uv is not None else uv_rect(region))}

def f_flipu(region):
    x0, y0, x1, y1 = uv_rect(region)
    return {'texture': '#atlas', 'uv': [x1, y0, x0, y1]}

def box(name, x0, y0, z0, x1, y1, z1, faces, rotation=None):
    out = {}
    for face, spec in faces.items():
        if isinstance(spec, str):
            out[face] = f(spec)
        elif isinstance(spec, tuple):
            out[face] = f(spec[0], spec[1])
        else:
            out[face] = spec
    el = {'name': name, 'from': [round(x0, 3), round(y0, 3), round(z0, 3)],
          'to': [round(x1, 3), round(y1, 3), round(z1, 3)], 'faces': out}
    if rotation:
        el['rotation'] = rotation
    return el

def slope_slab(name, width, thickness, p_from, p_to, faces, n_tex):
    """Slab rotated about x-axis through its midpoint; covers p_from->p_to in (y,z)."""
    y0, z0 = p_from
    y1, z1 = p_to
    dy, dz = y1 - y0, z1 - z0
    length = math.hypot(dy, dz)
    angle = math.degrees(math.atan2(dy, -dz)) if abs(dz) > 1e-6 else 0.0
    # snap to the 22.5 grid the game allows
    angle = round(angle / 22.5) * 22.5
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    hx, hl, ht = width / 2, length / 2, thickness / 2
    el = box(name, -hx, cy - ht, cz - hl, hx, cy + ht, cz + hl, faces)
    el['rotation'] = {'origin': [0, round(cy, 3), round(cz, 3)], 'axis': 'x', 'angle': angle}
    return el

def build_body():
    els = []
    p = P
    L, W = p['length'] / 2, p['width'] / 2
    hb, ht = p['hull_bottom'], p['hull_top']
    # --- under-tray / chassis ---
    els.append(box('chassis', -W + 0.6, p['chassis_bottom'], -L + 1.0, W - 0.6, p['chassis_top'], L - 1.0,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- main hull ---
    els.append(box('hull', -W, hb, -L, W, ht, L,
                   {'east': 'side', 'west': 'side', 'north': 'paint', 'south': 'paint',
                    'up': 'paint', 'down': 'shadow'}))
    # --- hood power bulge (subtle) ---
    els.append(box('hood_bulge', -5.5, ht, 12.0, 5.5, ht + 0.7, 26.0,
                   {'up': 'paint_light', 'north': 'paint_light', 'south': 'paint_light',
                    'east': 'paint_light', 'west': 'paint_light', 'down': 'paint'}))
    # --- windshield slab (22.5 deg) ---
    els.append(slope_slab('windshield', p['cabin_width'] - 1.0, 1.1,
                          (p['ws_base_y'], p['ws_base_z']), (p['ws_top_y'], p['ws_top_z']),
                          {'north': 'glass_plain', 'south': 'glass_plain',
                           'east': 'paint_dark', 'west': 'paint_dark',
                           'up': 'glass_plain', 'down': 'glass_plain'}, 'glass_plain'))
    # --- roof ---
    rz0, rz1 = p['roof_z_rear'], p['roof_z_front']
    ry = p['ws_top_y']
    roof_x = p['cabin_x'] * 0.88   # roof tapers inboard of the beltline
    els.append(box('roof', -roof_x, ry, rz0, roof_x, ry + p['roof_thickness'], rz1,
                   {'up': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'east': 'paint_roof', 'west': 'paint_roof', 'down': 'paint_dark'}))
    # --- rear glass slab ---
    els.append(slope_slab('rear_glass', p['cabin_width'] - 1.0, 1.1,
                          (p['rw_base_y'], p['rw_base_z']), (p['rw_top_y'], p['rw_top_z']),
                          {'north': 'glass_plain', 'south': 'glass_plain',
                           'east': 'paint_dark', 'west': 'paint_dark',
                           'up': 'glass_plain', 'down': 'glass_plain'}, 'glass_plain'))
    # --- side glass (vertical, painted B-pillar in texture) ---
    els.append(box('glass_left', -p['cabin_x'] - 0.3, hb + 4.0, p['rw_top_z'] + 1.2,
                   -p['cabin_x'] + 0.05, ry + 0.4, p['ws_base_z'] - 0.3,
                   {'west': 'glass', 'east': 'glass',
                    'north': 'paint_dark', 'south': 'paint_dark',
                    'up': 'paint_roof', 'down': 'paint_dark'}))
    els.append(box('glass_right', p['cabin_x'] - 0.05, hb + 4.0, p['rw_top_z'] + 1.2,
                   p['cabin_x'] + 0.3, ry + 0.4, p['ws_base_z'] - 0.3,
                   {'east': 'glass', 'west': 'glass',
                    'north': 'paint_dark', 'south': 'paint_dark',
                    'up': 'paint_roof', 'down': 'paint_dark'}))
    # --- A-pillars: rotated slabs parallel to the windshield ---
    def inset_segment(y0, z0, y1, z1, dy):
        # move both ends inwards along the segment by dy units
        length = math.hypot(y1 - y0, z1 - z0)
        uy, uz = (y1 - y0) / length, (z1 - z0) / length
        return (y0 + uy * dy, z0 + uz * dy), (y1 - uy * dy, z1 - uz * dy)
    for sx in (-1, 1):
        a, b = inset_segment(p['ws_base_y'], p['ws_base_z'], p['ws_top_y'], p['ws_top_z'], 1.6)
        slab = slope_slab('apillar_l' if sx < 0 else 'apillar_r', 1.3, 1.5, a, b,
                          {'north': 'paint_dark', 'south': 'paint_dark',
                           'east': 'paint_dark', 'west': 'paint_dark',
                           'up': 'paint_dark', 'down': 'paint_dark'}, 'paint_dark')
        cx = sx * (p['cabin_x'] - 0.45)
        slab['from'] = [slab['from'][0] + cx, slab['from'][1], slab['from'][2]]
        slab['to'] = [slab['to'][0] + cx, slab['to'][1], slab['to'][2]]
        slab['rotation']['origin'] = [cx, slab['rotation']['origin'][1], slab['rotation']['origin'][2]]
        els.append(slab)
    # --- C-pillars: rotated slabs parallel to the rear glass ---
    for sx in (-1, 1):
        a, b = inset_segment(p['rw_base_y'], p['rw_base_z'], p['rw_top_y'], p['rw_top_z'], 1.4)
        slab = slope_slab('cpillar_l' if sx < 0 else 'cpillar_r', 1.45, 1.5, a, b,
                          {'north': 'paint_dark', 'south': 'paint_dark',
                           'east': 'paint_dark', 'west': 'paint_dark',
                           'up': 'paint_dark', 'down': 'paint_dark'}, 'paint_dark')
        cx = sx * (p['cabin_x'] - 0.45)
        slab['from'] = [slab['from'][0] + cx, slab['from'][1], slab['from'][2]]
        slab['to'] = [slab['to'][0] + cx, slab['to'][1], slab['to'][2]]
        slab['rotation']['origin'] = [cx, slab['rotation']['origin'][1], slab['rotation']['origin'][2]]
        els.append(slab)
    # --- ducktail / lip spoiler ---
    els.append(box('ducktail', -11.0, ht, L - 3.0, 11.0, ht + 1.15, L + 0.4,
                   {'up': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'east': 'paint_roof', 'west': 'paint_roof', 'down': 'paint'}))
    # --- bumpers ---
    els.append(box('front_bumper', -W - 0.3, 5.6, L - 0.9, W + 0.3, 8.4, L + 1.6,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    els.append(box('rear_bumper', -W - 0.3, 5.6, -L - 1.6, W + 0.3, 8.4, -L + 0.9,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- front splitter ---
    els.append(box('splitter', -W + 1.0, hb - 1.4, L - 0.4, W - 1.0, hb - 0.2, L + 1.8,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- grille + intake ---
    els.append(box('grille', -10.6, 8.6, L + 0.4, 10.6, 11.6, L + 1.35,
                   {'north': 'grille', 'south': 'grille', 'east': 'grille', 'west': 'grille',
                    'up': 'trim', 'down': 'trim'}))
    els.append(box('intake', -13.0, 6.6, L + 0.35, 13.0, 8.6, L + 1.35,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- headlights ---
    els.append(box('headlamp_l', -W + 0.35, 8.9, L - 0.5, -7.9, 12.0, L + 1.0,
                   {'north': 'lamp', 'south': f_flipu('lamp'), 'east': 'lamp', 'west': 'lamp',
                    'up': 'lamp', 'down': 'lamp'}))
    els.append(box('headlamp_r', 7.9, 8.9, L - 0.5, W - 0.35, 12.0, L + 1.0,
                   {'north': 'lamp', 'south': 'lamp', 'east': 'lamp', 'west': 'lamp',
                    'up': 'lamp', 'down': 'lamp'}))
    # --- taillights ---
    els.append(box('tail_l', -W + 0.35, 8.9, -L - 1.0, -6.9, 12.0, -L + 0.5,
                   {'south': 'tail', 'north': 'tail', 'east': 'tail', 'west': 'tail',
                    'up': 'tail', 'down': 'tail'}))
    els.append(box('tail_r', 6.9, 8.9, -L - 1.0, W - 0.35, 12.0, -L + 0.5,
                   {'south': 'tail', 'north': 'tail', 'east': 'tail', 'west': 'tail',
                    'up': 'tail', 'down': 'tail'}))
    # --- plates ---
    els.append(box('plate_f', -4.3, 6.35, L + 1.62, 4.3, 8.15, L + 2.4,
                   {'north': 'plate', 'south': 'plate', 'east': 'plate', 'west': 'plate',
                    'up': 'plate', 'down': 'plate'}))
    els.append(box('plate_r', -4.3, 6.35, -L - 2.4, 4.3, 8.15, -L - 1.62,
                   {'south': 'plate', 'north': 'plate', 'east': 'plate', 'west': 'plate',
                    'up': 'plate', 'down': 'plate'}))
    # --- side sills ---
    els.append(box('sill_l', -W - 0.35, hb - 0.9, -29.0, -W + 0.55, hb + 0.7, 29.0,
                   {'west': 'trim', 'east': 'trim', 'north': 'trim', 'south': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    els.append(box('sill_r', W - 0.55, hb - 0.9, -29.0, W + 0.35, hb + 0.7, 29.0,
                   {'east': 'trim', 'west': 'trim', 'north': 'trim', 'south': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- mirrors (attached to glasshouse lower corners) ---
    els.append(box('mirror_l', -p['cabin_x'] - 2.4, hb + 6.4, 5.6, -p['cabin_x'] - 0.15, hb + 8.9, 8.3,
                   {'west': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'east': 'paint_roof', 'up': 'paint_roof', 'down': 'paint_dark'}))
    els.append(box('mirror_r', p['cabin_x'] + 0.15, hb + 6.4, 5.6, p['cabin_x'] + 2.4, hb + 8.9, 8.3,
                   {'east': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'west': 'paint_roof', 'up': 'paint_roof', 'down': 'paint_dark'}))
    # --- exhaust ---
    els.append(box('exhaust', -9.0, 3.3, -L - 1.1, -7.8, 4.3, -L + 1.5,
                   {'south': 'chrome', 'north': 'chrome', 'east': 'chrome', 'west': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    return els

def build_wheel():
    r, w = P['wheel_radius'], P['wheel_width']
    return [box('wheel', -w / 2, -r, -r, w / 2, r, r,
                {'east': 'alloy', 'west': 'alloy', 'north': 'tire', 'south': 'tire',
                 'up': 'tire', 'down': 'tire'})]

def emit_pack():
    out = BUILD
    if out.exists():
        shutil.rmtree(out)
    models = out / 'assets' / NS / 'models' / 'item'
    items = out / 'assets' / NS / 'items'
    textures = out / 'assets' / NS / 'textures' / 'item'
    for d in (models, items, textures):
        d.mkdir(parents=True)
    build_atlas().save(textures / 'v2_sedan_atlas.png')
    body = {'ambientocclusion': False,
            'textures': {'atlas': f'{NS}:item/v2_sedan_atlas'},
            'elements': build_body()}
    wheel = {'ambientocclusion': False,
             'textures': {'atlas': f'{NS}:item/v2_sedan_atlas'},
             'elements': build_wheel()}
    (models / f'{BODY_ID}.json').write_text(json.dumps(body, separators=(',', ':')))
    (models / f'{WHEEL_ID}.json').write_text(json.dumps(wheel, separators=(',', ':')))
    (items / f'{BODY_ID}.json').write_text(json.dumps(
        {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{BODY_ID}'}}, separators=(',', ':')))
    (items / f'{WHEEL_ID}.json').write_text(json.dumps(
        {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{WHEEL_ID}'}}, separators=(',', ':')))
    (out / 'pack.mcmeta').write_text(json.dumps(
        {'pack': {'pack_format': 46, 'description': 'Horizon Vehicles v2 - sedan'}}, indent=2))
    print('body elements:', len(body['elements']), 'wheel elements:', len(wheel['elements']))
    for e in body['elements']:
        if 'rotation' in e:
            print('rotated:', e['name'], e['rotation'])
    print('pack written to', out)

if __name__ == '__main__':
    emit_pack()
