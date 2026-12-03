import json, subprocess, tempfile, unittest
from pathlib import Path
P=Path(__file__).resolve().parent

class PrototypeTests(unittest.TestCase):
 def test_conversion_is_deterministic_and_does_not_overwrite(self):
  with tempfile.TemporaryDirectory() as tmp:
   a,b=Path(tmp)/'a.bbmodel',Path(tmp)/'b.bbmodel'
   cmd=['node',str(P/'prototype_cuboids.cjs')]
   report=json.loads(subprocess.check_output(cmd+[str(a)],text=True))
   subprocess.run(cmd+[str(b)],check=True,stdout=subprocess.DEVNULL)
   self.assertEqual(a.read_bytes(),b.read_bytes())
   self.assertEqual(report['skipped'],{'textured':2})
   self.assertIn('not client validated',report['warning'])
   data=json.loads(a.read_text())
   self.assertEqual(len(data['elements']),2703)
   self.assertEqual(len({e['uuid'] for e in data['elements']}),2703)
   self.assertEqual({g['name'] for g in data['groups']},{'cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin'})
   prior=a.read_bytes()
   self.assertNotEqual(subprocess.run(cmd+[str(a)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode,0)
   self.assertEqual(a.read_bytes(),prior)
if __name__=='__main__':unittest.main()
