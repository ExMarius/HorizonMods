#!/usr/bin/env python3
"""Export the sedan as a Blockbench .bbmodel for the BetterModel engine.

Reuses the exact geometry + atlas of the vanilla generator (gen_sedan.py) so both
backends render the same car. The bbmodel contains:

  - bone "body"      : all body cubes
  - bones "wheel_fl" / "wheel_fr" / "wheel_rl" / "wheel_rr" :
      each wheel cube (same geometry as build_wheel), positioned absolutely,
      pivot (bone origin) at the wheel centre so local X rotation spins it.

16 units = 1 block, y-up, front = +z — same convention as the vanilla model.
Deterministic output (uuid5), no manual editing.

Output: vehicles-v2/models/v2_sedan.bbmodel
"""
import base64
import json
import math
import uuid
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from atlas import build_atlas, uv_rect, REGIONS  # noqa: E402
from gen_sedan import build_body, build_wheel, P   # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'models' / 'v2_sedan.bbmodel'
NAMESPACE = uuid.UUID('12345678-9abc-def0-1234-56789abcdeff')
MODEL_NAME = 'v2_sedan'


def uid(name):
    return str(uuid.uuid5(NAMESPACE, f'{MODEL_NAME}:{name}'))


def cube(name, box_el, texture_index=0):
    """Convert a vanilla-model element (from gen_sedan.box) into a bbmodel cube."""
    rot = {'x': 0.0, 'y': 0.0, 'z': 0.0}
    origin = [0.0, 0.0, 0.0]
    if 'rotation' in box_el:
        r = box_el['rotation']
        rot[r['axis']] = float(r['angle'])
        origin = list(r['origin'])
    faces = {}
    for face in ('north', 'south', 'east', 'west', 'up', 'down'):
        spec = box_el['faces'][face]
        uv = spec['uv']  # vanilla [u1, v1, u2, v2] in pixels
        faces[face] = {'uv': [float(uv[0]), float(uv[1]), float(uv[2]), float(uv[3])],
                       'rotation': 0, 'texture': texture_index}
    return {
        'name': name,
        'type': 'cube',
        'uuid': uid(name),
        'from': box_el['from'],
        'to': box_el['to'],
        'inflate': 0.0,
        'rotation': [rot['x'], rot['y'], rot['z']],
        'origin': [float(v) for v in origin],
        'faces': faces,
        'light_emission': 0,
        'visibility': True,
    }


def translate(box_el, dx, dy, dz):
    el = dict(box_el)
    el['from'] = [box_el['from'][0] + dx, box_el['from'][1] + dy, box_el['from'][2] + dz]
    el['to'] = [box_el['to'][0] + dx, box_el['to'][1] + dy, box_el['to'][2] + dz]
    if 'rotation' in el:
        r = dict(el['rotation'])
        r['origin'] = [el['rotation']['origin'][0] + dx,
                       el['rotation']['origin'][1] + dy,
                       el['rotation']['origin'][2] + dz]
        el['rotation'] = r
    return el


def group(name, origin, children_uuids):
    return {
        'name': name,
        'uuid': uid('group:' + name),
        'origin': [float(v) for v in origin],
        'rotation': [0.0, 0.0, 0.0],
        'light_emission': 0,
        'visibility': True,
        'children': list(children_uuids),
    }


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)

    elements = []
    outliner = []

    # --- body bone ---
    body_boxes = build_body()
    body_uuids = []
    for el in body_boxes:
        c = cube(el['name'], el)
        elements.append(c)
        body_uuids.append(c['uuid'])
    outliner.append(group('body', [0.0, 0.0, 0.0], body_uuids))

    # --- wheel bones (pivot at each wheel centre, spin about local X) ---
    track, wz = P['track_half'], P['wheel_z']
    positions = {
        'wheel_fl': (-track, P['wheel_radius'], wz),
        'wheel_fr': ( track, P['wheel_radius'], wz),
        'wheel_rl': (-track, P['wheel_radius'], -wz),
        'wheel_rr': ( track, P['wheel_radius'], -wz),
    }
    wheel_proto = build_wheel()[0]
    for name, (x, y, z) in positions.items():
        translated = translate(wheel_proto, x, y, z)
        c = cube(name, translated)
        elements.append(c)
        outliner.append(group(name, [x, y, z], [c['uuid']]))

    # --- textures (atlas embedded as base64 data URI) ---
    atlas_path = ROOT / 'pack' / 'build' / 'assets' / 'horizonv2' / 'textures' / 'item' / 'v2_sedan_atlas.png'
    if not atlas_path.exists():
        build_atlas().save(atlas_path.parent / 'v2_sedan_atlas.png') if False else None
        # regenerate the full pack atlas deterministically
        import io
        buf = io.BytesIO()
        build_atlas().save(buf, format='PNG')
        atlas_bytes = buf.getvalue()
    else:
        atlas_bytes = atlas_path.read_bytes()
    from PIL import Image
    import io as _io
    atlas_size = Image.open(_io.BytesIO(atlas_bytes)).size
    aw, ah = atlas_size
    texture = {
        'name': 'atlas.png',
        'source': 'data:image/png;base64,' + base64.b64encode(atlas_bytes).decode('ascii'),
        'width': aw,
        'height': ah,
        'uv_width': aw,
        'uv_height': ah,
        'frame_time': 1,
        'frame_interpolate': False,
    }

    model = {
        'meta': {'format_version': '5.0.0'},
        'resolution': {'width': aw, 'height': ah},
        'elements': elements,
        'outliner': outliner,
        'textures': [texture],
    }
    OUT.write_text(json.dumps(model, separators=(',', ':')))
    print('elements:', len(elements), 'bones:', len(outliner))
    print('bbmodel written to', OUT)


if __name__ == '__main__':
    main()
