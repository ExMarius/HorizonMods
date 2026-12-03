#!/usr/bin/env python3
"""Install matching experimental SUP seeder plugin and pack; user restarts server.

No stop/restart or full backup. Current JAR and pack must match the last known
installation; an in-memory rollback is attempted if any update fails.
"""
import hashlib
import importlib.util
import io
import json
import re
import sys
import urllib.parse
import uuid
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location('horizon', Path(__file__).with_name('falix_install_horizon.py'))
i = importlib.util.module_from_spec(spec)
spec.loader.exec_module(i)
f = i.f
EXPECTED_JAR = '3a0df2bd03c2c18840346af8562abfc9c2c053b28a587a032b217e3f039fa4e5'
EXPECTED_BASE_SHA1 = '845aa32645b460abfd1ef1a60d9f1a1459fbbf7c'
EXPECTED_URL = 'https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-46488055640/HorizonOffRoader-1.21.4.zip'
EXPECTED_PACK_SHA1 = EXPECTED_BASE_SHA1
CONFIG_DIR = '/plugins/MrCrayfishVehiclePlugin'
CONFIG = CONFIG_DIR + '/config.yml'
KEYS = ('resource-pack', 'resource-pack-sha1', 'resource-pack-id', 'require-resource-pack')


def normalize(key, value):
    return value.replace('\\', '') if key == 'resource-pack' else value


def main():
    if len(sys.argv) != 5:
        raise ValueError('Expected JAR, old pack, new pack, published URL')
    jar = f.verify_jar(Path(sys.argv[1])); base = Path(sys.argv[2]).read_bytes()
    pack = Path(sys.argv[3]).read_bytes(); url = sys.argv[4]
    if hashlib.sha1(base).hexdigest() != EXPECTED_BASE_SHA1:
        raise ValueError('Base pack differs from expected release; no update')
    if not re.fullmatch(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-offroader-[0-9]+/HorizonOffRoader-1\.21\.4\.zip', url):
        raise ValueError('Invalid candidate URL')
    with zipfile.ZipFile(io.BytesIO(pack)) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Invalid candidate pack')
        if json.loads(z.read('pack.mcmeta'))['pack']['pack_format'] != 46:
            raise ValueError('Wrong pack format')
        if 'assets/vehicle/items/semanatoare_realista_cadru_si_buncar.json' not in z.namelist():
            raise ValueError('Missing realistic SUP part')
        with zipfile.ZipFile(io.BytesIO(base)) as old:
            if old.testzip() or len(old.namelist()) != len(set(old.namelist())):
                raise ValueError('Invalid base pack')
            for name in old.namelist():
                if name not in z.namelist() or old.read(name) != z.read(name):
                    raise ValueError('Existing resource changed: ' + name)
    api = f.Falix(f.login()); state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning; no update')
    versions = api.api('/files?' + urllib.parse.urlencode({'directory':'/versions','limit':100}))
    if not any(entry.get('name') == '1.21.4' for entry in versions if isinstance(entry, dict)):
        raise ValueError('Server version 1.21.4 not confirmed; no update')
    oldjar, oldconfig, oldprops = api.download('/plugins/' + f.NAME), api.download(CONFIG), i.properties(api)
    oldsha = EXPECTED_PACK_SHA1
    if f.sha(oldjar) != EXPECTED_JAR:
        raise ValueError('Installed plugin differs from known version; no update')
    if any(k not in oldprops for k in KEYS) or oldprops['resource-pack-sha1'].lower() != oldsha or normalize('resource-pack', oldprops['resource-pack']) != EXPECTED_URL:
        raise ValueError('Installed pack settings differ from expected baseline; no update')
    i.OLD_PACK = oldsha; i.OLD_CONFIG_SUFFIX = EXPECTED_URL
    newsha = hashlib.sha1(pack).hexdigest()
    newconfig = i.replace_pack(oldconfig, url, newsha)
    newprops = {'resource-pack':url, 'resource-pack-sha1':newsha,
                'resource-pack-id':str(uuid.uuid5(uuid.NAMESPACE_URL,url)), 'require-resource-pack':'true'}
    if api.download('/plugins/' + f.NAME) != oldjar or api.download(CONFIG) != oldconfig or any(i.properties(api).get(k) != oldprops[k] for k in KEYS):
        raise ValueError('Server files changed during preparation; no update')
    try:
        api.upload(CONFIG_DIR, 'config.yml', newconfig)
        if api.download(CONFIG) != newconfig: raise ValueError('Config upload mismatch')
        api.api('/properties', {'properties':newprops}, 'PUT')
        now = i.properties(api)
        if any(normalize(k, now.get(k,'')) != normalize(k,v) for k,v in newprops.items()):
            raise ValueError('Pack properties mismatch')
        api.upload('/plugins', f.NAME, jar)
        if f.sha(api.download('/plugins/' + f.NAME)) != f.sha(jar):
            raise ValueError('JAR upload mismatch')
    except BaseException:
        try:
            api.upload('/plugins', f.NAME, oldjar)
            api.upload(CONFIG_DIR, 'config.yml', oldconfig)
            api.api('/properties', {'properties':{k:normalize(k,oldprops[k]) for k in KEYS}}, 'PUT')
            now=i.properties(api)
            if f.sha(api.download('/plugins/' + f.NAME)) != f.sha(oldjar) or api.download(CONFIG) != oldconfig or any(normalize(k,now.get(k,'')) != normalize(k,oldprops[k]) for k in KEYS):
                raise ValueError('Rollback not verified')
            f.notice('Rollback','Previous plugin, config and pack settings restored')
        except BaseException:
            print('::error::Rollback could not be verified; do not restart until server files are inspected', flush=True)
        raise
    f.notice('Installed','Realistic five-display SUP seeder JAR SHA-256 '+f.sha(jar)+'; pack SHA-1 '+newsha+'; user restart required')

if __name__ == '__main__': main()
