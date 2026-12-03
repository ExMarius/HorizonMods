#!/usr/bin/env python3
"""Structure only, not client rendering, UV, or animation validation."""
import json
import itertools
import math
import unittest
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent / 'assets' / 'experimental-exact-hybrid'
class HybridTest(unittest.TestCase):
    def test_hybrid_pack(self):
        manifest = json.loads((ROOT / 'cl1000-cereale-manifest.json').read_text())
        report = json.loads((ROOT / 'report.json').read_text())
        self.assertEqual(35, len(manifest['parts']))
        self.assertEqual(453, sum(part['element_count'] for part in manifest['parts']))
        self.assertEqual(35, report['display_count'])
        for bone in report['bones'].values():
            self.assertLess(bone['max_corner_error_blocks'], .0001)
        with zipfile.ZipFile(ROOT / 'cl1000-cereale-parts.zip') as z:
            self.assertIsNone(z.testzip())
            for part in manifest['parts']:
                name = part['item_model'].split(':')[1]
                model = json.loads(z.read(f'assets/vehicle/models/item/{name}.json'))
                self.assertEqual(part['element_count'], len(model['elements']))
                for e in model['elements']:
                    self.assertTrue(all(-16 <= v <= 32 for v in e['from'] + e['to']))
                    if 'rotation' in e:
                        r=e['rotation']
                        self.assertIn(r['axis'], ('x', 'y', 'z'))
                        self.assertIn(r['angle'], (-45, -22.5, 0, 22.5, 45))
                        self.assertTrue(all(-16 <= v <= 32 for v in r['origin']))
    def test_merged_cube_corners_with_item_display_yaw(self):
        # Model the client's item-display Y180 as well as the rig's Y180.
        # This is a coordinate regression test, not a Minecraft renderer.
        assets = ROOT.parent
        original = json.loads((assets / 'backup-81/cl1000-cereale-manifest.json').read_text())
        hybrid = json.loads((ROOT / 'cl1000-cereale-manifest.json').read_text())
        live_names = {p['item_model'] for p in hybrid['parts']}
        yaw = lambda v: (-v[0], v[1], -v[2])
        def rotate(v, axis, degrees):
            x, y, z = v; c = math.cos(math.radians(degrees)); s = math.sin(math.radians(degrees))
            if axis == 'x': return (x, c*y-s*z, s*y+c*z)
            if axis == 'y': return (c*x+s*z, y, -s*x+c*z)
            return (c*x-s*y, s*x+c*y, z)
        def part_rotate(v, angles):
            for axis, angle in zip('xyz', angles): v = rotate(v, axis, angle)
            return v
        checked = 0
        with zipfile.ZipFile(assets / 'backup-81/cl1000-cereale-parts.zip') as old, zipfile.ZipFile(ROOT / 'cl1000-cereale-parts.zip') as new:
            for bone in ('body','header_assembly','reel','unloading_auger','seat_driver'):
                parts = [p for p in original['parts'] if p['bone'] == bone]
                base = next(p for p in parts if p['rotation_degrees_xyz'] == [0,0,0])
                def model(pack, part):
                    return json.loads(pack.read('assets/vehicle/models/item/' + part['item_model'].split(':')[1] + '.json'))
                merged = model(new, base)['elements']; index = 0
                for part in parts:
                    if part is not base and part['item_model'] in live_names:
                        self.assertEqual(model(old, part), model(new, part))
                        continue
                    for e in model(old, part)['elements']:
                        actual = merged[index]; index += 1; checked += 1
                        def corners(element): return itertools.product(*zip(element['from'], element['to']))
                        before = [part_rotate(yaw(yaw(tuple(x-8 for x in v))), part['rotation_degrees_xyz']) for v in corners(e)]
                        after = []
                        for v in corners(actual):
                            rot = actual.get('rotation'); pivot = rot['origin'] if rot else [8,8,8]
                            local = tuple(v[i]-pivot[i] for i in range(3))
                            if rot: local = rotate(local, rot['axis'], rot['angle'])
                            point = tuple(pivot[i]-8+local[i] for i in range(3))
                            after.append(yaw(yaw(point)))
                        for pt in before:
                            error = min(math.dist(pt, candidate) for candidate in after)
                            self.assertLess(error, .000001, part['item_model'])
                self.assertEqual(index, len(merged))
        self.assertEqual(232, checked)

if __name__ == '__main__': unittest.main()
