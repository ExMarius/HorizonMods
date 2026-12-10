#!/usr/bin/env python3
"""Update only the E90 resource pack with a verified backup; never restart."""
import hashlib
import importlib.util
import os
import re
import sys
import uuid
from pathlib import Path

spec=importlib.util.spec_from_file_location('e90_interior',Path(__file__).with_name('falix_update_e90_interior.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
old=m.old
f=old.f
PACK='46f9373734dc774ed7f9f62eca1635bb21aaef09'
URL='https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-48195055543/HorizonOffRoader-1.21.4.zip'
KEYS=old.KEYS


def deploy(api,before,after,url,run):
    if not run.isdecimal() or not re.fullmatch(r'https://github\.com/ExMarius/HorizonMods/releases/download/horizon-offroader-[0-9]+/HorizonOffRoader-1\.21\.4\.zip',url):
        raise ValueError('Invalid release or run')
    m.OLD_PACK=PACK
    m.validate_pack(before,after)
    state=api.status()
    if state not in ('running','offline','sleeping'): raise ValueError('Server is transitioning')
    config=api.download(old.CONFIG)
    jar=api.download('/plugins/'+f.NAME)
    props=old.installer.properties(api)
    if any(k not in props for k in KEYS) or props['resource-pack-sha1'].lower()!=PACK or old.normalized('resource-pack',props['resource-pack'])!=URL:
        raise ValueError('Installed pack differs from expected E90 baseline')
    old.backup.EXPECTED_JAR=f.sha(jar);old.backup.EXPECTED_PACK=PACK
    old.backup.backup(api,before,'pre-e90-backrests-'+state,run)
    if api.download('/plugins/'+f.NAME)!=jar or api.download(old.CONFIG)!=config or any(old.normalized(k,old.installer.properties(api).get(k,''))!=old.normalized(k,props[k]) for k in KEYS):
        raise ValueError('Server changed during backup; no update')
    old.installer.OLD_PACK=PACK;old.installer.OLD_CONFIG_SUFFIX=URL
    digest=hashlib.sha1(after).hexdigest()
    newconfig=old.installer.replace_pack(config,url,digest)
    newprops={'resource-pack':url,'resource-pack-sha1':digest,'resource-pack-id':str(uuid.uuid5(uuid.NAMESPACE_URL,url)),'require-resource-pack':'true'}
    try:
        api.upload(old.CONFIG_DIR,'config.yml',newconfig)
        if api.download(old.CONFIG)!=newconfig: raise ValueError('Config verification failed')
        api.api('/properties',{'properties':newprops},'PUT')
        current=old.installer.properties(api)
        if any(old.normalized(k,current.get(k,''))!=old.normalized(k,v) for k,v in newprops.items()): raise ValueError('Pack settings verification failed')
        if api.download('/plugins/'+f.NAME)!=jar: raise ValueError('Plugin changed concurrently')
    except BaseException:
        try:
            api.upload(old.CONFIG_DIR,'config.yml',config)
            api.api('/properties',{'properties':{k:old.normalized(k,props[k]) for k in KEYS}},'PUT')
            current=old.installer.properties(api)
            if api.download(old.CONFIG)!=config or any(old.normalized(k,current.get(k,''))!=old.normalized(k,props[k]) for k in KEYS): raise ValueError('Rollback verification failed')
            f.notice('Rollback','Previous resource pack settings restored; plugin was not changed')
        except BaseException:
            print('::error::Rollback could not be verified; do not restart until files are checked',flush=True)
        raise
    f.notice('Installed','E90 backrests resource pack updated without plugin change or restart; SHA-1 '+digest)


def main():
    if len(sys.argv)!=4: raise ValueError('Expected old pack, new pack, URL')
    deploy(f.Falix(f.login()),Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes(),sys.argv[3],os.environ.get('GITHUB_RUN_ID',''))

if __name__=='__main__': main()
