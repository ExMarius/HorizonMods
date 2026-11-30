#!/usr/bin/env python3
"""Generate CL1000 rig metadata from the same manifest as the item-model pack.

Metadata only; this does not spawn entities or change/register a vehicle. The
manifest must come from build_parts.py for the approved CL1000 source.
"""
import argparse
import json
import math
import re
from pathlib import Path

BONES = {'body', 'header_assembly', 'reel', 'intake_auger', 'unloading_auger',
         'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr', 'seat_driver'}


def numbers(values):
    if len(values) != 3 or any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
        raise ValueError('Expected three finite coordinates')
    return ', '.join(f'{float(v):.8f}F' for v in values)


def generate(data):
    if data.get('format') != 1 or data.get('variant') != 'cereale' or data.get('axes') != 'front -Z, up +Y':
        raise ValueError('Unexpected manifest version, variant or coordinate axes')
    bones = data['bones']
    by_id = {b['uuid']: b for b in bones}
    if len(by_id) != len(bones) or {b['name'] for b in bones} != BONES or len(bones) != len(BONES):
        raise ValueError('Unexpected or duplicate bones')
    parents = {'body': None, 'reel': 'header_assembly', 'intake_auger': 'header_assembly'}
    parts = data['parts']
    lines = []
    for bone in bones:
        name, parent_id = bone['name'], bone['parent']
        expected = parents.get(name, 'body')
        actual = None if parent_id is None else by_id[parent_id]['name']
        if actual != expected or any(abs(float(x)) > 1e-7 for x in bone['rotation_degrees_xyz']):
            raise ValueError('Unexpected bone parent/rotation: ' + name)
        parent = 'null' if actual is None else '"' + actual + '"'
        lines.append(f'        new Bone("{name}", {parent}, {numbers(bone["origin"])}),')
    bone_lines = '\n'.join(lines)
    lines, seen = [], set()
    for part in parts:
        item = part['item_model']
        if not re.fullmatch(r'vehicle:combina_cereale_[0-9]{4}', item) or item in seen:
            raise ValueError('Invalid or duplicate item model: ' + item)
        seen.add(item)
        name = part['bone']
        if name not in BONES or part['bone_uuid'] not in by_id or by_id[part['bone_uuid']]['name'] != name:
            raise ValueError('Part does not reference its bone')
        if part['pivot'] != by_id[part['bone_uuid']]['origin']:
            raise ValueError('Unexpected pivot: ' + item)
        scale = float(part['display_scale'])
        if not math.isfinite(scale) or abs(scale - 8.0) > 1e-7:
            raise ValueError('Unexpected item scale')
        lines.append(f'        new Part("{item.split(":",1)[1]}", "{name}", {numbers(part["rotation_degrees_xyz"])}),')
    if len(parts) not in (10, 22, 26, 29, 34, 35, 81) or sum(p['element_count'] for p in parts) != 453 or sum(p['element_count'] for p in parts if p['bone'] == 'reel') != 49 or any(sum(p['bone'] == name for p in parts) != 1 for name in ('wheel_fl','wheel_fr','wheel_rl','wheel_rr')):
        raise ValueError('Expected 10-, 22-, 26-, 29-, 34- or 35-part candidate or 81-part original with full cuboids')
    part_lines = '\n'.join(lines)
    return '''package com.mrcrayfish.vehicle.paper.render;

import java.util.List;

/** Generated CL1000 metadata; model units are 1/16 block, front is -Z.
 * Experimental pivots and grouping; not yet registered or verified in Minecraft.
 * Regenerate using cl1000/generate_paper_parts.py, not by editing this file.
 */
final class Cl1000Parts {
    private Cl1000Parts() {}
    static final float DISPLAY_SCALE = 8.0F;
    record Bone(String name, String parent, float x, float y, float z) {}
    record Part(String item, String bone, float rotationX, float rotationY, float rotationZ) {}
    static final List<Bone> BONES = List.of(
''' + bone_lines.rstrip(',') + '''
    );
    static final List<Part> PARTS = List.of(
''' + part_lines.rstrip(',') + '''
    );
}
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.manifest.resolve() == args.output.resolve():
        parser.error('Output must differ from manifest')
    result = generate(json.loads(args.manifest.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result)
    print('Generated display part metadata:', args.output)


if __name__ == '__main__':
    main()
