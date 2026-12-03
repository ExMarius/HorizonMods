import json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
class CandidateTest(unittest.TestCase):
 def test_unique_names_and_complete_references(self):
  with tempfile.TemporaryDirectory() as td:
   pack=Path(td)/'candidate.zip';manifest=Path(td)/'manifest.json'
   cmd=[sys.executable,str(P/'build_candidate.py'),'--output',str(pack),'--manifest',str(manifest)]
   subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
   m=json.loads(manifest.read_text()); self.assertEqual('semanatoare_sup',m['variant']);self.assertEqual(291,sum(x['element_count'] for x in m['parts']))
   self.assertEqual({'cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin'}, {x['bone'] for x in m['parts']})
   with zipfile.ZipFile(pack) as z:
    names=z.namelist();self.assertEqual(len(names),len(set(names)));self.assertIsNone(z.testzip())
    for part in m['parts']:
     ident=part['item_model'].split(':')[1];self.assertTrue(ident.startswith('semanatoare_sup_'))
     definition=json.loads(z.read('assets/vehicle/items/'+ident+'.json'));self.assertEqual('vehicle:item/'+ident,definition['model']['model'])
     model=json.loads(z.read('assets/vehicle/models/item/'+ident+'.json'))
     for target in model['textures'].values():
      self.assertTrue(target.startswith('vehicle:item/semanatoare_sup/'))
      self.assertIn('assets/vehicle/textures/'+target.split(':',1)[1]+'.png',names)
     self.assertEqual(part['element_count'],len(model['elements']))
   # Prevent accidental replacement of an existing pack.
   self.assertNotEqual(0,subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode)
if __name__=='__main__':unittest.main()
