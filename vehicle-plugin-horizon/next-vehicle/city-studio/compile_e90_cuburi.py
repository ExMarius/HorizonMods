#!/usr/bin/env python3
"""Experimental cube-only E90 pack component, NOT a playable vehicle.

Groups static cuboids into bounded vanilla models instead of one display per
cube. Meshes are deliberately reported as missing: never install this output.
The future renderer must undo PACK_SCALE around the model centre, using the
translation in the manifest. Wheel meshes and dynamic parts are not compiled.
"""
import argparse
import base64
import json
import math
from pathlib import Path

from audit_integrare_e90 import MODEL

WIDTH = 1.14
WHEEL_RADIUS = 1.42
HEIGHT = (17.75 * 1.454 + 5 * WIDTH - 5 * WHEEL_RADIUS) / 17.75
LENGTH = 79.56 / 53.30
PACK_SCALE = 0.5
# y origin in preview units, as used by app.js; multiply by 1/16 for blocks.
GROUND = .15 * WIDTH - 5.15 * HEIGHT + 5 * WHEEL_RADIUS
MAX_ELEMENTS = 512


def compile_cubes(data):
    textures = {str(t['id']): t for t in data['textures']}
    cubes, meshes = [], []
    for e in data['elements']:
        if e['type'] == 'mesh':
            meshes.append(e['name'])
            continue
        if e['type'] != 'cube':
            raise ValueError('Unsupported element: ' + e['name'])
        if any(abs(v) > 1e-9 for v in e.get('rotation', [0, 0, 0])):
            raise ValueError('Rotated cuboid requires a separate transform: ' + e['name'])
        scale = (WIDTH, HEIGHT, LENGTH)
        lo = [8 + PACK_SCALE * e['from'][i] * scale[i] for i in range(3)]
        hi = [8 + PACK_SCALE * e['to'][i] * scale[i] for i in range(3)]
        if any(not math.isfinite(v) or not -16 <= v <= 32 for v in lo + hi):
            raise ValueError('Cuboid outside vanilla bounds: ' + e['name'])
        faces = {}
        for side, face in e['faces'].items():
            if face.get('texture') is None: continue
            slot = str(face['texture'])
            if slot not in textures: raise ValueError('Missing texture ' + slot)
            faces[side] = {'uv': face['uv'], 'texture': '#t' + slot}
            if face.get('rotation', 0): faces[side]['rotation'] = face['rotation']
        cubes.append({'from': lo, 'to': hi, 'faces': faces})
    if not meshes: raise ValueError('Expected meshes; check the source model before use')
    return cubes, meshes, textures


def build(output, data):
    output = Path(output)
    if output.exists() and any(output.iterdir()): raise ValueError('Output must be an empty directory')
    cubes, meshes, textures = compile_cubes(data)
    modeldir = output / 'assets/horizonvehicles/models/item'
    itemdir = output / 'assets/horizonvehicles/items'
    texdir = output / 'assets/horizonvehicles/textures/item'
    for p in (modeldir, itemdir, texdir): p.mkdir(parents=True, exist_ok=True)
    slots = {}
    for slot, texture in textures.items():
        uri = texture['source']
        if not uri.startswith('data:image/png;base64,'): raise ValueError('Texture is not embedded PNG')
        name = 'e90_texture_' + slot
        (texdir / (name + '.png')).write_bytes(base64.b64decode(uri.split(',', 1)[1], validate=True))
        slots['t' + slot] = 'horizonvehicles:item/' + name
    parts = []
    for start in range(0, len(cubes), MAX_ELEMENTS):
        part = 'e90_experimental_cubes_%02d' % len(parts)
        elements = cubes[start:start + MAX_ELEMENTS]
        (modeldir / (part + '.json')).write_text(json.dumps({'textures': slots, 'elements': elements}, separators=(',', ':')))
        (itemdir / (part + '.json')).write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': 'horizonvehicles:item/' + part}}))
        parts.append({'item_model': 'horizonvehicles:' + part, 'elements': len(elements)})
    manifest = {'status': 'INCOMPLETE - do not install', 'cube_parts': parts,
                'omitted_meshes': meshes, 'pack_scale': PACK_SCALE,
                'preview_position_y_blocks': GROUND / 16,
                'note': 'No rig, mesh conversion, animated wheels, seats or steering. Preview requires ItemDisplay transform scale 1/pack_scale.'}
    (output / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    # Deliberately no pack.mcmeta: this incomplete output is not an installable pack.
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path, help='Empty directory for non-installable development output')
    args = parser.parse_args()
    manifest = build(args.output, json.loads(MODEL.read_text()))
    print('INCOMPLETE:', sum(p['elements'] for p in manifest['cube_parts']), 'cuboids in', len(manifest['cube_parts']), 'models;', len(manifest['omitted_meshes']), 'meshes still missing')
