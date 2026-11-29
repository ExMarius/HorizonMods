#!/usr/bin/env python3
"""Fingerprint the post-pivot local geometry, face UVs and render types by bone.

Checks source preservation through export batching; not a Minecraft renderer.
"""
import hashlib, itertools, json, math, sys, zipfile
from collections import defaultdict
from pathlib import Path


def rotate(v, axis, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    x, y, z = v
    if axis == 'x': return (x, c*y-s*z, s*y+c*z)
    if axis == 'y': return (c*x+s*z, y, -s*x+c*z)
    if axis == 'z': return (c*x-s*y, s*x+c*y, z)
    raise ValueError('unknown rotation axis')


def fingerprints(pack, manifest):
    data = json.loads(Path(manifest).read_text())
    bones = {b['name']: b for b in data['bones']}
    by_bone = defaultdict(list)
    texture_hashes = {}
    with zipfile.ZipFile(pack) as z:
        for path in sorted(z.namelist()):
            if path.startswith('assets/vehicle/textures/item/combina/') and path.endswith('.png'):
                texture_hashes[path] = hashlib.sha256(z.read(path)).hexdigest()
        for part in data['parts']:
            name = part['item_model'].split(':', 1)[1]
            model = json.loads(z.read('assets/vehicle/models/item/' + name + '.json'))
            for element in model['elements']:
                rotation = element.get('rotation')
                if rotation and (rotation.get('origin') != [8,8,8] or rotation.get('rescale', False)):
                    raise ValueError('Unsupported element pivot or rescaling')
                corners = []
                for point in itertools.product(*zip(element['from'], element['to'])):
                    v = tuple(p-8 for p in point)
                    if rotation: v = rotate(v, rotation['axis'], rotation['angle'])
                    v = (-v[0], v[1], -v[2]) # fixed ITEM_YAW
                    for axis, angle in zip(('x','y','z'), part['rotation_degrees_xyz']):
                        v = rotate(v, axis, angle)
                    corners.append([round(x, 4) + 0.0 for x in v])
                record = {'corners':corners, 'faces':element['faces'], 'textures':model['textures'],
                          'render_type':model.get('render_type'), 'pivot':bones[part['bone']]['origin']}
                by_bone[part['bone']].append(json.dumps(record, sort_keys=True, separators=(',',':')))
    result = {k: hashlib.sha256('\n'.join(sorted(v)).encode()).hexdigest() for k,v in sorted(by_bone.items())}
    result['textures'] = texture_hashes
    return result

if __name__ == '__main__':
    print(json.dumps(fingerprints(sys.argv[1],sys.argv[2]),indent=2,sort_keys=True))
