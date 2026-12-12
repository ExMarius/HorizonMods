#!/usr/bin/env python3
"""Install the refreshed E90 JAR and pack pair on the authorized server.

The E90 model was rebuilt from the verified Blockbench source (header strips
removed, pillar tops flush with the headliner, mirror raised, candidate
groups regenerated). This installs both files together: the plugin JAR and
the resource pack whose every rig-referenced model is validated to exist.
The backup is live best-effort; the script never stops or restarts the
server. The user restarts the Falix panel after installation to load it.
"""
import hashlib
import importlib.util
import io
import os
import re
import sys
import uuid
import zipfile
from pathlib import Path

GROUPS = str(Path(__file__).resolve().parents[2] / 'vehicle-plugin-horizon/paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/E90CandidateGroups.java')
PACK = '46f9373734dc774ed7f9f62eca1635bb21aaef09'
URL = 'https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-48195055543/HorizonOffRoader-1.21.4.zip'
CONFIG_DIR = '/plugins/MrCrayfishVehiclePlugin'
CONFIG = CONFIG_DIR + '/config.yml'

spec = importlib.util.spec_from_file_location('e90_interior', Path(__file__).with_name('falix_update_e90_interior.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
old = m.old          # falix_install_e90 module
f = old.f            # falix_auto_update module
KEYS = old.KEYS


def validate_jar(jar_bytes, pack_bytes):
    with zipfile.ZipFile(io.BytesIO(jar_bytes)) as z:
        names = z.namelist()
        for required in ('com/mrcrayfish/vehicle/paper/render/E90CandidateGroups.class',
                         'com/mrcrayfish/vehicle/paper/render/E90CandidateRig.class'):
            if required not in names:
                raise ValueError('E90 rig missing from candidate JAR: ' + required)
    # Every model the rig references must exist as an item model in the pack.
    source = Path(GROUPS).read_text()
    models = sorted(set(re.findall(r'new Group\("([a-z0-9_]+)"', source)))
    if not models:
        raise ValueError('No rig models found in ' + GROUPS)
    with zipfile.ZipFile(io.BytesIO(pack_bytes)) as z:
        pack_names = set(z.namelist())
    missing = [n for n in models if 'assets/horizonvehicles/items/' + n + '.json' not in pack_names]
    if missing:
        raise ValueError('Pack is missing rig models: ' + ', '.join(missing[:10]))
    return len(models)


def deploy(api, jar, before, after, url, run):
    if not run.isdecimal() or not re.fullmatch(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-offroader-[0-9]+/HorizonOffRoader-1\.21\.4\.zip', url):
        raise ValueError('Invalid release or run')
    m.OLD_PACK = PACK
    changed = m.validate_pack(before, after)
    state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning')
    versions = api.api('/files?' + __import__('urllib.parse', fromlist=['urlencode']).urlencode({'directory': '/versions', 'limit': 100}))
    if not any(x.get('name') == '1.21.4' for x in versions if isinstance(x, dict)):
        raise ValueError('Server version 1.21.4 not confirmed')
    config = api.download(CONFIG)
    current_jar = api.download('/plugins/' + f.NAME)
    props = old.installer.properties(api)
    if any(k not in props for k in KEYS) or props['resource-pack-sha1'].lower() != PACK or old.normalized('resource-pack', props['resource-pack']) != URL:
        raise ValueError('Installed pack differs from expected E90 baseline')
    count = validate_jar(jar, after)
    old.backup.EXPECTED_JAR = f.sha(current_jar)
    old.backup.EXPECTED_PACK = PACK
    old.backup.backup(api, before, 'pre-e90-model-' + state, run)
    if api.download('/plugins/' + f.NAME) != current_jar or api.download(CONFIG) != config or \
            any(old.normalized(k, old.installer.properties(api).get(k, '')) != old.normalized(k, props[k]) for k in KEYS):
        raise ValueError('Server changed during backup; no update')
    old.installer.OLD_PACK = PACK
    old.installer.OLD_CONFIG_SUFFIX = URL
    digest = hashlib.sha1(after).hexdigest()
    newconfig = old.installer.replace_pack(config, url, digest)
    newprops = {'resource-pack': url, 'resource-pack-sha1': digest,
                'resource-pack-id': str(uuid.uuid5(uuid.NAMESPACE_URL, url)),
                'require-resource-pack': 'true'}
    try:
        api.upload(CONFIG_DIR, 'config.yml', newconfig)
        if api.download(CONFIG) != newconfig:
            raise ValueError('Config verification failed')
        api.api('/properties', {'properties': newprops}, 'PUT')
        current = old.installer.properties(api)
        if any(old.normalized(k, current.get(k, '')) != old.normalized(k, v) for k, v in newprops.items()):
            raise ValueError('Pack settings verification failed')
        api.upload('/plugins', f.NAME, jar)
        if api.download('/plugins/' + f.NAME) != jar:
            raise ValueError('Plugin verification failed')
    except BaseException:
        try:
            api.upload('/plugins', f.NAME, current_jar)
            api.upload(CONFIG_DIR, 'config.yml', config)
            api.api('/properties', {'properties': {k: old.normalized(k, props[k]) for k in KEYS}}, 'PUT')
            current = old.installer.properties(api)
            if api.download('/plugins/' + f.NAME) != current_jar or api.download(CONFIG) != config or \
                    any(old.normalized(k, current.get(k, '')) != old.normalized(k, props[k]) for k in KEYS):
                raise ValueError('Rollback verification failed')
            f.notice('Rollback', 'Previous plugin and pack settings restored')
        except BaseException:
            print('::error::Rollback could not be verified; do not restart until server files are checked', flush=True)
        raise
    f.notice('Installed', f'E90 model refresh: {count} rig models validated against pack; '
                          f'{len(changed)} pack entries replaced/added; pack SHA-1 {digest}; '
                          'no server test or restart performed - user restarts')


def main():
    if len(sys.argv) != 5:
        raise ValueError('Expected new JAR, current pack, updated pack, published URL')
    jar = f.verify_jar(Path(sys.argv[1]))
    deploy(f.Falix(f.login()), jar, Path(sys.argv[2]).read_bytes(),
           Path(sys.argv[3]).read_bytes(), sys.argv[4], os.environ.get('GITHUB_RUN_ID', ''))


if __name__ == '__main__':
    main()
