import json
import tempfile
import unittest
from pathlib import Path

try:
    import compile_e90_mesh as c
except ModuleNotFoundError as e:
    if e.name != 'PIL': raise
    c = None


@unittest.skipIf(c is None, 'Pillow is required for mesh baking')
class MeshCompilerTest(unittest.TestCase):
    def test_meshes_are_enumerated_but_output_is_not_installable(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / 'candidate'
            result = c.compile_meshes(out, json.loads(c.MODEL.read_text()))
            self.assertEqual(result['source_faces'], 1088)
            self.assertGreater(result['triangles'], 925)
            self.assertGreater(len(result['parts']), 1)
            self.assertFalse((out / 'pack.mcmeta').exists())
            self.assertEqual({p['category'] for p in result['parts']}, {'body', 'Roată -1 -17', 'Roată -1 17', 'Roată 1 -17', 'Roată 1 17'})
            self.assertTrue(all(-16 <= x <= 32 for path in (out / 'assets/horizonvehicles/models/item').glob('*.json') for e in json.loads(path.read_text())['elements'] for k in ('from', 'to') for x in e[k]))
            self.assertIn('INCOMPLETE', result['status'])

    def test_optional_simplifications_are_counted_and_reduce_batches(self):
        with tempfile.TemporaryDirectory() as temp:
            data = json.loads(c.MODEL.read_text())
            original = c.compile_meshes(Path(temp) / 'original', data)
            optimized = c.compile_meshes(Path(temp) / 'optimized', data, flatten_discs=True, flatten_spokes=True)
            self.assertEqual(original['flattened_disc_edge_faces'], 0)
            self.assertEqual(original['flattened_spoke_edge_faces'], 0)
            self.assertEqual(optimized['flattened_disc_edge_faces'], 32)
            self.assertEqual(optimized['flattened_spoke_edge_faces'], 160)
            self.assertEqual(original['source_faces'], optimized['source_faces'])
            self.assertLess(len(optimized['parts']), len(original['parts']))
            self.assertEqual(original['triangles'] - optimized['triangles'], 384)
            trim = c.compile_meshes(Path(temp) / 'trim', data, flatten_discs=True, flatten_spokes=True, flatten_trim=True)
            self.assertEqual(trim['flattened_trim_edge_faces'], 0)
            self.assertEqual(len(trim['parts']), len(optimized['parts']))
            self.assertEqual(trim['source_faces'], original['source_faces'])


if __name__ == '__main__': unittest.main()
