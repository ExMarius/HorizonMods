import hashlib
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('backrests',Path(__file__).resolve().parents[1]/'deploy/falix_update_e90_backrests.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class API:
 def __init__(self):
  self.jar=b'jar';self.cfg=b'original';self.props={'resource-pack':m.URL,'resource-pack-sha1':m.PACK,'resource-pack-id':'old','require-resource-pack':'true'};self.writes=[];self.fail=False
 def status(self):return 'running'
 def download(self,p):return self.jar if p=='/plugins/'+m.f.NAME else self.cfg
 def upload(self,d,n,b):self.writes.append(d+'/'+n);self.cfg=b
 def api(self,path,data=None,method=None):
  if path=='/properties' and method=='PUT':
   if self.fail:self.fail=False;raise ValueError('simulated failure')
   self.props.update(data['properties']);return
  if path=='/properties':return [{'key':k,'value':v} for k,v in self.props.items()]
  raise AssertionError('unexpected API '+path)
class Tests(unittest.TestCase):
 def execute(self,api):
  with patch.object(m.m,'validate_pack'),patch.object(m.old.backup,'backup') as backup,patch.object(m.old.installer,'replace_pack',return_value=b'new'):
   m.deploy(api,b'old',b'new','https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-123/HorizonOffRoader-1.21.4.zip','123')
   backup.assert_called_once()
 def test_only_config_changes(self):
  api=API();self.execute(api);self.assertEqual(api.writes,[m.old.CONFIG]);self.assertEqual(api.jar,b'jar');self.assertEqual(api.props['resource-pack-sha1'],hashlib.sha1(b'new').hexdigest())
 def test_failed_update_rolls_back(self):
  api=API();before=api.props.copy();api.fail=True
  with self.assertRaises(ValueError):self.execute(api)
  self.assertEqual(api.cfg,b'original');self.assertEqual(api.props,before);self.assertNotIn('/plugins/'+m.f.NAME,api.writes)
if __name__=='__main__':unittest.main()
