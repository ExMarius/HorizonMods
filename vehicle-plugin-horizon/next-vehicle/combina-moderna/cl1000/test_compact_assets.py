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
        self.assertEqual(14, len(manifest['parts']))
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

    def test_candidate_retains_cubes_and_valid_native_angles(self):
        manifest = json.loads((ROOT / 'assets/cl1000-cereale-manifest.json').read_text())
        backup = json.loads((ROOT / 'assets/backup-81/cl1000-cereale-manifest.json').read_text())
        self.assertEqual(81, len(backup['parts']))
        self.assertEqual(453, sum(p['element_count'] for p in backup['parts']))
        counts = {bone: sum(p['element_count'] for p in manifest['parts'] if p['bone']==bone)
                  for bone in {p['bone'] for p in backup['parts']}}
        self.assertEqual(counts, {bone: sum(p['element_count'] for p in backup['parts'] if p['bone']==bone)
                                  for bone in counts})
        with zipfile.ZipFile(ROOT / 'assets/cl1000-cereale-parts.zip') as candidate, \
             zipfile.ZipFile(ROOT / 'assets/backup-81/cl1000-cereale-parts.zip') as original:
            for part in manifest['parts']:
                name = part['item_model'].split(':')[1]
                path = 'assets/vehicle/models/item/' + name + '.json'
                model = json.loads(candidate.read(path))
                self.assertEqual(part['element_count'], len(model['elements']))
                for e in model['elements']:
                    self.assertTrue(all(-16 <= value <= 32 for value in e['from'] + e['to']))
                    self.assertTrue(all(a < b for a,b in zip(e['from'],e['to'])))
                    r = e.get('rotation')
                    if r:
                        self.assertIn(r['axis'], ('x','y','z'))
                        self.assertIn(r['angle'], (-45,-22.5,22.5,45))
                        self.assertEqual([8,8,8], r['origin'])
                        self.assertFalse(r['rescale'])
                if part['bone'].startswith('wheel_') or name in {
                    'combina_cereale_0000','combina_cereale_0001',
                    'combina_cereale_0003','combina_cereale_0004','combina_cereale_0064'}:
                    self.assertEqual(original.read(path), candidate.read(path), name)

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
