import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

try:
    import build_e90_candidate as builder
except ModuleNotFoundError as e:
    if e.name != 'PIL': raise
    builder = None

HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location('e90_groups_generator', HERE/'integrare-candidat/generate_groups.py')
generator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


@unittest.skipIf(builder is None, 'Pillow required')
class RigCandidateTest(unittest.TestCase):
    def test_group_basis_and_regeneration(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest=builder.build(Path(tmp)/'model')
            generated=generator.generate(manifest)
            self.assertEqual(generated, (HERE/'integrare-candidat/E90CandidateGroups.java').read_text())
            plugin = HERE.parents[1] / 'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render'
            self.assertEqual(generated, (plugin/'E90CandidateGroups.java').read_text())
            rig=(plugin/'LandVehicleRig.java').read_text()
            self.assertIn('new E90CandidateRig(location, vehicleId, all)',rig)
            self.assertIn('e90Rig.hideWheels()',rig)
            self.assertIn('e90Rig.showWheels()',rig)
            self.assertEqual(generated.count('new Group('), len(manifest['cube_parts']) + len(manifest['mesh_parts']))
            for p in manifest['mesh_parts']:
                if 'u' not in p: continue
                u,v,n=p['u'],p['v'],p['normal']
                for vec in (u,v,n):self.assertAlmostEqual(dot(vec,vec),1,places=6)
                self.assertAlmostEqual(dot(u,v),0,places=6)
                self.assertAlmostEqual(dot(u,n),0,places=6)
                self.assertAlmostEqual(dot(v,n),0,places=6)
                self.assertAlmostEqual(dot(cross(u,v),n),1,places=6)


if __name__ == '__main__': unittest.main()
