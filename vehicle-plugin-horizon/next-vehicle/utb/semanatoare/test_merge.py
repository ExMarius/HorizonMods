import hashlib,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
class MergeTest(unittest.TestCase):
 def test_pack_integrity_and_guards(self):
  with tempfile.TemporaryDirectory() as t:
   t=Path(t);base=t/'base.zip';parts=t/'parts.zip';manifest=t/'manifest.json';out=t/'out.zip'
   with zipfile.ZipFile(base,'w') as z:
    z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':46,'description':'test'}}));z.writestr('assets/vehicle/items/seeder.json',b'original')
   subprocess.run([sys.executable,str(P/'build_candidate.py'),'--output',str(parts),'--manifest',str(manifest)],check=True,stdout=subprocess.DEVNULL)
   h=hashlib.sha256(base.read_bytes()).hexdigest();cmd=[sys.executable,str(P/'merge_candidate.py'),str(base),str(parts),str(manifest),str(out),'--base-sha256']
   self.assertNotEqual(0,subprocess.run(cmd+['0'*64],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode);self.assertFalse(out.exists())
   subprocess.run(cmd+[h],check=True,stdout=subprocess.DEVNULL)
   with zipfile.ZipFile(out) as z:self.assertEqual(b'original',z.read('assets/vehicle/items/seeder.json'));self.assertIsNone(z.testzip());self.assertIn('assets/vehicle/items/semanatoare_sup_0000.json',z.namelist())
   self.assertNotEqual(0,subprocess.run(cmd+[h],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode)
   collision=t/'collision.zip'
   with zipfile.ZipFile(collision,'w') as z:z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':46}}));z.writestr('assets/vehicle/items/semanatoare_sup_0000.json','{}')
   new=t/'collision-out.zip';bad=[sys.executable,str(P/'merge_candidate.py'),str(collision),str(parts),str(manifest),str(new),'--base-sha256',hashlib.sha256(collision.read_bytes()).hexdigest()]
   self.assertNotEqual(0,subprocess.run(bad,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode);self.assertFalse(new.exists())
if __name__=='__main__':unittest.main()
