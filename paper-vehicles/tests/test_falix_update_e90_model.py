import hashlib
import importlib.util
import io
import re
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('model', Path(__file__).resolve().parents[1] / 'deploy/falix_update_e90_model.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
REPO = Path(__file__).resolve().parents[2]


def fake_jar():
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        z.writestr('plugin.yml', "api-version: '1.21.4'\n")
        z.writestr('com/mrcrayfish/vehicle/paper/render/E90CandidateGroups.class', b'\xca\xfe\xba\xbe\x00\x00\x00\x41')
        z.writestr('com/mrcrayfish/vehicle/paper/render/E90CandidateRig.class', b'\xca\xfe\xba\xbe\x00\x00\x00\x41')
    return out.getvalue()


def fake_pack(drop=None):
    source = Path(REPO / m.GROUPS).read_text()
    models = sorted(set(re.findall(r'new Group\("([a-z0-9_]+)"', source)))
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        z.writestr('pack.mcmeta', '{"pack":{"pack_format":46}}')
        for name in models:
            if name == drop:
                continue
            z.writestr('assets/horizonvehicles/items/' + name + '.json', '{}')
    return out.getvalue(), models


class API:
    def __init__(self):
        self.jar = b'old-jar'; self.cfg = b'original'
        self.props = {'resource-pack': m.URL, 'resource-pack-sha1': m.PACK, 'resource-pack-id': 'old', 'require-resource-pack': 'true'}
        self.writes = []; self.fail = False

    def status(self):
        return 'running'

    def download(self, p):
        if p == '/plugins/' + m.f.NAME: return self.jar
        if p == m.CONFIG: return self.cfg
        if p == '/versions': return [{'name': '1.21.4'}]
        raise AssertionError('unexpected download ' + p)

    def upload(self, d, n, b):
        self.writes.append(d + '/' + n)
        if d == '/plugins': self.jar = b
        else: self.cfg = b

    def api(self, path, data=None, method=None):
        if path.startswith('/files?'):
            return [{'name': '1.21.4'}]
        if path == '/properties' and method == 'PUT':
            if self.fail:
                self.fail = False; raise ValueError('simulated failure')
            self.props.update(data['properties']); return
        if path == '/properties':
            return [{'key': k, 'value': v} for k, v in self.props.items()]
        raise AssertionError('unexpected API ' + path)


class Tests(unittest.TestCase):
    URL = 'https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-123/HorizonOffRoader-1.21.4.zip'

    def execute(self, api, after):
        with patch.object(m.m, 'validate_pack'), patch.object(m.old.backup, 'backup') as backup, \
                patch.object(m.old.installer, 'replace_pack', return_value=b'new'):
            m.deploy(api, fake_jar(), b'old', after, self.URL, '123')
            backup.assert_called_once()

    def test_validate_jar_accepts_complete_pack(self):
        after, models = fake_pack()
        self.assertEqual(m.validate_jar(fake_jar(), after), len(models))

    def test_validate_jar_rejects_missing_rig_model(self):
        after, _ = fake_pack(drop='e90_experimental_mesh_000')
        with self.assertRaises(ValueError):
            m.validate_jar(fake_jar(), after)

    def test_installs_jar_and_config(self):
        after, _ = fake_pack()
        api = API(); self.execute(api, after)
        self.assertEqual(api.writes, [m.CONFIG_DIR + '/config.yml', '/plugins/' + m.f.NAME])
        self.assertEqual(api.props['resource-pack-sha1'], hashlib.sha1(after).hexdigest())

    def test_failed_update_rolls_back(self):
        after, _ = fake_pack()
        api = API(); before = api.props.copy(); api.fail = True
        with self.assertRaises(ValueError):
            self.execute(api, after)
        self.assertEqual(api.cfg, b'original'); self.assertEqual(api.props, before)
        self.assertEqual(api.jar, b'old-jar')


if __name__ == '__main__':
    unittest.main()
