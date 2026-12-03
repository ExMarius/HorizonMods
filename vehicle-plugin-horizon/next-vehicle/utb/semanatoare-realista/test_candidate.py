import json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
class CandidateTests(unittest.TestCase):
 def test_five_displays_composite_models_and_metadata(self):
  with tempfile.TemporaryDirectory() as temp:
   pack=Path(temp)/'candidate.zip';manifest=Path(temp)/'manifest.json'
   cmd=[sys.executable,str(P/'build_candidate.py'),'--output',str(pack),'--manifest',str(manifest)]
   subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
   data=json.loads(manifest.read_text());self.assertEqual(data['variant'],'semanatoare_realista');self.assertEqual(len(data['parts']),5)
   self.assertEqual(sum(p['element_count'] for p in data['parts']),1981)
   self.assertEqual({p['bone'] for p in data['parts']},{'cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin'})
   with zipfile.ZipFile(pack) as z:
    names=set(z.namelist());self.assertEqual(len(names),len(z.namelist()));self.assertIsNone(z.testzip())
    for p in data['parts']:
     name=p['item_model'].split(':')[1];self.assertTrue(name.startswith('semanatoare_realista_'))
     definition=json.loads(z.read('assets/vehicle/items/'+name+'.json'))['model'];self.assertEqual(definition['type'],'minecraft:composite');count=0
     for child in definition['models']:
      self.assertEqual(child['type'],'minecraft:model');model=json.loads(z.read('assets/vehicle/models/'+child['model'].split(':')[1]+'.json'))
      self.assertLessEqual(len(model['elements']),256);count+=len(model['elements'])
      for target in model['textures'].values():
       self.assertIn('assets/vehicle/textures/'+target.split(':')[1]+'.png',names)
     self.assertEqual(count,p['element_count'])
   subprocess.run([sys.executable,str(P/'generate_metadata.py'),'--check'],check=True,stdout=subprocess.DEVNULL)
   self.assertNotEqual(subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode,0)
if __name__=='__main__':unittest.main()
