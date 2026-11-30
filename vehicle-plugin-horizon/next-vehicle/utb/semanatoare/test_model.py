import json, subprocess, sys, unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class SeederModelTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  subprocess.run([sys.executable,str(P/'build_model.py')],check=True,stdout=subprocess.DEVNULL)
  cls.m=json.loads((P/'semanatoare-horizon.bbmodel').read_text())
 def test_group_members_and_unique_ids(self):
  es=self.m['elements']; ids=[x['uuid'] for x in es]
  self.assertEqual(len(ids),len(set(ids)))
  members=[e for g in self.m['outliner'] for e in g['children']]
  self.assertCountEqual(ids,members)
  self.assertEqual({'cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin'}, {g['name'] for g in self.m['groups']})
 def test_21_complete_rows(self):
  names={e['name'] for e in self.m['elements']}
  for i in range(21):
   for prefix in ('dozator','tub','brat_brazdar','brazdar','suport_dozator','arc'):
    self.assertIn(f'{prefix}_{i}',names)
 def test_preview_coupler_alignment(self):
  # Preview's UTB rear hitch pin uses the same 2x item geometry transform
  # and 180° orientation as tractor.js. This is not a game-physics test.
  tractor=json.loads((P.parent/'assets/utb_650_body.json').read_text())
  pin=next(e for e in tractor['elements'] if e.get('name')=='rear hitch coupler pin')
  pin_z=-2.8+(8-(pin['from'][2]+pin['to'][2])/2)*2/16
  pin_y=.5+((pin['from'][1]+pin['to'][1])/2-8)*2/16
  eye=next(e for e in self.m['elements'] if e['name']=='ochi_cuplare')
  eye_center=(eye['from'][2]+eye['to'][2])/32
  eye_y=(eye['from'][1]+eye['to'][1])/32
  self.assertAlmostEqual(eye_center,-22.6/16,places=6)
  self.assertAlmostEqual(eye_y,6.5/16,places=6)
  # Separate pivot is mounted on the chassis, not the wheels or body.
  drawbar=next(g for g in self.m['groups'] if g['name']=='bara_articulata')
  self.assertEqual([0,6.5,-4],drawbar['origin'])
  node=next(n for n in self.m['outliner'] if n['uuid']==drawbar['uuid'])
  self.assertIn(eye['uuid'],node['children'])
  self.assertLess(abs(eye_y-pin_y),.08)
 def test_cubes_textures_and_bounded_size(self):
  for e in self.m['elements']:
   self.assertTrue(all(a<b for a,b in zip(e['from'],e['to'])))
   self.assertEqual(6,len(e['faces']))
   self.assertTrue(all(0<=f['texture']<len(self.m['textures']) for f in e['faces'].values()))
  self.assertTrue(all(t['source'].startswith('data:image/png;base64,') for t in self.m['textures']))
if __name__=='__main__':unittest.main()
