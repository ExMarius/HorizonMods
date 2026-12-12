import json
import math
import tempfile
import unittest
from pathlib import Path

try:
    import compile_e90_mesh as compiler
    import optimize_e90_wheels as optimizer
    from PIL import Image
except ModuleNotFoundError as e:
    if e.name != 'PIL': raise
    compiler = optimizer = None


@unittest.skipIf(compiler is None, 'Pillow is required for mesh baking')
class WheelOptimizationTest(unittest.TestCase):
    def test_choose_reproduces_tire_normals(self):
        for i in range(8):
            normal = optimizer.rx((0,0,1), 11.25 + 22.5*i)
            base, angle = optimizer.choose(normal)
            reconstructed = optimizer.rx((0,0,1) if base == 'z' else (0,1,0), optimizer.DISPLAY_ANGLE + angle)
            self.assertAlmostEqual(abs(sum(a*b for a,b in zip(normal, reconstructed))), 1)
            self.assertIn(angle, optimizer.LEGAL)

    def test_all_four_wheels_batch_into_two_models(self):
        data = json.loads(compiler.MODEL.read_text())
        with tempfile.TemporaryDirectory() as temp:
            before, after = Path(temp)/'before', Path(temp)/'after'
            initial = compiler.compile_meshes(before, data, flatten_discs=True, flatten_spokes=True, flatten_trim=True)
            result = optimizer.optimize(before, after)
            self.assertEqual(len(initial['parts']), 182)
            self.assertEqual(len(result['parts']), 154)
            self.assertEqual(sum(p['elements'] for p in initial['parts']), sum(p['elements'] for p in result['parts']))
            for name in ('Roată -1 -17', 'Roată -1 17', 'Roată 1 -17', 'Roată 1 17'):
                parts=[p for p in result['parts'] if p['category']==name]
                self.assertEqual(len(parts), 2)
                self.assertEqual(sum('display_x_degrees' in p for p in parts), 1)
            for texture in (after/'assets/horizonvehicles/textures/item').glob('e90_wheel_optimized*.png'):
                self.assertIsNotNone(Image.open(texture).getchannel('A').getbbox())
            self.assertFalse((after/'pack.mcmeta').exists())


if __name__ == '__main__': unittest.main()
