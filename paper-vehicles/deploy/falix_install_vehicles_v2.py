#!/usr/bin/env python3
"""Test-install HorizonVehiclesV2 + BetterModel 2.2.0 on the authorized 1.21.4 server.

Phase A of the vehicles-v2 deployment: installs the two NEW plugins and the
v2_sedan.bbmodel into BetterModel's model folder, restarting the server twice
(first boot loads BetterModel and auto-creates plugins/BetterModel/models;
second boot imports the model and regenerates the pack). The resource pack is
NOT swapped here - see falix_pack_merge_v2.py / falix_swap_v2_pack.py.

Never removes or overwrites existing files silently: pre-existing BetterModel /
HorizonVehiclesV2 artifacts are copied to the server root with a
mcv-v2-<run>- backup prefix and verified by checksum before anything is
installed. Failures abort with no further changes.
"""
import hashlib
import importlib.util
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


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


auto = load('falix_auto_update_mod', 'falix_auto_update.py')
f = auto

V2_PREFIX = 'HorizonVehiclesV2-'
BM_PREFIX = 'BetterModel-'
MODELS_DIR = '/plugins/BetterModel/models'
BBMODEL_PATH = MODELS_DIR + '/v2_sedan.bbmodel'
ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')


def listing(api, directory):
    entries = api.api('/files?' + urllib.parse.urlencode({'directory': directory, 'limit': 100}))
    return [x for x in entries if isinstance(x, dict)]


def try_listing(api, directory):
    """listing() that returns None instead of aborting on HTTP errors (e.g. missing dir)."""
    url = auto.BASE + auto.SERVER + '/files?' + urllib.parse.urlencode({'directory': directory, 'limit': 100})
    try:
        request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + api.token})
        with urllib.request.urlopen(request, timeout=60) as response:
            return [x for x in json.loads(response.read()).get('data', []) if isinstance(x, dict)]
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError):
        return None


def wait_running(api, timeout=360):
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(5)
        if api.status() == 'running':
            return True
    return False


def power(api, signal):
    api.api('/power', {'signal': signal}, 'POST')


def restart(api, state, optional=False):
    """Try to (re)start the server via the Falix API.

    Falix free-plan frequently rejects power actions with HTTP 403
    verification_required (human confirmation in the panel). When ``optional``
    is set we degrade to a loud warning instead of aborting the deploy.
    """
    try:
        if state in ('offline', 'sleeping'):
            f.notice('Falix power', 'Server not running; sending start')
            power(api, 'start')
        else:
            f.notice('Falix power', 'Sending restart')
            power(api, 'restart')
    except SystemExit as exc:
        if optional:
            f.notice('Falix power', '::warning::Power action rejected (likely Falix panel verification): %s. '
                                     'Restart the server manually in the Falix panel to load the model into BetterModel.' % exc)
            return False
        raise
    if not wait_running(api):
        if optional:
            f.notice('Falix power', '::warning::Server did not reach running state; restart manually in the Falix panel.')
            return False
        raise ValueError('Server did not return to running state')
    f.notice('Falix power', 'Server is running')
    return True


def console_lines(api, lines=150):
    obj = api.api('/console/log?lines=%d' % lines)
    raw = obj.get('lines', []) if isinstance(obj, dict) else []
    return [ANSI.sub('', x) for x in raw if isinstance(x, str)]


def verify_boot(api, expect, label):
    deadline = time.time() + 150
    while time.time() < deadline:
        text = '\n'.join(console_lines(api))
        severe = [l for l in text.splitlines() if re.search(r'SEVERE', l)]
        noisy = [l for l in text.splitlines() if re.search(r'\bException\b|ERROR', l)]
        if noisy:
            for line in noisy[:5]:
                f.notice('console', line[:300])
        if expect.lower() in text.lower() and not severe:
            f.notice(label, 'Boot verified: found %r, no SEVERE lines in recent console' % expect)
            return
        time.sleep(5)
    text = '\n'.join(console_lines(api))
    for line in text.splitlines():
        if re.search(r'SEVERE|ERROR|Exception|Enabling|Disabling|BetterModel|HorizonVehiclesV2', line, re.IGNORECASE):
            print('::error title=console::' + line[:300], flush=True)
    raise ValueError('Boot verification failed for %s' % expect)


def backup(api, path, run):
    data = api.download(path)
    name = 'mcv-v2-%s-%s' % (run, Path(path).name)
    api.upload('/', name, data)
    if f.sha(api.download('/' + name)) != f.sha(data):
        raise ValueError('Backup verification failed for ' + path)
    f.notice('Backup', 'Backed up and verified: ' + path + ' -> /' + name)


def verify_v2_jar(path):
    content = Path(path).read_bytes()
    if len(content) > auto.MAX_FILE:
        raise ValueError('v2 JAR too large')
    with zipfile.ZipFile(str(path)) as z:
        names = z.namelist()
        if 'plugin.yml' not in names:
            raise ValueError('v2 JAR has no plugin.yml')
        text = z.read('plugin.yml').decode()
        if 'name: HorizonVehiclesV2' not in text:
            raise ValueError('Not the HorizonVehiclesV2 plugin: ' + path)
        classes = [n for n in names if n.endswith('.class')]
        if not classes:
            raise ValueError('v2 JAR contains no classes')
        major = int.from_bytes(z.read(classes[0])[6:8], 'big')
        if major != 65:
            raise ValueError('v2 JAR is not Java 21 (class major %d)' % major)
    return content


def verify_bm_jar(path):
    content = Path(path).read_bytes()
    if len(content) > auto.MAX_FILE:
        raise ValueError('BetterModel JAR too large')
    if not zipfile.is_zipfile(str(path)):
        raise ValueError('BetterModel JAR is not a zip (possible truncated download)')
    with zipfile.ZipFile(str(path)) as z:
        if z.testzip():
            raise ValueError('BetterModel JAR failed zip integrity check')
        names = z.namelist()
        # BetterModel 2.x may ship paper-plugin.yml (Paper plugin loader) instead of plugin.yml.
        meta = None
        for candidate in ('plugin.yml', 'paper-plugin.yml'):
            if candidate in names:
                meta = z.read(candidate).decode('utf-8', errors='replace')
                break
        if meta is not None:
            if 'BetterModel' not in meta:
                raise ValueError('Plugin meta present but not BetterModel: ' + path)
            return content
        # Fallback: BetterModel's own classes must be inside.
        if not any(n.startswith('kr/toxicity/model/') for n in names):
            raise ValueError('BetterModel classes not found in JAR: ' + path)
    return content


def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: falix_install_vehicles_v2.py <v2.jar> <bettermodel.jar> <v2_sedan.bbmodel>')
    v2_path, bm_path, bbmodel_path = sys.argv[1:4]
    run = os.environ.get('GITHUB_RUN_ID', '0')
    if not run.isdecimal():
        raise SystemExit('Invalid run id')
    v2_jar = verify_v2_jar(v2_path)
    bm_jar = verify_bm_jar(bm_path)
    bm_name = Path(bm_path).name
    if not re.fullmatch(r'[A-Za-z0-9._-]+\.jar', bm_name):
        raise SystemExit('Unexpected BetterModel jar name: ' + bm_name)
    v2_name = Path(v2_path).name
    if not re.fullmatch(r'[A-Za-z0-9._-]+\.jar', v2_name):
        raise SystemExit('Unexpected v2 jar name: ' + v2_name)
    bbmodel = Path(bbmodel_path).read_bytes()
    api = f.Falix(f.login())

    state = api.status()
    if state not in ('running', 'offline', 'sleeping'):
        raise ValueError('Server is transitioning; no changes made')
    versions = try_listing(api, '/versions') or []
    if not any(x.get('name') == '1.21.4' for x in versions):
        raise ValueError('Server version 1.21.4 not confirmed')

    plugins = try_listing(api, '/plugins')
    plugin_names = {x.get('name') for x in (plugins or [])}
    # Back up any pre-existing copies so re-runs or downgrades stay possible.
    for name in sorted(plugin_names):
        if isinstance(name, str) and (name.startswith(V2_PREFIX) or name.startswith(BM_PREFIX)) and name.endswith('.jar'):
            backup(api, '/plugins/' + name, run)
    bm_models = try_listing(api, MODELS_DIR) or []
    if any(x.get('name') == 'v2_sedan.bbmodel' for x in bm_models):
        backup(api, BBMODEL_PATH, run)

    # Install jars (idempotent: re-uploading identical bytes is fine).
    api.upload('/plugins', v2_name, v2_jar)
    if f.sha(api.download('/plugins/' + v2_name)) != f.sha(v2_jar):
        raise ValueError('v2 JAR upload verification failed')
    f.notice('Install', 'Uploaded %s (SHA-256 %s)' % (v2_name, f.sha(v2_jar)))
    api.upload('/plugins', bm_name, bm_jar)
    if f.sha(api.download('/plugins/' + bm_name)) != f.sha(bm_jar):
        raise ValueError('BetterModel JAR upload verification failed')
    f.notice('Install', 'Uploaded %s (SHA-256 %s)' % (bm_name, f.sha(bm_jar)))

    # If BetterModel already booted once (models dir exists), upload the model
    # directly - no restart needed before the file lands on disk. Otherwise,
    # try to boot BetterModel so it creates plugins/BetterModel/models.
    models = try_listing(api, MODELS_DIR)
    if models is None:
        restart(api, state, optional=True)
        deadline = time.time() + 180
        while time.time() < deadline:
            models = try_listing(api, MODELS_DIR)
            if models is not None:
                break
            time.sleep(5)
        if models is None:
            for line in console_lines(api):
                if re.search(r'BetterModel|SEVERE|ERROR|Exception', line, re.IGNORECASE):
                    print('::error title=console::' + line[:300], flush=True)
            raise ValueError('BetterModel did not create its models folder; model NOT installed. '
                             'Start the server in the Falix panel and re-run the deploy.')
    else:
        f.notice('Install', 'BetterModel already booted; uploading model without a first restart')
    api.upload(MODELS_DIR, 'v2_sedan.bbmodel', bbmodel)
    if f.sha(api.download(BBMODEL_PATH)) != f.sha(bbmodel):
        raise ValueError('v2_sedan.bbmodel upload verification failed')
    f.notice('Install', 'Uploaded v2_sedan.bbmodel to %s (SHA-256 %s)' % (MODELS_DIR, f.sha(bbmodel)))

    restarted = restart(api, 'running', optional=True)
    if restarted:
        verify_boot(api, 'HorizonVehiclesV2 enabled', 'Boot check')
    else:
        f.notice('Boot check', 'Skipped - Falix blocked the restart; restart manually in the panel '
                                'so BetterModel imports v2_sedan and regenerates its pack.')


if __name__ == '__main__':
    main()
