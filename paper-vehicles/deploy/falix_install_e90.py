#!/usr/bin/env python3
"""Install additive E90 candidate on the authorized server, WITHOUT restart.

This does not test the server or client. Verify the exact known plugin/pack,
make a checked server-side backup, then update the pair with rollback on error.
The live backup is not an atomic world backup. User performs all in-game tests.
"""
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import urllib.parse
import uuid
import zipfile
from pathlib import Path


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

installer = load('e90_horizon_installer', 'falix_install_horizon.py')
backup = load('e90_snapshot', 'falix_recovery_backup.py')
f = installer.f
OLD_JAR = 'c0780000aa224b63c813a7a52dc9e58966f8565c2252c0c4cd620103bf090d0e'
OLD_PACK = '4bedd7a919cf98afc736b1742d6753b749afad75'
OLD_URL = 'https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-47102314995/HorizonOffRoader-1.21.4.zip'
CONFIG_DIR = '/plugins/MrCrayfishVehiclePlugin'
CONFIG = CONFIG_DIR + '/config.yml'
KEYS = ('resource-pack', 'resource-pack-sha1', 'resource-pack-id', 'require-resource-pack')


def normalized(key, value):
    return value.replace('\\', '') if key == 'resource-pack' else value


def validate(jar_path, base, pack):
    jar = f.verify_jar(jar_path)
    if hashlib.sha1(base).hexdigest() != OLD_PACK: raise ValueError('Unexpected base pack')
    with zipfile.ZipFile(io.BytesIO(jar)) as z:
        for name in ('E90CandidateRig.class', 'E90CandidateGroups.class'):
            if 'com/mrcrayfish/vehicle/paper/render/'+name not in z.namelist():
                raise ValueError('E90 rig missing from candidate JAR')
    with zipfile.ZipFile(io.BytesIO(base)) as old, zipfile.ZipFile(io.BytesIO(pack)) as new:
        if old.testzip() or new.testzip() or len(old.namelist()) != len(set(old.namelist())) or len(new.namelist()) != len(set(new.namelist())):
            raise ValueError('Invalid pack')
        if json.loads(new.read('pack.mcmeta'))['pack']['pack_format'] != 46: raise ValueError('Wrong pack version')
        for name in old.namelist():
            if name not in new.namelist() or old.read(name) != new.read(name): raise ValueError('Existing asset changed: '+name)
        for name in ('assets/horizonvehicles/items/e90_experimental_cubes_00.json',
                     'assets/horizonvehicles/items/e90_experimental_wheel_curved_00.json',
                     'assets/vehicle/items/semanatoare_realista_cadru_si_buncar.json'):
            if name not in new.namelist(): raise ValueError('Missing required asset: '+name)
    return jar


def deploy(api, jar, base, pack, url, run):
    if not run.isdecimal(): raise ValueError('Invalid run ID')
    if not re.fullmatch(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-offroader-[0-9]+/HorizonOffRoader-1\.21\.4\.zip', url):
        raise ValueError('Invalid published URL')
    state=api.status()
    if state not in ('running','offline','sleeping'): raise ValueError('Server transitioning; no install')
    versions=api.api('/files?'+urllib.parse.urlencode({'directory':'/versions','limit':100}))
    if not any(x.get('name')=='1.21.4' for x in versions if isinstance(x,dict)):
        raise ValueError('Server version 1.21.4 not confirmed')
    oldjar, oldconfig = api.download('/plugins/'+f.NAME), api.download(CONFIG)
    props=installer.properties(api)
    if f.sha(oldjar)!=OLD_JAR: raise ValueError('Current plugin changed; no update')
    if any(k not in props for k in KEYS) or props['resource-pack-sha1'].lower()!=OLD_PACK or normalized('resource-pack',props['resource-pack'])!=OLD_URL:
        raise ValueError('Current pack settings changed; no update')
    # Server-side verified backup, including plugin data; never stop the server.
    backup.EXPECTED_JAR=OLD_JAR;backup.EXPECTED_PACK=OLD_PACK
    backup.backup(api,base,'pre-e90-'+state,run)
    if api.download('/plugins/'+f.NAME)!=oldjar or api.download(CONFIG)!=oldconfig or any(normalized(k,installer.properties(api).get(k,''))!=normalized(k,props[k]) for k in KEYS):
        raise ValueError('Server changed during backup; no install')
    installer.OLD_PACK=OLD_PACK;installer.OLD_CONFIG_SUFFIX=OLD_URL
    digest=hashlib.sha1(pack).hexdigest()
    newconfig=installer.replace_pack(oldconfig,url,digest)
    newprops={'resource-pack':url,'resource-pack-sha1':digest,
              'resource-pack-id':str(uuid.uuid5(uuid.NAMESPACE_URL,url)),'require-resource-pack':'true'}
    try:
        api.upload(CONFIG_DIR,'config.yml',newconfig)
        if api.download(CONFIG)!=newconfig:raise ValueError('Config verification failed')
        api.api('/properties',{'properties':newprops},'PUT')
        current=installer.properties(api)
        if any(normalized(k,current.get(k,''))!=normalized(k,v) for k,v in newprops.items()):raise ValueError('Pack settings verification failed')
        api.upload('/plugins',f.NAME,jar)
        if api.download('/plugins/'+f.NAME)!=jar:raise ValueError('Plugin verification failed')
    except BaseException:
        try:
            api.upload('/plugins',f.NAME,oldjar)
            api.upload(CONFIG_DIR,'config.yml',oldconfig)
            api.api('/properties',{'properties':{k:normalized(k,props[k]) for k in KEYS}},'PUT')
            current=installer.properties(api)
            if api.download('/plugins/'+f.NAME)!=oldjar or api.download(CONFIG)!=oldconfig or any(normalized(k,current.get(k,''))!=normalized(k,props[k]) for k in KEYS):
                raise ValueError('Rollback verification failed')
            f.notice('Rollback','Previous plugin and pack settings restored')
        except BaseException:
            print('::error::Rollback could not be verified; do not restart until server files are checked',flush=True)
        raise
    f.notice('Installed','BMW E90 candidate and matching pack verified; SHA-1 '+digest+'; user must restart. No server test performed.')


def main():
    if len(sys.argv)!=5: raise ValueError('Expected JAR, old pack, new pack, public URL')
    base=Path(sys.argv[2]).read_bytes();pack=Path(sys.argv[3]).read_bytes();jar=validate(Path(sys.argv[1]),base,pack)
    deploy(f.Falix(f.login()),jar,base,pack,sys.argv[4],os.environ.get('GITHUB_RUN_ID',''))


if __name__=='__main__':main()
