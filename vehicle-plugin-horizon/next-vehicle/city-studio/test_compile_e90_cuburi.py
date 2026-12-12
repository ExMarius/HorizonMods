import json
import tempfile
import unittest
from pathlib import Path

import compile_e90_cuburi as c


class CubeCompilerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(c.MODEL.read_text())

    def test_all_cubes_are_grouped_and_meshes_reported(self):
        cubes, meshes, _ = c.compile_cubes(self.data)
        self.assertEqual(len(cubes), 344)
        self.assertEqual(len(meshes), 130)
        self.assertTrue(any(name.startswith('Anvelopă') for name in meshes))
        self.assertTrue(all(-16 <= x <= 32 for e in cubes for field in ('from', 'to') for x in e[field]))

    def test_incomplete_output_cannot_be_mistaken_for_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'candidate'
            info = c.build(output, self.data)
            self.assertEqual(len(info['cube_parts']), 1)
            self.assertEqual(sum(p["elements"] for p in info["cube_parts"]), 344)
            self.assertEqual(len(info['omitted_meshes']), 130)
            self.assertIn('INCOMPLETE', info['status'])
            self.assertFalse((output / 'pack.mcmeta').exists())
            self.assertEqual(len(list((output / 'assets/horizonvehicles/models/item').glob('*.json'))), 1)

    def test_rotations_are_not_silently_dropped(self):
        data = json.loads(json.dumps(self.data))
        next(e for e in data['elements'] if e['type'] == 'cube')['rotation'] = [0, 15, 0]
        with self.assertRaises(ValueError): c.compile_cubes(data)


if __name__ == '__main__': unittest.main()
