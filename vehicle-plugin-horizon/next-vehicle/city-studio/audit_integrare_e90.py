#!/usr/bin/env python3
"""Non-destructive inventory before E90 -> vanilla/Paper conversion.

This is an audit, not a converter or installer. Minecraft item models cannot
consume Blockbench free-format meshes directly. Never omit them silently.
"""
import collections
import json
import math
from pathlib import Path

MODEL = Path(__file__).with_name('horizon_bmw_e90_studiu.bbmodel')


def face_normal(vertices, scale):
    origin = vertices[0]
    for a, b in zip(vertices[1:], vertices[2:]):
        u = [(a[i] - origin[i]) * scale[i] for i in range(3)]
        v = [(b[i] - origin[i]) * scale[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        length = math.sqrt(sum(t*t for t in n))
        if length > 1e-8:
            n = [t/length for t in n]
            for value in n:
                if abs(value) > 1e-5:
                    if value < 0: n = [-t for t in n]
                    break
            return tuple(round(t, 4) for t in n)
    return None


def audit(path=MODEL):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    elements = {e['uuid']: e for e in data['elements']}
    groups = {g['uuid']: g['name'] for g in data['groups']}
    referenced = []
    result = []
    for entry in data['outliner']:
        children = entry.get('children', [])
        if not all(isinstance(c, str) and c in elements for c in children):
            raise ValueError('Nested or missing elements require explicit handling')
        referenced.extend(children)
        parts = [elements[c] for c in children]
        types = collections.Counter(e['type'] for e in parts)
        name = groups[entry['uuid']]
        # Wheels are round in the preview; the body uses nonuniform scaling.
        scale = (1.14, 1.42, 1.42) if name.startswith('Roată ') else (1.14, (17.75*1.454+5*1.14-5*1.42)/17.75, 79.56/53.30)
        normals = set()
        degenerate = 0
        for element in parts:
            if element['type'] != 'mesh': continue
            for face in element.get('faces', {}).values():
                normal = face_normal([element['vertices'][v] for v in face['vertices']], scale)
                if normal is None: degenerate += 1
                else: normals.add(normal)
        result.append({'group': name, 'elements': len(parts),
                       'cubes': types['cube'], 'meshes': types['mesh'],
                       'mesh_faces': sum(len(e.get('faces', {})) for e in parts if e['type'] == 'mesh'),
                       'mesh_normal_directions': len(normals), 'degenerate_faces': degenerate})
    if len(referenced) != len(set(referenced)) or set(referenced) != set(elements):
        raise ValueError('Elements are duplicated or omitted from the outliner')
    if any(e['type'] not in ('cube', 'mesh') for e in elements.values()):
        raise ValueError('Unsupported element type')
    return {'status': 'audit only; not playable', 'total': len(elements), 'groups': result,
            'warning': 'Preview transforms and wheel radius must be carried into conversion explicitly.'}


if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
