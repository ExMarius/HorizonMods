#!/usr/bin/env python3
"""Update only E90 interior assets and the E90 spec, with backup; no power actions."""
import hashlib
import importlib.util
import io
import os
import sys
import zipfile
from pathlib import Path


def load(name, file):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

old=load('e90_pair_installer','falix_install_e90.py')
seat=load('e90_seat_guard','falix_update_e90_seat_height.py')
OLD_PACK=seat.PACK_SHA1
OLD_URL=seat.PACK_URL
OLD_JAR='df2945eed95416bea4fe6046612265517282bef3482baf3c398b14f303581b1f'


def validate_pack(before,after):
    if hashlib.sha1(before).hexdigest()!=OLD_PACK: raise ValueError('Unexpected installed pack baseline')
    with zipfile.ZipFile(io.BytesIO(before)) as a,zipfile.ZipFile(io.BytesIO(after)) as b:
        aa=a.namelist();bb=b.namelist()
        if a.testzip() or b.testzip() or len(aa)!=len(set(aa)) or len(bb)!=len(set(bb)):
            raise ValueError('Duplicate pack entries or archive corrupt')
        allowed=('assets/horizonvehicles/models/item/e90_experimental_', 'assets/horizonvehicles/items/e90_experimental_', 'assets/horizonvehicles/textures/item/e90_')
        changed=[]
        for name in set(aa) | set(bb):
            if name in aa and name in bb and a.read(name)==b.read(name): continue
            if not name.startswith(allowed): raise ValueError('Unexpected pack change: '+name)
            changed.append(name)
        if not changed: raise ValueError('No E90 asset changed')
        return sorted(changed)


def deploy(api, jar, before, after, url, run):
    validate_pack(before,after)
    current=api.download('/plugins/'+old.f.NAME)
    if old.f.sha(current)!=OLD_JAR: raise ValueError('Unexpected installed plugin')
    seat.validate_jar_change(current,jar)
    old.OLD_JAR=OLD_JAR;old.OLD_PACK=OLD_PACK;old.OLD_URL=OLD_URL
    old.deploy(api,jar,before,after,url,run)


def main():
    if len(sys.argv)!=5:raise ValueError('Expected new JAR, current pack, updated pack, published URL')
    jar=old.f.verify_jar(Path(sys.argv[1]))
    deploy(old.f.Falix(old.f.login()),jar,Path(sys.argv[2]).read_bytes(),Path(sys.argv[3]).read_bytes(),sys.argv[4],os.environ.get('GITHUB_RUN_ID',''))

if __name__=='__main__':main()
