#!/usr/bin/env python3
"""Structure only, not client rendering, UV, or animation validation."""
import json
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
if __name__ == '__main__': unittest.main()
