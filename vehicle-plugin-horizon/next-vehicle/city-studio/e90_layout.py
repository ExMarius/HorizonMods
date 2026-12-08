#!/usr/bin/env python3
"""Extract provisional world-relative visual pivots from the E90 preview.

Not a Paper rig: seat points are cushion centres and do not include Minecraft
passenger-height corrections. Never use these directly as Java Seat positions.
"""
import json
from pathlib import Path
from compile_e90_cuburi import MODEL, WIDTH, HEIGHT, LENGTH, WHEEL_RADIUS, GROUND


def visual_point(p):
    return [p[0] * WIDTH / 16, (p[1] * HEIGHT + GROUND) / 16, p[2] * LENGTH / 16]


def layout(data):
    elems = {e['name']: e for e in data['elements']}
    labels = ('față dreapta', 'față stânga', 'spate dreapta', 'spate mijloc', 'spate stânga')
    seats = []
    for i, label in enumerate(labels):
        cushion = elems['Pernă ' + label]
        # These are geometric centres, not actual avatar attachment points.
        p = [(cushion['from'][0] + cushion['to'][0])/2, cushion['to'][1],
             (cushion['from'][2] + cushion['to'][2])/2]
        seats.append({'name': label, 'driver': i == 0, 'cushion_top': visual_point(p)})
    wheels = []
    for group in data['groups']:
        if group['name'].startswith('Roată '):
            p = group['origin']
            wheels.append({'name':group['name'], 'center':visual_point(p),
                           'radius_blocks':5 * WHEEL_RADIUS / 16,
                           'front':p[2] > 0})
    return {'status':'visual reference only - not Minecraft passenger coordinates',
            'axes':'+X driver left when facing +Z; +Y up; units blocks',
            'seats':seats, 'wheels':wheels,
            'wheel_bottom': .15 * WIDTH / 16,
            'body_ground_offset':GROUND / 16,
            'warning':'Not yet converted to Paper coordinate conventions; validate seats, wheel steering, collision and clearance in game.'}


if __name__ == '__main__':
    print(json.dumps(layout(json.loads(Path(MODEL).read_text())), ensure_ascii=False, indent=2))
