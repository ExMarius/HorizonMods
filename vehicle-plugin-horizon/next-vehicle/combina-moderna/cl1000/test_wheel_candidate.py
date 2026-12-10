#!/usr/bin/env python3
"""Offline tests for rebuilt CL1000 wheels; not a Minecraft visual test."""
import io
import json
import math
import unittest
import zipfile
from pathlib import Path
from PIL import Image
from build_wheel_candidate import SOURCE, TARGET, MANIFEST, WHEELS, build


class WheelsTest(unittest.TestCase):
    def test_rebuild_is_reproducible(self):
        manifest_before = MANIFEST.read_bytes()
        with zipfile.ZipFile(TARGET) as archive:
            before = {name: archive.read(name) for name in archive.namelist()}
        build()
        self.assertEqual(manifest_before, MANIFEST.read_bytes())
        with zipfile.ZipFile(TARGET) as archive:
            self.assertEqual(set(before), set(archive.namelist()))
            for name, data in before.items():
                if any(name.endswith(f'/t{i}.png') for i in (6, 7, 8, 9)):
                    a = Image.open(io.BytesIO(data)).convert('RGBA')
                    b = Image.open(io.BytesIO(archive.read(name))).convert('RGBA')
                    self.assertEqual(a.size, b.size)
                    self.assertEqual(a.tobytes(), b.tobytes())
                else:
                    self.assertEqual(data, archive.read(name), name)

    def test_only_four_wheels_and_new_textures_change(self):
        with zipfile.ZipFile(SOURCE) as old, zipfile.ZipFile(TARGET) as new:
            changed = {f'assets/vehicle/models/item/combina_cereale_{n}{suffix}.json'
                       for n in WHEELS for suffix in ('', '_paint_base', '_paint_overlay')}
            for name in old.namelist():
                if name not in changed:
                    self.assertEqual(old.read(name), new.read(name), name)
            self.assertEqual(set(new.namelist()) - set(old.namelist()), {
                f'assets/vehicle/textures/item/combina/cereale/t{i}.png' for i in (6, 7, 8, 9)})
            for i in (6, 7):
                im = Image.open(io.BytesIO(new.read(f'assets/vehicle/textures/item/combina/cereale/t{i}.png'))).convert('RGBA')
                self.assertTrue(all(a == 255 and max(r, g, b) < 80 for r, g, b, a in im.getdata()))
            for i in (8, 9):
                image = Image.open(io.BytesIO(new.read(f'assets/vehicle/textures/item/combina/cereale/t{i}.png'))).convert('RGBA')
                self.assertEqual(0, image.getpixel((0, 0))[3])
                self.assertEqual(255, image.getpixel((32, 32))[3])
            for n in WHEELS:
                prefix = f'assets/vehicle/models/item/combina_cereale_{n}'
                source = json.loads(old.read(prefix + '.json'))
                model = json.loads(new.read(prefix + '.json'))
                base = json.loads(new.read(prefix + '_paint_base.json'))
                overlay = json.loads(new.read(prefix + '_paint_overlay.json'))
                self.assertEqual(model['display'], source['display'])
                self.assertEqual(len(model['elements']), 19)
                self.assertEqual(len(base['elements']), 19)
                self.assertEqual(len(overlay['elements']), 1)
                self.assertEqual(model['elements'][1:], base['elements'][1:])
                self.assertEqual(model['elements'][0]['from'], overlay['elements'][0]['from'])
                self.assertEqual(model['elements'][0]['to'], overlay['elements'][0]['to'])
                original = source['elements'][1]
                radius = 8 - original['from'][2]
                width = original['to'][0] - original['from'][0]
                for segment in model['elements'][3:]:
                    self.assertAlmostEqual(width, segment['to'][0] - segment['from'][0])
                    self.assertEqual(5, len(segment['faces']))
                    self.assertFalse(any('tintindex' in face for face in segment['faces'].values()))
                    self.assertTrue(all(-16 <= v <= 32 for v in segment['from'] + segment['to']))
                    if 'rotation' in segment:
                        self.assertIn(segment['rotation']['angle'], (-45, -22.5, 22.5, 45))
                web_x_min, web_x_max = model['elements'][1]['from'][0], model['elements'][1]['to'][0]
                rim = model['elements'][2]
                self.assertEqual(len(rim['faces']), 1)
                self.assertEqual(rim['from'][0], rim['to'][0])
                outward = 'west' if n in ('0074', '0084') else 'east'
                self.assertIn(outward, rim['faces'])
                self.assertTrue(rim['from'][0] < web_x_min if outward == 'west' else rim['from'][0] > web_x_max)
                # The internal web meets the radial tiles at every angle,
                # including the full interval from the hub to the sidewall.
                web = model['elements'][1]
                self.assertEqual(set(web['faces']), {'east', 'west'})
                self.assertLessEqual(abs(web['from'][0] - (8 - width / 2)), .00601)
                self.assertLessEqual(abs(web['to'][0] - (8 + width / 2)), .00601)
                self.assertFalse(any('tintindex' in f for f in rim['faces'].values()))
                self.assertLess(web['from'][0], model['elements'][0]['to'][0])
                self.assertGreater(web['to'][0], model['elements'][0]['from'][0])
                for radial in (.0, .25, .5, .60, .62, .65, .68, .72, .82, .97):
                    for i in range(720):
                        angle = 2 * math.pi * i / 720
                        y, z = radial * radius * math.cos(angle), radial * radius * math.sin(angle)
                        covered = web['from'][1] <= y + 8 <= web['to'][1] and web['from'][2] <= z + 8 <= web['to'][2]
                        for segment in model['elements'][3:]:
                            if covered:
                                break
                            turn = math.radians(segment.get('rotation', {}).get('angle', 0))
                            yy = math.cos(turn) * y + math.sin(turn) * z + 8
                            zz = -math.sin(turn) * y + math.cos(turn) * z + 8
                            covered = segment['from'][1] - 1e-8 <= yy <= segment['to'][1] + 1e-8 and segment['from'][2] - 1e-8 <= zz <= segment['to'][2] + 1e-8
                        self.assertTrue(covered, (n, radial, i))
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(len(manifest['parts']), 22)
        self.assertEqual(sum(p['element_count'] for p in manifest['parts']), 461)
        self.assertTrue(all(p['element_count'] == 19 for p in manifest['parts'] if p['item_model'][-4:] in WHEELS))


if __name__ == '__main__':
    unittest.main()
