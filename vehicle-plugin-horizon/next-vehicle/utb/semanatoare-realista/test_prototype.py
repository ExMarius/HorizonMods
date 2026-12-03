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
   self.assertEqual(report['skipped'],{})
   self.assertIn('not client validated',report['warning'])
   data=json.loads(a.read_text())
   self.assertEqual(len(data['elements']),2405)
   self.assertEqual(len({e['uuid'] for e in data['elements']}),2405)
   self.assertEqual({g['name'] for g in data['groups']},{'cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin'})
   prior=a.read_bytes()
   self.assertNotEqual(subprocess.run(cmd+[str(a)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode,0)
   self.assertEqual(a.read_bytes(),prior)
 def test_low_display_retains_components_and_pivots(self):
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp)/'low.bbmodel'
   report=json.loads(subprocess.check_output(['node',str(P/'prototype_cuboids.cjs'),str(out),'--low-display'],text=True))
   self.assertEqual(report['mode'],'low-display');self.assertEqual(report['skipped'],{})
   model=json.loads(out.read_text());self.assertEqual(len(model['elements']),1981)
   names={e['name'] for e in model['elements']}
   for key in ('inel lateral','inel capat','limba cupla','brat cupla','tub flexibil','arc','disc brazdar'):
    self.assertIn(key,names)
   for bone in ('cadru_si_buncar','bara_articulata'):
    g=next(x for x in model['groups'] if x['name']==bone)
    members=next(x['children'] for x in model['outliner'] if x['uuid']==g['uuid'])
    self.assertTrue(all(e['rotation']==[0,0,0] for e in model['elements'] if e['uuid'] in set(members)))
if __name__=='__main__':unittest.main()
