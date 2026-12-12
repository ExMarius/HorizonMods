#!/usr/bin/env python3
"""Generate the isolated E90 rig descriptor from a conversion manifest."""
import json
import sys
from pathlib import Path

WHEELS = ('Roată -1 -17', 'Roată -1 17', 'Roată 1 -17', 'Roată 1 17')


def generate(manifest):
    if manifest['status'] != 'INCOMPLETE - NOT INSTALLABLE':
        raise ValueError('unexpected candidate format')
    lines = [
        'package com.mrcrayfish.vehicle.paper.render;', '',
        'import java.util.List;', '',
        '/** Generated candidate; no live registration or deployment. */',
        'final class E90CandidateGroups {',
        '    record Group(String model, int wheel, float ux, float uy, float uz,',
        '                 float vx, float vy, float vz, float nx, float ny, float nz) {}',
        '    static final List<Group> ALL = List.of('
    ]
    def fmt(n):
        n = float(n)
        if not -1.000001 <= n <= 1.000001: raise ValueError('invalid basis')
        return ('%.8f' % n)+'F'
    entries = []
    for part in manifest['cube_parts'] + manifest['mesh_parts']:
        name = part['item_model']
        if not name.startswith('horizonvehicles:'): raise ValueError('unexpected namespace')
        category = part.get('category', 'body')
        wheel = WHEELS.index(category) if category in WHEELS else -1
        if category != 'body' and wheel == -1: raise ValueError('unexpected part category')
        if 'display_x_degrees' in part:
            import math
            a=math.radians(part['display_x_degrees']); c=math.cos(a); s=math.sin(a)
            basis=((1,0,0),(0,c,s),(0,-s,c))
        else:
            basis=(part.get('u',[1,0,0]),part.get('v',[0,1,0]),part.get('normal',[0,0,1]))
        numbers = ', '.join(fmt(n) for v in basis for n in v)
        entries.append('        new Group("'+name.split(':',1)[1]+'", '+str(wheel)+', '+numbers+')')
    expected = len(manifest['cube_parts']) + len(manifest['mesh_parts'])
    if len(entries) != expected: raise ValueError('unexpected candidate group count')
    lines.append(',\n'.join(entries));lines += ['    );', '    private E90CandidateGroups() {}', '}', '']
    return '\n'.join(lines)

if __name__ == '__main__':
    if len(sys.argv)!=3: raise SystemExit('usage: generate_groups.py candidate-manifest.json output.java')
    Path(sys.argv[2]).write_text(generate(json.loads(Path(sys.argv[1]).read_text())), encoding='utf-8')
