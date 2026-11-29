#!/usr/bin/env python3
"""Structural checks only: they do not validate Minecraft's rendering or UVs."""
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'assets' / 'experimental-10-display'

class CandidateTest(unittest.TestCase):
    def test_bones_and_elements(self):
        manifest = json.loads((ROOT / 'cl1000-cereale-manifest.json').read_text())
        parts = manifest['parts']
        self.assertEqual(10, len(parts))
        self.assertEqual(453, sum(p['element_count'] for p in parts))
        self.assertEqual({'body', 'header_assembly', 'reel', 'intake_auger',
                          'unloading_auger', 'wheel_fl', 'wheel_fr', 'wheel_rl',
                          'wheel_rr', 'seat_driver'}, {p['bone'] for p in parts})
        with zipfile.ZipFile(ROOT / 'cl1000-cereale-parts.zip') as pack:
            for part in parts:
                name = part['item_model'].split(':')[1]
                model = json.loads(pack.read(f'assets/vehicle/models/item/{name}.json'))
                self.assertEqual(part['element_count'], len(model['elements']))
                for element in model['elements']:
                    self.assertTrue(all(-16 <= v <= 32 for v in element['from'] + element['to']))
                    if 'rotation' in element:
                        r = element['rotation']
                        self.assertIn(r['axis'], 'xyz')
                        self.assertIn(r['angle'], [-45, -22.5, 0, 22.5, 45])
                        self.assertTrue(all(-16 <= v <= 32 for v in r['origin']))

if __name__ == '__main__':
    unittest.main()
