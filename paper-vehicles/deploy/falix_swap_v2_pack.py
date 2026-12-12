#!/usr/bin/env python3
"""Swap the live server to the merged Horizon+BetterModel pack, with rollback.

Phase B2 of the vehicles-v2 deployment. Backs up the two plugin pack
configurations and the raw server.properties, switches them to the merged
pack, verifies, then restarts the server and checks the console. On any
failure after changes start, everything is rolled back and verified.

Updates (all three move together to the same URL, so clients get ONE pack):
  * /plugins/MrCrayfishVehiclePlugin/config.yml  (resource-pack url/sha1)
  * /plugins/HorizonVehiclesV2/config.yml        (resource-pack url/sha1)
  * server.properties via the /properties API     (url/sha1/id, require=true)

Usage: falix_swap_v2_pack.py <merged_pack.zip> <published_pack_url>
"""
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path

KEYS = ('resource-pack', 'resource-pack-sha1', 'resource-pack-id', 'require-resource-pack')
MCRAFISH = '/plugins/MrCrayfishVehiclePlugin/config.yml'
V2_CONFIG = '/plugins/HorizonVehiclesV2/config.yml'
URL_RE = re.compile(r'https://github\.com/ExMarius/HorizonMods/releases/download/[A-Za-z0-9._-]+/Horizon(OffRoader|V2)-1\.21\.4\.zip')
NEW_URL_RE = re.compile(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-v2-[0-9]+/HorizonV2-1\.21\.4\.zip')
ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


auto = load('falix_auto_update_mod', 'falix_auto_update.py')
f = auto
mtool = load('merge_resource_packs', 'merge_resource_packs.py')


def properties(api):
    entries = api.api('/properties')
    return {e['key']: str(e.get('value', '')) for e in entries if isinstance(e, dict) and 'key' in e}


def normalized(key, value):
    return value.replace('\\', '') if key == 'resource-pack' else value


def replace_pack_section(config_bytes, url, sha1, label):
    """Replace url/sha1 inside the top-level `resource-pack:` YAML section."""
    if '\n' in url or not URL_RE.fullmatch(url):
        raise ValueError('unexpected pack URL for ' + label)
    if not re.fullmatch(r'[0-9a-f]{40}', sha1):
        raise ValueError('invalid pack hash for ' + label)
    text = config_bytes.decode('utf-8')
    section = re.search(r'(?ms)^resource-pack:[^\n]*\n((?:[ \t]+[^\n]*\n|\s*\n|\s*\#.*\n)*)', text)
    if not section:
        raise ValueError('missing resource-pack section in ' + label)
    body = section.group(1)
    for key, value in [('url', url), ('sha1', sha1)]:
        pattern = r'(?m)^  ' + key + r':[^\n]*$'
        found = re.findall(pattern, body)
        if len(found) != 1:
            raise ValueError('ambiguous resource-pack %s in %s' % (key, label))
        body = re.sub(pattern, '  ' + key + ': ' + json.dumps(value), body, count=1)
    return (text[:section.start(1)] + body + text[section.end(1):]).encode()


def validate_merged(path):
    data = Path(path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip():
            raise ValueError('merged pack failed zip integrity check')
        names = z.namelist()
        if not any(n.startswith(('bettermodel_modern/', 'bettermodel_legacy/',
                                 'assets/bettermodel/', 'assets/bm_models/')) for n in names):
            raise ValueError('merged pack lacks BetterModel assets')
        if not any(n.startswith('assets/horizonv2/') for n in names):
            raise ValueError('merged pack lacks horizonv2 assets (display fallback)')
        meta = json.loads(z.read('pack.mcmeta'))
        if not isinstance(meta['pack']['pack_format'], int):
            raise ValueError('merged pack pack_format is not an integer')
    return data


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'HorizonMods-CI'})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read(f.MAX_FILE + 1)
    if len(data) > f.MAX_FILE:
        raise ValueError('Pack exceeds safety limit')
    return data


def assert_superset(live_bytes, merged_bytes):
    """Every user-pack asset the client gets today must survive the swap unchanged.

    Add-on-owned refresh roots (our vehicles-v2 and BetterModel namespaces,
    see merge_resource_packs.ADDON_REFRESH_ROOTS) may intentionally change on
    a re-deploy — those entries in the live pack are our own previous deploy's
    artifacts. Everything else, in particular the user's Horizon pack, must be
    byte-for-byte identical; a single difference aborts the swap before any
    server file is touched.
    """
    with zipfile.ZipFile(io.BytesIO(live_bytes)) as zl, zipfile.ZipFile(io.BytesIO(merged_bytes)) as zm:
        merged_entries = {i.filename: zm.read(i.filename) for i in zm.infolist()}
        missing, changed, refreshed = [], [], []
        for info in zl.infolist():
            if info.filename == 'pack.mcmeta':
                continue  # intentionally preserved from the live pack
            data = zl.read(info.filename)
            other = merged_entries.get(info.filename)
            if other is None:
                missing.append(info.filename)
            elif other != data:
                if info.filename.startswith(mtool.ADDON_REFRESH_ROOTS):
                    refreshed.append(info.filename)
                else:
                    changed.append(info.filename)
    if refreshed:
        f.notice('Superset', 'Add-on-owned entries refreshed by this deploy (live pack had our previous bytes): %s' % ', '.join(sorted(refreshed)))
    if missing or changed:
        raise ValueError('Merged pack loses live assets; missing=%s changed=%s' % (missing[:5], changed[:5]))


def backup(api, path, run):
    data = api.download(path)
    name = 'mcv-v2-%s-%s' % (run, Path(path).name)
    api.upload('/', name, data)
    if f.sha(api.download('/' + name)) != f.sha(data):
        raise ValueError('backup verification failed for ' + path)
    f.notice('Backup', 'Backed up and verified: ' + path + ' -> /' + name)
    return data


def wait_running(api, timeout=360):
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(5)
        if api.status() == 'running':
            return True
    return False


def console_lines(api, lines=150):
    obj = api.api('/console/log?lines=%d' % lines)
    raw = obj.get('lines', []) if isinstance(obj, dict) else []
    return [ANSI.sub('', x) for x in raw if isinstance(x, str)]


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: falix_swap_v2_pack.py <merged_pack.zip> <published_pack_url>')
    merged_path, pack_url = sys.argv[1:3]
    if not NEW_URL_RE.fullmatch(pack_url):
        raise SystemExit('unexpected published pack URL: ' + pack_url)
    run = os.environ.get('GITHUB_RUN_ID', '0')
    if not run.isdecimal():
        raise SystemExit('Invalid run id')
    merged = validate_merged(merged_path)
    digest = hashlib.sha1(merged).hexdigest()

    api = f.Falix(f.login())
    state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning; no changes made')
    versions = api.api('/files?' + urllib.parse.urlencode({'directory': '/versions', 'limit': 100}))
    if not any(x.get('name') == '1.21.4' for x in versions if isinstance(x, dict)):
        raise ValueError('Server version 1.21.4 not confirmed')

    props = properties(api)
    if any(k not in props for k in KEYS):
        raise ValueError('Server is missing resource pack settings; refusing to change them')
    old_url = normalized('resource-pack', props['resource-pack'])
    old_sha1 = props['resource-pack-sha1'].lower()
    if not URL_RE.fullmatch(old_url):
        raise ValueError('Server serves an unexpected pack URL; refusing: ' + old_url)
    if props.get('require-resource-pack', '').lower() != 'true':
        raise ValueError('Resource pack is not required by the server')
    live = fetch(old_url)
    if hashlib.sha1(live).hexdigest() != old_sha1:
        raise ValueError('Live pack does not match the checksum in server properties')
    assert_superset(live, merged)

    old_mc = api.download(MCRAFISH)
    old_v2 = api.download(V2_CONFIG)
    new_mc = replace_pack_section(old_mc, pack_url, digest, 'MrCrayfishVehiclePlugin/config.yml')
    new_v2 = replace_pack_section(old_v2, pack_url, digest, 'HorizonVehiclesV2/config.yml')
    newprops = {'resource-pack': pack_url, 'resource-pack-sha1': digest,
                'resource-pack-id': str(uuid.uuid5(uuid.NAMESPACE_URL, pack_url)),
                'require-resource-pack': 'true'}

    backup(api, MCRAFISH, run)
    backup(api, V2_CONFIG, run)
    old_props_file = backup(api, '/server.properties', run)

    # Re-check nothing moved during backup.
    current = properties(api)
    if any(normalized(k, current.get(k, '')) != normalized(k, props[k]) for k in KEYS):
        raise ValueError('Pack settings changed during backup; no changes made')
    if api.download(MCRAFISH) != old_mc or api.download(V2_CONFIG) != old_v2:
        raise ValueError('Config files changed during backup; no changes made')

    changes = False
    try:
        changes = True
        api.upload('/plugins/MrCrayfishVehiclePlugin', 'config.yml', new_mc)
        if api.download(MCRAFISH) != new_mc:
            raise ValueError('MrCrayfishVehiclePlugin config verification failed')
        api.upload('/plugins/HorizonVehiclesV2', 'config.yml', new_v2)
        if api.download(V2_CONFIG) != new_v2:
            raise ValueError('HorizonVehiclesV2 config verification failed')
        api.api('/properties', {'properties': newprops}, 'PUT')
        current = properties(api)
        if any(normalized(k, current.get(k, '')) != normalized(k, v) for k, v in newprops.items()):
            raise ValueError('server.properties verification failed')
    except BaseException:
        if changes:
            try:
                api.upload('/plugins/MrCrayfishVehiclePlugin', 'config.yml', old_mc)
                api.upload('/plugins/HorizonVehiclesV2', 'config.yml', old_v2)
                api.api('/properties', {'properties': {k: normalized(k, props[k]) for k in KEYS}}, 'PUT')
                if api.download(MCRAFISH) != old_mc or api.download(V2_CONFIG) != old_v2 or \
                        any(normalized(k, properties(api).get(k, '')) != normalized(k, props[k]) for k in KEYS):
                    raise ValueError('rollback verification failed')
                f.notice('Rollback', 'Plugin configs and server.properties restored and verified')
            except BaseException:
                print('::error::Rollback could not be verified; do not restart until server files are checked manually', flush=True)
        raise
    f.notice('Installed', 'Pack settings switched to %s (SHA-1 %s)' % (pack_url, digest))

    if state in ('offline', 'sleeping'):
        f.notice('Restart', 'Server not running; the merged pack applies at the next start')
        return
    try:
        api.api('/power', {'signal': 'restart'}, 'POST')
        f.notice('Restart', 'Restart accepted; waiting for state transition')
    except SystemExit as exc:
        f.notice('Restart', '::warning::Falix blocked the restart (likely panel verification required): %s. '
                             'Pack settings ARE ALREADY APPLIED AND VERIFIED; restart the server in the Falix '
                             'panel so players receive the merged pack at login.' % exc)
        return
    if not wait_running(api):
        f.notice('Restart', '::warning::Server did not reach running state; check the Falix panel. '
                             'Pack settings ARE ALREADY APPLIED AND VERIFIED.')
        return
    # Console check: the v2 plugin must have enabled and the merged pack must be live.
    deadline = time.time() + 150
    while time.time() < deadline:
        text = '\n'.join(console_lines(api))
        severe = [l for l in text.splitlines() if 'SEVERE' in l]
        if 'HorizonVehiclesV2 enabled' in text and not severe:
            f.notice('Boot', 'Boot verified: HorizonVehiclesV2 enabled, no SEVERE lines')
            return
        time.sleep(5)
    for line in console_lines(api):
        if re.search(r'SEVERE|ERROR|Enabling|Disabling|HorizonVehiclesV2|BetterModel', line, re.IGNORECASE):
            print('::error title=console::' + line[:300], flush=True)
    raise ValueError('Boot verification failed after pack swap; pack settings are LEFT AT THE MERGED PACK - check the console, do not roll back blindly')


if __name__ == '__main__':
    main()
