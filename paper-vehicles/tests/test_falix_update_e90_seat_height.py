import hashlib
import importlib.util
import io
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

path=Path(__file__).resolve().parents[1]/'deploy/falix_update_e90_seat_height.py'
spec=importlib.util.spec_from_file_location('e90seat',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def jar(seat,other=b'preserved'):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        z.writestr(m.ALLOWED,seat)
        z.writestr('com/mrcrayfish/vehicle/paper/render/E90CandidateRig.class',b'rig')
        z.writestr('plugin.yml',other)
    return out.getvalue()


class FakeAPI:
    def __init__(self,old,sha):
        self.old=old;self.current=old;self.fail=False;self.calls=[]
        self.props={'resource-pack':m.PACK_URL,'resource-pack-sha1':sha,'resource-pack-id':'x','require-resource-pack':'true'}
    def status(self):return 'running'
    def download(self,path):return self.current
    def upload(self,d,n,data):
        self.calls.append(('upload',d,n))
        if self.fail and data!=self.old:self.fail=False;raise ValueError('failed')
        self.current=data
    def api(self,path,data=None,method=None):
        if path.startswith('/files?'):return [{'name':'1.21.4'}]
        if path=='/properties' and method is None:return [{'key':k,'value':v} for k,v in self.props.items()]
        raise AssertionError('Unexpected server operation: '+path)


class SeatInstallTest(unittest.TestCase):
    def test_guard_only_permits_spec_change(self):
        m.validate_jar_change(jar(b'old'),jar(b'new'))
        with self.assertRaises(ValueError):m.validate_jar_change(jar(b'old'),jar(b'new',b'different'))
        with self.assertRaises(ValueError):m.validate_jar_change(jar(b'old'),jar(b'old'))
    def test_install_and_rollback_never_touch_power_or_pack(self):
        old=jar(b'old');new=jar(b'new');pack=b'pack';sha=hashlib.sha1(pack).hexdigest()
        api=FakeAPI(old,sha);props=api.props.copy()
        with patch.object(m,'PACK_SHA1',sha),patch.object(m.snapshot,'backup') as backup:
            m.deploy(api,new,pack,'123');backup.assert_called_once()
        self.assertEqual(api.current,new);self.assertEqual(api.props,props)
        api=FakeAPI(old,sha);api.fail=True
        with patch.object(m,'PACK_SHA1',sha),patch.object(m.snapshot,'backup'):
            with self.assertRaises(ValueError):m.deploy(api,new,pack,'123')
        self.assertEqual(api.current,old);self.assertEqual(api.props,props)

if __name__=='__main__':unittest.main()
