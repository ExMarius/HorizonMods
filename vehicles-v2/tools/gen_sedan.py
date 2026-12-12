#!/usr/bin/env python3
"""Generate the v2 sedan (body + wheel) as vanilla model JSONs + item definitions.

Real-world scale: 16 units = 1 block. Front of car is +z.
No glass anywhere: the glasshouse is an OPEN frame (A/B/C pillars + roof), so the
detailed interior is visible from outside - like the Horizon OffRoader.
Interior: 5 seats (2 buckets + rear bench), dash, cluster hump, centre console,
steering wheel, gear stick, carpet, door cards.
Single-axis rotations only, snapped to the 22.5 deg grid the game allows.
All faces are explicit; junctions are butt joints or hidden interpenetration -
no visible coplanar overlaps.

Layout (units):
  length  -38..38   (76u = 4.75 blocks)   width +/-14 (28u = 1.75 blocks)
  hull    y 4.6..13.2 (body side 8.6u ~ 0.54 block)   beltline y=13.2
  roof    y 17.9..19.4   |   antenna up to 21.3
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

P = dict(
    length=76.0,
    width=28.0,
    hull_bottom=4.6, hull_top=13.2,
    chassis_bottom=2.6, chassis_top=5.0,
    beltline=13.2,
    roof_z_front=0.2, roof_z_rear=-17.6, roof_thickness=1.5,
    ws_base_y=13.2, ws_base_z=9.0,   # A-pillar slope from here (windshield aperture)
    ws_top_y=17.9,  ws_top_z=-2.2,   # ...to here
    rw_base_y=17.35, rw_base_z=-17.1,  # C-pillar slope from here (rear aperture)
    rw_top_y=14.2,  rw_top_z=-25.5,   # ...down to here
    roof_x=10.1,
    deck_z_rear=-38.0,
    wheel_radius=5.2, wheel_width=2.8,
    wheel_z=24.5, track_half=12.9,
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
    # --- floor pan (replaces a solid hull) ---
    els.append(box('floor', -12.9, hb, -L + 0.8, 12.9, 5.6, L - 0.8,
                   {'up': 'carpet', 'down': 'shadow', 'north': 'trim', 'south': 'trim',
                    'east': 'trim', 'west': 'trim'}))
    # --- side skins (full length; flanks for fenders/doors/quarters) ---
    els.append(box('side_l', -14.0, hb, -L, -12.6, ht, L,
                   {'west': 'side', 'east': 'interior', 'north': 'side', 'south': 'side',
                    'up': 'side', 'down': 'trim'}))
    els.append(box('side_r', 12.6, hb, -L, 14.0, ht, L,
                   {'east': 'side', 'west': 'interior', 'north': 'side', 'south': 'side',
                    'up': 'side', 'down': 'trim'}))
    # --- rocker chrome blades ---
    els.append(box('rocker_chrome_l', -14.3, 5.75, -19.0, -13.95, 6.35, 18.0,
                   {'west': 'chrome', 'east': 'chrome', 'north': 'chrome', 'south': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    els.append(box('rocker_chrome_r', 13.95, 5.75, -19.0, 14.3, 6.35, 18.0,
                   {'east': 'chrome', 'west': 'chrome', 'north': 'chrome', 'south': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    # --- nose clip (front structure) ---
    els.append(box('nose', -13.9, hb, 30.0, 13.9, ht, L,
                   {'north': 'paint', 'south': 'paint', 'east': 'paint', 'west': 'paint',
                    'up': 'paint', 'down': 'shadow'}))
    # --- hood panel over the engine bay ---
    els.append(box('hood', -13.6, 12.4, 9.0, 13.6, 13.2, 30.0,
                   {'up': 'paint', 'down': 'trim', 'north': 'paint', 'south': 'paint',
                    'east': 'trim', 'west': 'trim'}))
    # --- hood power bulge ---
    els.append(box('hood_bulge', -5.5, 13.2, 12.0, 5.5, 13.9, 26.0,
                   {'up': 'paint_light', 'north': 'paint_light', 'south': 'paint_light',
                    'east': 'paint_light', 'west': 'paint_light', 'down': 'paint'}))
    # --- hood chrome shut lines (panel gaps) ---
    for sx in (-1, 1):
        els.append(box('hood_shut_%s' % ('l' if sx < 0 else 'r'),
                       sx * 13.15 - (0.4 if sx < 0 else 0), 13.18, 9.0,
                       sx * 13.15 + (0.4 if sx > 0 else 0), 13.33, 30.0,
                       {'up': 'chrome', 'down': 'chrome', 'north': 'chrome', 'south': 'chrome',
                        'east': 'chrome', 'west': 'chrome'}))
    # --- rear clip (trunk structure) ---
    els.append(box('rear_clip', -13.9, hb, -L, 13.9, ht, -21.0,
                   {'south': 'paint', 'north': 'paint', 'east': 'paint', 'west': 'paint',
                    'up': 'paint', 'down': 'shadow'}))
    # --- trunk bulkhead (closes the cabin from the trunk void) ---
    els.append(box('bulkhead', -13.0, 5.0, -18.6, 13.0, ht, -17.8,
                   {'north': 'interior', 'south': 'interior', 'east': 'interior',
                    'west': 'interior', 'up': 'interior', 'down': 'carpet'}))
    # --- firewall between engine bay and cabin ---
    els.append(box('firewall', -12.9, 5.0, 8.5, 12.9, ht, 9.0,
                   {'north': 'trim', 'south': 'interior', 'east': 'interior', 'west': 'interior',
                    'up': 'paint_dark', 'down': 'carpet'}))
    # --- roof (front edge extended to lap the B-pillars) ---
    rz0, rz1 = p['roof_z_rear'], p['roof_z_front']
    ry = p['ws_top_y']
    els.append(box('roof', -p['roof_x'], ry, rz0, p['roof_x'], ry + p['roof_thickness'], rz1,
                   {'up': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'east': 'paint_roof', 'west': 'paint_roof', 'down': 'headliner'}))
    # --- windshield header beam (red; ties the A-pillar tops across) ---
    els.append(box('header', -10.9, 16.15, 1.2, 10.9, 17.9, 3.4,
                   {'north': 'paint_dark', 'south': 'paint_roof', 'east': 'paint_roof',
                    'west': 'paint_roof', 'up': 'paint_roof', 'down': 'paint_roof'}))
    # --- chrome drip rails along the roof edges ---
    for sx in (-1, 1):
        els.append(box('driprail_%s' % ('l' if sx < 0 else 'r'),
                       sx * 10.15 - (0.6 if sx < 0 else 0), 17.35, rz0 - 0.1,
                       sx * 10.15 + (0.6 if sx >= 0 else 0) + (0.0 if sx > 0 else 0.0), 18.35, rz1 + 0.1,
                       {'up': 'chrome', 'down': 'chrome', 'north': 'chrome', 'south': 'chrome',
                        'east': 'chrome', 'west': 'chrome'}))
    # --- A-pillars: rotated slabs parallel to the windshield aperture ---
    def extended_segment(y0, z0, y1, z1, ext_start, ext_end):
        length = math.hypot(y1 - y0, z1 - z0)
        uy, uz = (y1 - y0) / length, (z1 - z0) / length
        return (y0 - uy * ext_start, z0 - uz * ext_start), (y1 + uy * ext_end, z1 + uz * ext_end)
    for sx in (-1, 1):
        a, b = extended_segment(p['ws_base_y'], p['ws_base_z'], p['ws_top_y'], p['ws_top_z'], 1.9, 1.1)
        slab = slope_slab('apillar_l' if sx < 0 else 'apillar_r', 1.3, 1.5, a, b,
                          {'north': 'paint', 'south': 'paint',
                           'east': 'paint', 'west': 'paint',
                           'up': 'paint', 'down': 'paint'}, 'paint')
        cx = sx * 11.05
        slab['from'] = [slab['from'][0] + cx, slab['from'][1], slab['from'][2]]
        slab['to'] = [slab['to'][0] + cx, slab['to'][1], slab['to'][2]]
        slab['rotation']['origin'] = [cx, slab['rotation']['origin'][1], slab['rotation']['origin'][2]]
        els.append(slab)
    # --- B-pillars (updated: inside the roof zone, lapped by the roof slab) ---
    els.append(box('bpillar_l', -12.95, 5.6, -2.9, -11.4, ry + 0.7, -1.3,
                   {'west': 'paint', 'east': 'paint', 'north': 'paint',
                    'south': 'paint', 'up': 'paint', 'down': 'paint'}))
    els.append(box('bpillar_r', 11.4, 5.6, -2.9, 12.95, ry + 0.7, -1.3,
                   {'east': 'paint', 'west': 'paint', 'north': 'paint',
                    'south': 'paint', 'up': 'paint', 'down': 'paint'}))
    # --- C-pillars: rotated slabs parallel to the rear aperture ---
    for sx in (-1, 1):
        a, b = extended_segment(p['rw_base_y'], p['rw_base_z'], p['rw_top_y'], p['rw_top_z'], 1.2, 2.6)
        slab = slope_slab('cpillar_l' if sx < 0 else 'cpillar_r', 1.45, 1.5, a, b,
                          {'north': 'paint', 'south': 'paint',
                           'east': 'paint', 'west': 'paint',
                           'up': 'paint', 'down': 'paint'}, 'paint')
        cx = sx * 11.05
        slab['from'] = [slab['from'][0] + cx, slab['from'][1], slab['from'][2]]
        slab['to'] = [slab['to'][0] + cx, slab['to'][1], slab['to'][2]]
        slab['rotation']['origin'] = [cx, slab['rotation']['origin'][1], slab['rotation']['origin'][2]]
        els.append(slab)
    # ================= INTERIOR (visible through the open glasshouse) =================
    # --- carpet ---
    els.append(box('carpet', -12.4, 5.6, -17.4, 12.4, 6.1, 8.4,
                   {'up': 'carpet', 'down': 'carpet', 'north': 'carpet', 'south': 'carpet',
                    'east': 'carpet', 'west': 'carpet'}))
    # --- transmission tunnel ---
    els.append(box('tunnel', -2.2, 6.1, -8.5, 2.2, 8.3, 8.5,
                   {'up': 'console', 'down': 'console', 'north': 'console',
                    'south': 'console', 'east': 'console', 'west': 'console'}))
    # --- centre console with armrest top ---
    els.append(box('console', -2.0, 8.3, -5.6, 2.0, 10.1, 5.0,
                   {'up': 'console', 'down': 'console', 'north': 'console', 'south': 'console',
                    'east': 'console', 'west': 'console'}))
    els.append(box('console_lid', -1.85, 10.1, -5.45, 1.85, 10.34, 4.85,
                   {'up': 'wood', 'down': 'wood', 'north': 'wood', 'south': 'wood',
                    'east': 'wood', 'west': 'wood'}))
    # --- gear stick + knob (ahead of the console) ---
    els.append(box('gear_stick', -0.32, 8.3, 5.7, 0.32, 9.8, 6.3,
                   {'up': 'trim', 'down': 'trim', 'north': 'trim', 'south': 'trim',
                    'east': 'trim', 'west': 'trim'}))
    els.append(box('gear_knob', -0.55, 9.8, 5.45, 0.55, 10.55, 6.55,
                   {'up': 'dash_dark', 'down': 'dash_dark', 'north': 'dash_dark',
                    'south': 'dash_dark', 'east': 'dash_dark', 'west': 'dash_dark'}))
    # --- dashboard beam ---
    els.append(box('dash', -12.5, 10.3, 6.6, 12.5, 12.5, 8.3,
                   {'up': 'interior', 'down': 'interior', 'north': 'interior',
                    'south': 'interior', 'east': 'interior', 'west': 'interior'}))
    # --- instrument cluster hump (driver side = left, LHD) ---
    els.append(box('cluster', -8.6, 12.5, 7.0, -3.6, 13.2, 8.2,
                   {'up': 'dash_dark', 'down': 'dash_dark', 'north': 'dash_dark',
                    'south': 'dash_dark', 'east': 'dash_dark', 'west': 'dash_dark'}))
    # --- glovebox lid (passenger side) ---
    els.append(box('glovebox', 3.6, 10.55, 6.45, 12.0, 11.95, 6.7,
                   {'up': 'wood', 'down': 'wood', 'north': 'wood',
                    'south': 'wood', 'east': 'wood', 'west': 'wood'}))
    # --- wood + chrome double strip across the dash face ---
    els.append(box('dash_wood', -12.5, 11.15, 6.44, 12.5, 11.6, 6.62,
                   {'south': 'wood', 'north': 'wood', 'east': 'wood', 'west': 'wood',
                    'up': 'wood', 'down': 'wood'}))
    els.append(box('dash_chrome', -12.5, 11.72, 6.46, 12.5, 12.0, 6.6,
                   {'south': 'chrome', 'north': 'chrome', 'east': 'chrome', 'west': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    # --- steering column (tilted slab, offset to the LHD driver side) ---
    col = slope_slab('steer_column', 1.0, 0.7, (9.3, 6.35), (10.9, 4.75),
                     {'north': 'dash_dark', 'south': 'dash_dark',
                      'east': 'dash_dark', 'west': 'dash_dark',
                      'up': 'dash_dark', 'down': 'dash_dark'}, 'dash_dark')
    for key in ('from', 'to'):
        col[key] = [col[key][0] - 5.6, col[key][1], col[key][2]]
    col['rotation']['origin'] = [-5.6, col['rotation']['origin'][1], col['rotation']['origin'][2]]
    els.append(col)
    # --- steering rim (solid tilt slab) + hub ---
    rim = slope_slab('steer_rim', 5.4, 0.55, (10.65, 5.05), (11.25, 4.45),
                     {'north': 'dash_dark', 'south': 'dash_dark',
                      'east': 'dash_dark', 'west': 'dash_dark',
                      'up': 'dash_dark', 'down': 'dash_dark'}, 'dash_dark')
    for key in ('from', 'to'):
        rim[key] = [rim[key][0] - 5.6, rim[key][1], rim[key][2]]
    rim['rotation']['origin'] = [-5.6, rim['rotation']['origin'][1], rim['rotation']['origin'][2]]
    els.append(rim)
    els.append(box('steer_hub', -6.35, 10.35, 4.6, -4.85, 11.15, 5.2,
                   {'up': 'chrome', 'down': 'chrome', 'north': 'chrome',
                    'south': 'chrome', 'east': 'chrome', 'west': 'chrome'}))
    # --- front bucket seats (2) ---
    for sx in (-1, 1):
        x0, x1 = (sx * 4.5, sx * 9.9) if sx > 0 else (-9.9, -4.5)
        tag = 'r' if sx > 0 else 'l'
        els.append(box('seat_base_%s' % tag, x0, 6.1, 0.3, x1, 8.2, 6.9,
                       {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                        'east': 'seat', 'west': 'seat'}))
        els.append(box('seat_back_%s' % tag, x0, 8.2, -1.5, x1, 13.9, 0.9,
                       {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                        'east': 'seat', 'west': 'seat'}))
        hx0, hx1 = ((5.4, 9.0) if sx > 0 else (-9.0, -5.4))
        els.append(box('headrest_%s' % tag, hx0, 13.6, -1.3, hx1, 15.5, 0.7,
                       {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                        'east': 'seat', 'west': 'seat'}))
    # --- rear bench + headrests (3 seats -> 5 total) ---
    els.append(box('bench_base', -11.3, 6.1, -11.3, 11.3, 7.9, -5.8,
                   {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                    'east': 'seat', 'west': 'seat'}))
    els.append(box('bench_back', -11.3, 7.9, -14.9, 11.3, 13.6, -12.4,
                   {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                    'east': 'seat', 'west': 'seat'}))
    for tag, x0, x1 in (('l', -10.1, -6.7), ('r', 6.7, 10.1)):
        els.append(box('bench_headrest_%s' % tag, x0, 13.3, -14.6, x1, 15.0, -12.6,
                       {'up': 'seat', 'down': 'seat', 'north': 'seat', 'south': 'seat',
                        'east': 'seat', 'west': 'seat'}))
    # ================= EXTERIOR DETAILS (kept, glass-free) =================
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
    # --- rear diffuser fins ---
    for fx in (-6.0, 0.0, 6.0):
        els.append(box('diffuser_fin_%s' % int(fx + 100), fx - 0.45, 3.0, -L - 0.2, fx + 0.45, 5.15, -L + 1.45,
                       {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                        'up': 'trim', 'down': 'trim'}))
    # --- front splitter ---
    els.append(box('splitter', -W + 1.0, hb - 1.4, L - 0.4, W - 1.0, hb - 0.2, L + 1.8,
                   {'north': 'trim', 'south': 'trim', 'east': 'trim', 'west': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- grille + intake (chrome surround panel sits behind, border shows) ---
    els.append(box('grille_frame', -11.1, 8.35, L + 0.30, 11.1, 11.85, L + 0.44,
                   {'north': 'chrome', 'south': 'chrome', 'east': 'chrome', 'west': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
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
    els.append(box('brow_lamp_l', -W - 0.05, 11.95, L - 0.6, -7.9 + 0.05, 12.5, L + 1.05,
                   {'up': 'chrome', 'down': 'chrome', 'north': 'chrome', 'south': 'chrome',
                    'east': 'chrome', 'west': 'chrome'}))
    els.append(box('brow_lamp_r', 7.9 - 0.05, 11.95, L - 0.6, W + 0.05, 12.5, L + 1.05,
                   {'up': 'chrome', 'down': 'chrome', 'north': 'chrome', 'south': 'chrome',
                    'east': 'chrome', 'west': 'chrome'}))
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
                   {'south': f_flipu('plate'), 'north': 'plate', 'east': 'plate', 'west': 'plate',
                    'up': 'plate', 'down': 'plate'}))
    # --- side sills ---
    els.append(box('sill_l', -W - 0.35, hb - 0.9, -19.0, -W + 0.55, hb + 0.7, 18.0,
                   {'west': 'trim', 'east': 'trim', 'north': 'trim', 'south': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    els.append(box('sill_r', W - 0.55, hb - 0.9, -19.0, W + 0.35, hb + 0.7, 18.0,
                   {'east': 'trim', 'west': 'trim', 'north': 'trim', 'south': 'trim',
                    'up': 'trim', 'down': 'trim'}))
    # --- mirrors ---
    els.append(box('mirror_l', -13.9, hb + 6.6, 5.4, -11.35, hb + 9.3, 8.7,
                   {'west': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'east': 'paint_roof', 'up': 'paint_roof', 'down': 'paint_dark'}))
    els.append(box('mirror_r', 11.35, hb + 6.6, 5.4, 13.9, hb + 9.3, 8.7,
                   {'east': 'paint_roof', 'north': 'paint_roof', 'south': 'paint_roof',
                    'west': 'paint_roof', 'up': 'paint_roof', 'down': 'paint_dark'}))
    # --- exhaust ---
    els.append(box('exhaust_l', -9.4, 3.3, -L - 1.1, -8.2, 4.3, -L + 1.5,
                   {'south': 'chrome', 'north': 'chrome', 'east': 'chrome', 'west': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    els.append(box('exhaust_r', 8.2, 3.3, -L - 1.1, 9.4, 4.3, -L + 1.5,
                   {'south': 'chrome', 'north': 'chrome', 'east': 'chrome', 'west': 'chrome',
                    'up': 'chrome', 'down': 'chrome'}))
    # --- trunk lid panel (breaks up the rear deck) ---
    els.append(box('trunk_lid', -12.3, ht, -33.2, 12.3, ht + 0.28, -22.6,
                   {'up': 'paint_dark', 'north': 'paint_dark', 'south': 'paint_dark',
                    'east': 'paint_dark', 'west': 'paint_dark', 'down': 'paint'}))
    # --- trunk shut line bar (front edge of the lid) ---
    els.append(box('trunk_shut', -12.7, ht, -22.5, 12.7, ht + 0.18, -21.9,
                   {'up': 'trim', 'north': 'trim', 'south': 'trim',
                    'east': 'trim', 'west': 'trim', 'down': 'trim'}))
    # --- chrome trunk badge ---
    els.append(box('badge', -0.7, 13.32, -22.05, 0.7, 13.72, -21.5,
                   {'up': 'chrome', 'down': 'chrome', 'north': 'chrome', 'south': 'chrome',
                    'east': 'chrome', 'west': 'chrome'}))
    # --- antenna (roof rear, right side) ---
    els.append(box('antenna', 7.0, ry + p['roof_thickness'], -14.9, 7.6, 21.3, -14.3,
                   {'up': 'trim', 'down': 'trim', 'north': 'trim', 'south': 'trim',
                    'east': 'trim', 'west': 'trim'}))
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
