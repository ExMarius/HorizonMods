"""Brigadeiro 1.8 — CC0 Kayquer hatchback imported as a playable street car.

Mirrors the Quaternius supercar checks, plus paint-variant resolution and
source-asset hygiene (CC0 credit, no wheel/shadow geometry in the OBJ).
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'content'
MODELS = ROOT / 'assets' / 'gokart' / 'models' / 'block'

class Brigadeiro(unittest.TestCase):
    def test_assets_recipe_lang_and_creative_tab(self):
        creative = json.loads((ROOT / 'data/gokart/horizon/creative_tab/vehicles.json').read_text())
        self.assertIn('gokart:brigadeiro', creative['items'])

        body = json.loads((MODELS / 'brigadeiro_body.json').read_text())
        self.assertEqual(body['loader'], 'neoforge:obj')
        self.assertTrue(body['flip_v'])
        self.assertEqual(body['model'], 'gokart:models/block/brigadeiro.obj')

        recipe = json.loads((ROOT / 'data/gokart/recipe/brigadeiro.json').read_text())
        self.assertEqual(recipe['result']['id'], 'gokart:brigadeiro')
        self.assertTrue((ROOT / 'assets/gokart/textures/item/brigadeiro.png').is_file())
        for lang in ('en_us', 'ro_ro'):
            translations = json.loads((ROOT / f'assets/gokart/lang/{lang}.json').read_text())
            self.assertIn('item.gokart.brigadeiro', translations)
            self.assertIn('gokart.vehicle.brigadeiro', translations)
        item = json.loads((ROOT / 'assets/gokart/items/brigadeiro.json').read_text())
        self.assertEqual(item['model']['model'], 'gokart:item/brigadeiro')

    def test_paint_variants_resolve_and_textures_exist(self):
        for i in range(16):
            with self.subTest(variant=i):
                model = json.loads((MODELS / f'brigadeiro_mesh_{i:02}.json').read_text())
                self.assertEqual(model['loader'], 'neoforge:obj')
                self.assertTrue(model['flip_v'])
                self.assertEqual(model['model'], 'gokart:models/block/brigadeiro.obj')
                self.assertEqual(model['textures']['body'],
                                 f'gokart:block/brigadeiro_body_{i:02}')
                for texture in model['textures'].values():
                    path = texture.removeprefix('gokart:')
                    self.assertTrue((ROOT / f'assets/gokart/textures/{path}.png').is_file(), texture)
        default = json.loads((MODELS / 'brigadeiro_body.json').read_text())
        self.assertEqual(default['textures']['body'], 'gokart:block/brigadeiro_body_00')

    def test_obj_has_real_uvs_no_wheels_and_known_materials(self):
        obj = (MODELS / 'brigadeiro.obj').read_text()
        faces = [l for l in obj.splitlines() if l.startswith('f ')]
        self.assertGreater(len(faces), 1800)
        self.assertTrue(all(re.match(r'^f \d+/\d+ \d+/\d+ \d+/\d+$', l) for l in faces))
        self.assertNotIn('Wheel', obj)
        self.assertNotIn('Shadow', obj)
        materials = {l.split()[1] for l in obj.splitlines() if l.startswith('usemtl ')}
        self.assertEqual(materials,
                         {'body', 'glass', 'housing', 'black', 'chrome', 'plate',
                          'headlights', 'taillights', 'headliner', 'seat'})
        mtl = (MODELS / 'brigadeiro.mtl').read_text()
        for slot in materials:
            self.assertIn(f'newmtl {slot}\nmap_Kd #{slot}\n', mtl)

    def test_cc0_credit_present(self):
        credit = (ROOT / 'assets/gokart/brigadeiro-credit.txt').read_text()
        self.assertIn('CC0', credit)
        self.assertIn('kayquer', credit.lower())

if __name__ == '__main__':
    unittest.main()
