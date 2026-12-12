import json
import tempfile
import unittest
from pathlib import Path

try:
    import build_e90_candidate as c
except ModuleNotFoundError as e:
    if e.name != 'PIL': raise
    c = None


@unittest.skipIf(c is None, 'Pillow is required')
class CandidateTest(unittest.TestCase):
    def test_isolated_combined_candidate_is_not_installable(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'candidate'
            info = c.build(output)
            self.assertEqual(info['vehicle_id_candidate'], 'horizon_bmw_e90')
            self.assertTrue(info['sports_car_unchanged'])
            self.assertEqual(len(info['cube_parts']), 3)
            self.assertEqual(len(info['mesh_parts']), 154)
            self.assertEqual(len(info['layout']['seats']), 5)
            self.assertEqual(len(info['layout']['wheels']), 4)
            self.assertFalse((output/'pack.mcmeta').exists())
            for part in info['cube_parts'] + info['mesh_parts']:
                name=part['item_model'].split(':')[1]
                model=output/'assets/horizonvehicles/models/item'/f'{name}.json'
                item=output/'assets/horizonvehicles/items'/f'{name}.json'
                self.assertTrue(model.is_file(),name)
                self.assertTrue(item.is_file(),name)
                for texture in json.loads(model.read_text())['textures'].values():
                    self.assertTrue((output/'assets/horizonvehicles/textures'/f"{texture.split(':')[1]}.png").exists(),texture)
            with self.assertRaises(ValueError): c.build(output)


if __name__ == '__main__': unittest.main()
