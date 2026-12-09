#!/usr/bin/env python3
"""Install only the E90 seat-height plugin change, no pack change or restart.

Before installation every JAR entry except LandVehicleSpec and its nested classes must match
byte-for-byte; the current E90 pack must match the previously installed SHA.
A verified server-side backup is taken. The user performs all in-game tests.
"""
import hashlib
import importlib.util
import io
import os
import sys
import urllib.parse
import zipfile
from pathlib import Path


def load(name, filename):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(filename))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

installer=load('e90_seat_horizon','falix_install_horizon.py')
snapshot=load('e90_seat_snapshot','falix_recovery_backup.py')
f=installer.f
PACK_SHA1='eb7cb1433a149b9f715d59a1469426ecfe5105d6'
PACK_URL='https://github.com/ExMarius/HorizonMods/releases/download/horizon-offroader-48191425088/HorizonOffRoader-1.21.4.zip'
ALLOWED='com/mrcrayfish/vehicle/paper/vehicle/LandVehicleSpec.class'
KEYS=('resource-pack','resource-pack-sha1','resource-pack-id','require-resource-pack')


def validate_jar_change(old,new):
    with zipfile.ZipFile(io.BytesIO(old)) as a,zipfile.ZipFile(io.BytesIO(new)) as b:
        aa=a.namelist();bb=b.namelist()
        if a.testzip() or b.testzip() or len(aa)!=len(set(aa)) or len(bb)!=len(set(bb)) or set(aa)!=set(bb):
            raise ValueError('JAR entry lists differ or JAR invalid')
        if ALLOWED not in aa or 'com/mrcrayfish/vehicle/paper/render/E90CandidateRig.class' not in aa:
            raise ValueError('Installed plugin does not have expected E90')
        for name in aa:
            if name!=ALLOWED and not name.startswith(ALLOWED[:-6]+'$') and a.read(name)!=b.read(name):
                raise ValueError('Unexpected JAR change: '+name)
        if a.read(ALLOWED)==b.read(ALLOWED): raise ValueError('Seat spec did not change')


def norm(k,v):return v.replace('\\','') if k=='resource-pack' else v


def deploy(api,jar,pack,run):
    if not run.isdecimal():raise ValueError('Invalid run ID')
    if hashlib.sha1(pack).hexdigest()!=PACK_SHA1:raise ValueError('Unexpected backup pack')
    state=api.status()
    if state not in ('running','offline','sleeping'):raise ValueError('Server not in a stable state: '+str(state))
    versions=api.api('/files?'+urllib.parse.urlencode({'directory':'/versions','limit':100}))
    if not any(x.get('name')=='1.21.4' for x in versions if isinstance(x,dict)):raise ValueError('Server version not confirmed')
    old=api.download('/plugins/'+f.NAME);props=installer.properties(api)
    if any(k not in props for k in KEYS) or props['resource-pack-sha1'].lower()!=PACK_SHA1 or norm('resource-pack',props['resource-pack'])!=PACK_URL:
        raise ValueError('Installed pack differs from the E90 baseline')
    validate_jar_change(old,jar)
    snapshot.EXPECTED_JAR=f.sha(old);snapshot.EXPECTED_PACK=PACK_SHA1
    snapshot.backup(api,pack,'pre-e90-seat-'+state,run)
    if api.download('/plugins/'+f.NAME)!=old or any(norm(k,installer.properties(api).get(k,''))!=norm(k,props[k]) for k in KEYS):
        raise ValueError('Server changed during backup; no update')
    try:
        api.upload('/plugins',f.NAME,jar)
        if api.download('/plugins/'+f.NAME)!=jar:raise ValueError('Uploaded plugin verification failed')
    except BaseException:
        try:
            api.upload('/plugins',f.NAME,old)
            if api.download('/plugins/'+f.NAME)!=old:raise ValueError('Rollback verification failed')
            f.notice('Rollback','Original plugin restored; pack settings were not changed')
        except BaseException:
            print('::error::Rollback could not be verified; do not restart until server files are checked',flush=True)
        raise
    f.notice('Installed','E90 seat heights updated; resource pack unchanged; no server test or restart. JAR SHA-256 '+f.sha(jar))


def main():
    if len(sys.argv)!=3:raise ValueError('Expected JAR and current resource pack')
    jar=f.verify_jar(Path(sys.argv[1]));pack=Path(sys.argv[2]).read_bytes()
    deploy(f.Falix(f.login()),jar,pack,os.environ.get('GITHUB_RUN_ID',''))

if __name__=='__main__':main()
