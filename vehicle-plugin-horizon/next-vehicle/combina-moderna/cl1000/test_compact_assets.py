#!/usr/bin/env python3
"""Offline structural checks for the tracked CL1000 wheel asset export."""
import json
import math
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class CompactWheelAssets(unittest.TestCase):
    def test_wheels_have_one_display_and_unchanged_cube_counts(self):
        manifest = json.loads((ROOT / 'assets/cl1000-cereale-manifest.json').read_text())
        self.assertEqual(81, len(manifest['parts']))
        self.assertEqual(453, sum(p['element_count'] for p in manifest['parts']))
        with zipfile.ZipFile(ROOT / 'assets/cl1000-cereale-parts.zip') as z:
            self.assertIsNone(z.testzip())
            for bone in ('wheel_fl','wheel_fr','wheel_rl','wheel_rr'):
                parts = [p for p in manifest['parts'] if p['bone'] == bone]
                self.assertEqual(1, len(parts), bone)
                part = parts[0]
                self.assertEqual([0, 0, 0], part['rotation_degrees_xyz'])
                self.assertEqual(17, part['element_count'])
                item = part['item_model'].split(':')[1]
                model = json.loads(z.read('assets/vehicle/models/item/' + item + '.json'))
                self.assertEqual(17, len(model['elements']))
                angles = []
                for element in model['elements']:
                    rotation = element.get('rotation')
                    if rotation is not None:
                        self.assertEqual([8,8,8], rotation['origin'])
                        self.assertEqual('x', rotation['axis'])
                        self.assertFalse(rotation['rescale'])
                        angles.append(rotation['angle'])
                self.assertEqual({-45, -22.5, 22.5, 45}, set(angles))

    def test_lod_adds_only_proxy_and_preserves_every_near_asset(self):
        manifest = json.loads((ROOT / 'assets/cl1000-cereale-manifest.json').read_text())
        self.assertEqual('vehicle:combina_cereale_9999', manifest['far_lod_item'])
        with zipfile.ZipFile(ROOT / 'assets/cl1000-cereale-parts.zip') as current, \
             zipfile.ZipFile(ROOT / 'assets/backup-81/cl1000-cereale-parts.zip') as backup:
            for name in backup.namelist():
                self.assertEqual(backup.read(name), current.read(name), name)
            extra = set(current.namelist()) - set(backup.namelist())
            self.assertEqual({'assets/vehicle/models/item/combina_cereale_9999.json',
                'assets/vehicle/items/combina_cereale_9999.json',
                'assets/vehicle/textures/item/combina/cereale/t2.png'}, extra)
            model=json.loads(current.read('assets/vehicle/models/item/combina_cereale_9999.json'))
            self.assertGreater(len(model['elements']), 10)
            self.assertLessEqual(len(model['elements']), 500)
            for e in model['elements']:
                self.assertNotIn('rotation',e)
                self.assertTrue(all(-16 <= v <= 32 for v in e['from']+e['to']))
                self.assertTrue(all(a < b for a,b in zip(e['from'],e['to'])))

    def test_item_yaw_conjugates_native_x_rotation(self):
        # Rx(angle) Y180 v == Y180 Rx(-angle) v; all animation and
        # world transforms are to the left, so the identity holds in turns too.
        def yaw(v): return (-v[0], v[1], -v[2])
        def xrot(v, degrees):
            c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
            return (v[0], c*v[1] - s*v[2], s*v[1] + c*v[2])
        for angle in (-45,-22.5,0,22.5,45):
            for vector in ((1,2,3),(-4,5,-6)):
                expected = xrot(yaw(vector), angle)
                actual = yaw(xrot(vector, -angle))
                for a, b in zip(expected, actual): self.assertAlmostEqual(a, b)

if __name__ == '__main__': unittest.main()
