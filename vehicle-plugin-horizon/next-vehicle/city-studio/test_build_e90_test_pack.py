import hashlib
import io
import json
import unittest
import zipfile

try:
    import build_e90_test_pack as p
except ModuleNotFoundError as e:
    if e.name != 'PIL': raise
    p = None


def make_zip(entries):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        for name, content in entries.items(): z.writestr(name, content)
    return out.getvalue()


@unittest.skipIf(p is None, 'Pillow required')
class TestPack(unittest.TestCase):
    def test_additive_and_hash_guarded(self):
        original={'pack.mcmeta':json.dumps({'pack':{'pack_format':46,'description':'old'}}).encode(),
                  'assets/vehicle/models/item/sports_car_body.json':b'old car',
                  'assets/daciapolice/models/item/body.json':b'police'}
        raw=make_zip(original); sha=hashlib.sha1(raw).hexdigest()
        with self.assertRaises(ValueError): p.merge(raw, '0'*40)
        result,info,count=p.merge(raw,sha)
        self.assertGreater(count,69)
        self.assertEqual(info['status'],'INCOMPLETE - NOT INSTALLABLE')
        with zipfile.ZipFile(io.BytesIO(result)) as z:
            self.assertIsNone(z.testzip())
            for name,contents in original.items(): self.assertEqual(z.read(name),contents)
            self.assertIn('assets/horizonvehicles/models/item/e90_experimental_cubes_00.json',z.namelist())
            self.assertIn('assets/horizonvehicles/items/e90_experimental_wheel_curved_00.json',z.namelist())
        with self.assertRaises(ValueError): p.merge(result,hashlib.sha1(result).hexdigest())


if __name__ == '__main__': unittest.main()
