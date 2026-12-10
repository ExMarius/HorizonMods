import hashlib,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
class MergeTests(unittest.TestCase):
 def test_additive_verified_merge_and_collision_rejection(self):
  with tempfile.TemporaryDirectory() as tmp:
   t=Path(tmp);parts=t/'parts.zip';manifest=t/'manifest.json';base=t/'base.zip';merged=t/'merged.zip'
   subprocess.run([sys.executable,str(P/'build_candidate.py'),'--output',str(parts),'--manifest',str(manifest)],check=True,stdout=subprocess.DEVNULL)
   with zipfile.ZipFile(base,'w') as z:
    z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':46,'description':'test'}}));z.writestr('assets/vehicle/items/semanatoare_sup_0000.json','old seeder');z.writestr('assets/vehicle/items/combina_cereale_0000.json','combine')
   sha=hashlib.sha256(base.read_bytes()).hexdigest();cmd=[sys.executable,str(P/'merge_candidate.py'),str(base),str(parts),str(merged),'--base-sha256',sha]
   subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
   with zipfile.ZipFile(base) as a,zipfile.ZipFile(merged) as b:
    for name in a.namelist():self.assertEqual(a.read(name),b.read(name))
   collided=t/'collision.zip'
   with zipfile.ZipFile(collided,'w') as z:
    z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':46}}));z.writestr('assets/vehicle/items/semanatoare_realista_cadru_si_buncar.json','duplicate')
   bad=t/'bad.zip';cmd=[sys.executable,str(P/'merge_candidate.py'),str(collided),str(parts),str(bad),'--base-sha256',hashlib.sha256(collided.read_bytes()).hexdigest()]
   self.assertNotEqual(subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode,0);self.assertFalse(bad.exists())
if __name__=='__main__':unittest.main()
