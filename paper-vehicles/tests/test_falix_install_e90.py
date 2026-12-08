import hashlib
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

DEPLOY=Path(__file__).resolve().parents[1]/'deploy/falix_install_e90.py'
spec=importlib.util.spec_from_file_location('install_e90_test', DEPLOY)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class FakeAPI:
    def __init__(self,oldsha):
        self.oldjar=b'old-jar'
        self.files={'/plugins/'+m.f.NAME:self.oldjar,
                    m.CONFIG:('resource-pack:\n  url: "'+m.OLD_URL+'"\n  sha1: "'+oldsha+'"\n').encode()}
        self.props={'resource-pack':m.OLD_URL,'resource-pack-sha1':oldsha,'resource-pack-id':'old','require-resource-pack':'true'}
        self.power_calls=[];self.fail_jar=False
    def status(self):return 'running'
    def download(self,p):return self.files[p]
    def upload(self,d,n,content):
        if d=='/plugins' and content==b'new-jar' and self.fail_jar:
            self.fail_jar=False;raise ValueError('upload failed')
        self.files[d+'/'+n]=content
    def api(self,path,data=None,method=None):
        if path.startswith('/files?'):return [{'name':'1.21.4'}]
        if path=='/properties' and method=='PUT':self.props.update(data['properties']);return None
        if path=='/properties':return [{'key':k,'value':v} for k,v in self.props.items()]
        if path=='/power':self.power_calls.append(data);raise AssertionError('must not control server power')
        raise AssertionError(path)


class E90InstallTest(unittest.TestCase):
    def setUp(self):
        self.base=b'old-pack'; self.pack=b'new-pack'
        self.oldsha=hashlib.sha1(self.base).hexdigest();self.api=FakeAPI(self.oldsha)
        self.expectedjar=hashlib.sha256(self.api.oldjar).hexdigest()
        self.url='https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-123/HorizonOffRoader-1.21.4.zip'
    def execute(self):
        with patch.object(m,'OLD_JAR',self.expectedjar),patch.object(m,'OLD_PACK',self.oldsha),patch.object(m.backup,'backup') as backup:
            m.deploy(self.api,b'new-jar',self.base,self.pack,self.url,'123')
            backup.assert_called_once()
    def test_install_without_power(self):
        self.execute()
        self.assertEqual(self.api.files['/plugins/'+m.f.NAME],b'new-jar')
        self.assertEqual(self.api.props['resource-pack'],self.url)
        self.assertEqual(self.api.props['resource-pack-sha1'],hashlib.sha1(self.pack).hexdigest())
        self.assertEqual(self.api.power_calls,[])
    def test_failed_jar_rolls_back(self):
        oldconfig=self.api.files[m.CONFIG];oldprops=self.api.props.copy();self.api.fail_jar=True
        with self.assertRaises(ValueError):self.execute()
        self.assertEqual(self.api.files['/plugins/'+m.f.NAME],self.api.oldjar)
        self.assertEqual(self.api.files[m.CONFIG],oldconfig)
        self.assertEqual(self.api.props,oldprops)
        self.assertEqual(self.api.power_calls,[])
    def test_unexpected_jar_aborts_before_changes(self):
        self.api.files['/plugins/'+m.f.NAME]=b'unexpected'
        with self.assertRaises(ValueError):self.execute()
        self.assertEqual(self.api.props['resource-pack'],m.OLD_URL)
        self.assertEqual(self.api.power_calls,[])

if __name__=='__main__':unittest.main()
