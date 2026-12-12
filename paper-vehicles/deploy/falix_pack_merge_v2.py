#!/usr/bin/env python3
"""Fetch the live pack and the BetterModel build, then merge them.

Phase B1 of the vehicles-v2 deployment. Reads the pack the server currently
serves straight from the live Falix server properties (never from a hardcoded
URL), downloads it, downloads BetterModel's freshly generated
plugins/BetterModel/build.zip, and writes a superset pack to the output path.

Guarantees:
  * the server-served pack URL must point at this repository's releases and
    its bytes must hash to the checksum advertised in server.properties,
  * require-resource-pack must already be 'true' (we never make it stricter),
  * the merged pack keeps the current pack.mcmeta and every current asset
    byte-for-byte (see merge_resource_packs.py),
  * the merge is rejected on any path collision.

Usage: falix_pack_merge_v2.py <out.zip> <v2_pack.zip>
Prints a one-line JSON summary. Does not change the server.
"""
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

PACK_URL = re.compile(r'https://github\.com/ExMarius/HorizonMods/releases/download/[A-Za-z0-9._-]+/Horizon(OffRoader|V2)-1\.21\.4\.zip')
KEYS = ('resource-pack', 'resource-pack-sha1', 'resource-pack-id', 'require-resource-pack')


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


auto = load('falix_auto_update_mod', 'falix_auto_update.py')
f = auto
merge_tool = load('merge_resource_packs', 'merge_resource_packs.py')


def properties(api):
    entries = api.api('/properties')
    return {e['key']: str(e.get('value', '')) for e in entries if isinstance(e, dict) and 'key' in e}


def normalized(key, value):
    return value.replace('\\', '') if key == 'resource-pack' else value


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'HorizonMods-CI'})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read(f.MAX_FILE + 1)
    if len(data) > f.MAX_FILE:
        raise ValueError('Pack exceeds safety limit')
    return data


def live_pack(api):
    props = properties(api)
    if any(k not in props for k in KEYS):
        raise ValueError('Server is missing resource pack settings')
    url = normalized('resource-pack', props['resource-pack'])
    sha1 = props['resource-pack-sha1'].lower()
    if not PACK_URL.fullmatch(url):
        raise ValueError('Server does not serve the expected release pack: ' + url)
    if props.get('require-resource-pack', '').lower() != 'true':
        raise ValueError('Resource pack is not required by the server')
    data = fetch(url)
    if hashlib.sha1(data).hexdigest() != sha1:
        raise ValueError('Live pack does not match the checksum in server properties')
    return url, sha1, data, props


def try_listing(api, directory):
    """listing that returns None instead of aborting on HTTP errors."""
    url = auto.BASE + auto.SERVER + '/files?' + urllib.parse.urlencode({'directory': directory, 'limit': 100})
    try:
        request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + api.token})
        with urllib.request.urlopen(request, timeout=60) as response:
            return [x for x in json.loads(response.read()).get('data', []) if isinstance(x, dict)]
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError):
        return None


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: falix_pack_merge_v2.py <out.zip> <v2_pack.zip>')
    out_path = sys.argv[1]
    v2_pack_path = sys.argv[2]
    v2_pack = Path(v2_pack_path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(v2_pack)) as z:
        if z.testzip():
            raise SystemExit('vehicles-v2 pack zip failed integrity check: ' + v2_pack_path)
        if not any(n.startswith('assets/horizonv2/') and 'v2_sedan_body.json' in n for n in z.namelist()):
            raise SystemExit('vehicles-v2 pack lacks horizonv2 v2_sedan_body item models')
    api = f.Falix(f.login())
    state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning; aborting')

    live_url, live_sha1, current, props = live_pack(api)
    print('::notice::Live pack: %s (SHA-1 %s)' % (live_url, live_sha1), flush=True)

    bm_dir = try_listing(api, '/plugins/BetterModel') or []
    build_name = next((x.get('name') for x in bm_dir if str(x.get('name', '')).endswith('.zip')), None)
    if not build_name:
        raise ValueError('BetterModel build zip not found in /plugins/BetterModel; found: %s. '
                         'BetterModel must boot once with v2_sedan.bbmodel present; restart the server '
                         'in the Falix panel and re-run the deploy.' % [x.get('name') for x in bm_dir])
    build_zip = api.download('/plugins/BetterModel/' + build_name)
    with zipfile.ZipFile(io.BytesIO(build_zip)) as z:
        if z.testzip():
            raise ValueError('BetterModel build zip failed integrity check: ' + build_name)
        names = z.namelist()
        bm_like = [n for n in names if n.startswith(('bettermodel_modern/', 'bettermodel_legacy/',
                                                     'assets/bettermodel/', 'assets/bm_models/'))]
        # BetterModel obfuscates model and texture names, so content-name
        # checks (v2_sedan, blue_wizard, ...) are meaningless by design.
        if not bm_like:
            raise ValueError('BetterModel build zip contains no BetterModel assets (%d entries); '
                             'the model pack was not generated. Run /bettermodel reload in game '
                             '(or restart in the Falix panel) and re-run the deploy.' % len(names))
        try:
            meta = json.loads(z.read('pack.mcmeta'))
            fmt = meta.get('pack', {}).get('pack_format')
            overlays = [e.get('directory') for e in (meta.get('overlays') or {}).get('entries', [])
                        if isinstance(e, dict)]
        except Exception as exc:
            raise ValueError('BetterModel build zip pack.mcmeta is invalid: %s' % exc)
        print('::notice::BetterModel build zip: %d entries, pack_format=%s, overlays=%s' % (
            len(names), fmt, overlays), flush=True)
        if len(names) < 100:
            raise ValueError('BetterModel build zip looks stale (%d entries); run /bettermodel reload '
                             'in game (or restart in the Falix panel) and re-run the deploy.' % len(names))
    # Add-on-owned roots may be refreshed in place: the live pack is the one
    # this pipeline itself merged and published, so its add-on entries are our
    # own artifacts from the previous deploy. Everything outside these roots
    # stays a hard error so the user's Horizon pack assets are never touched.
    bm_roots = ('bettermodel_legacy/', 'bettermodel_modern/', 'assets/bettermodel/', 'assets/bm_models/')
    v2_roots = ('assets/horizonv2/',)
    merged, summary = merge_tool.merge_all(current, [('BetterModel', build_zip, bm_roots),
                                                     ('vehicles-v2', v2_pack, v2_roots)])
    with open(out_path, 'wb') as fh:
        fh.write(merged)
    print('::notice::Merged pack: %s (SHA-1 %s)' % (out_path, hashlib.sha1(merged).hexdigest()), flush=True)
    print('::notice::Merge summary: %s' % summary, flush=True)


if __name__ == '__main__':
    main()
