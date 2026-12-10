import hashlib
import importlib.util
import io
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('interior',Path(__file__).resolve().parents[1]/'deploy/falix_update_e90_interior.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def archive(files):
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as z:
  for k,v in files.items():z.writestr(k,v)
 return out.getvalue()
class GuardTest(unittest.TestCase):
 def test_only_e90_resources_may_change(self):
  name='assets/horizonvehicles/models/item/e90_experimental_cubes_00.json'
  before=archive({'pack.mcmeta':b'old',name:b'old'})
  with patch.object(m,'OLD_PACK',hashlib.sha1(before).hexdigest()):
   self.assertEqual(m.validate_pack(before,archive({'pack.mcmeta':b'old',name:b'new'})),[name])
   with self.assertRaises(ValueError):m.validate_pack(before,archive({'pack.mcmeta':b'changed',name:b'new'}))
   with self.assertRaises(ValueError):m.validate_pack(before,archive({'pack.mcmeta':b'old',name:b'old'}))
if __name__=='__main__':unittest.main()
