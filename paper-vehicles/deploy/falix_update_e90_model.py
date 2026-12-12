#!/usr/bin/env python3
"""Install the refreshed E90 JAR and pack pair on the authorized server.

The E90 model was rebuilt from the verified Blockbench source (header strips
removed, pillar tops flush with the headliner, mirror raised, candidate
groups regenerated). This installs both files together: the plugin JAR and
the resource pack whose every rig-referenced model is validated to exist.

The currently served pack is verified dynamically: its URL and SHA-1 are
read from the live server properties and the bytes behind that URL must
hash to the advertised checksum before anything is changed. The backup is
live best-effort; the script never stops or restarts the server. The user
restarts the Falix panel after installation to load it.
"""
import hashlib
import importlib.util
import io
import os
import re
import sys
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path

GROUPS = str(Path(__file__).resolve().parents[2] / 'vehicle-plugin-horizon/paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/E90CandidateGroups.java')
CONFIG_DIR = '/plugins/MrCrayfishVehiclePlugin'
CONFIG = CONFIG_DIR + '/config.yml'
PACK_URL = re.compile(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-(offroader|e90-model)-[0-9]+/HorizonOffRoader-1\.21\.4\.zip')

spec = importlib.util.spec_from_file_location('e90_interior', Path(__file__).with_name('falix_update_e90_interior.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
old = m.old          # falix_install_e90 module
f = old.f            # falix_auto_update module
KEYS = old.KEYS


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'HorizonMods-CI'})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read(f.MAX_FILE + 1)
    if len(data) > f.MAX_FILE:
        raise ValueError('Pack exceeds safety limit')
    return data


def live_pack(api):
    props = old.installer.properties(api)
    if any(k not in props for k in KEYS):
        raise ValueError('Server is missing resource pack settings')
    url = old.normalized('resource-pack', props['resource-pack'])
    sha1 = props['resource-pack-sha1'].lower()
    if not PACK_URL.fullmatch(url):
        raise ValueError('Server does not serve the expected E90 release pack')
    if props.get('require-resource-pack', '').lower() != 'true':
        raise ValueError('Resource pack is not required by the server')
    data = fetch(url)
    if hashlib.sha1(data).hexdigest() != sha1:
        raise ValueError('Live pack does not match the checksum in server properties')
    return url, sha1, data, props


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


def deploy(api, jar, after, url, run):
    if not run.isdecimal() or not re.fullmatch(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-e90-model-[0-9]+/HorizonOffRoader-1\.21\.4\.zip', url):
        raise ValueError('Invalid release or run')
    state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning')
    versions = api.api('/files?' + urllib.parse.urlencode({'directory': '/versions', 'limit': 100}))
    if not any(x.get('name') == '1.21.4' for x in versions if isinstance(x, dict)):
        raise ValueError('Server version 1.21.4 not confirmed')
    config = api.download(CONFIG)
    current_jar = api.download('/plugins/' + f.NAME)
    live_url, live_sha1, before, props = live_pack(api)
    m.OLD_PACK = live_sha1
    changed = m.validate_pack(before, after)
    count = validate_jar(jar, after)
    old.backup.EXPECTED_JAR = f.sha(current_jar)
    old.backup.EXPECTED_PACK = live_sha1
    old.backup.backup(api, before, 'pre-e90-model-' + state, run)
    if api.download('/plugins/' + f.NAME) != current_jar or api.download(CONFIG) != config or \
            any(old.normalized(k, old.installer.properties(api).get(k, '')) != old.normalized(k, props[k]) for k in KEYS):
        raise ValueError('Server changed during backup; no update')
    old.installer.OLD_PACK = live_sha1
    old.installer.OLD_CONFIG_SUFFIX = live_url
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
    if len(sys.argv) != 4:
        raise ValueError('Expected new JAR, updated pack, published URL')
    jar = f.verify_jar(Path(sys.argv[1]))
    deploy(f.Falix(f.login()), jar, Path(sys.argv[2]).read_bytes(), sys.argv[3],
           os.environ.get('GITHUB_RUN_ID', ''))


if __name__ == '__main__':
    main()
