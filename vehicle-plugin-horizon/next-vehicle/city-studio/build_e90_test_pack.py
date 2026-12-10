#!/usr/bin/env python3
"""Merge the experimental E90 candidate into a *copy* of a verified pack.

This builds a resource-pack test artifact, not a deployable vehicle. It does
not modify any existing entry or add a Paper rig. The experimental models
require per-part transformations that have not been validated in the client.
"""
import argparse
import hashlib
import io
import json
import tempfile
import zipfile
from pathlib import Path
from build_e90_candidate import build

MAX_BYTES = 256 * 1024 * 1024


def merge(raw, expected_sha1):
    if not expected_sha1 or hashlib.sha1(raw).hexdigest() != expected_sha1.lower():
        raise ValueError('Base pack SHA-1 differs from the explicitly supplied value')
    with zipfile.ZipFile(io.BytesIO(raw)) as old:
        names = old.namelist()
        if len(names) != len(set(names)) or old.testzip() is not None: raise ValueError('Invalid base pack')
        if sum(x.file_size for x in old.infolist()) > MAX_BYTES: raise ValueError('Base pack is too large')
        files = {n:old.read(n) for n in names}
    if 'pack.mcmeta' not in files: raise ValueError('Base pack has no pack.mcmeta')
    metadata = json.loads(files['pack.mcmeta'])
    if not isinstance(metadata.get('pack'), dict): raise ValueError('Invalid pack metadata')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)/'candidate'
        info = build(root)
        additions = {p.relative_to(root).as_posix():p.read_bytes() for p in (root/'assets').rglob('*') if p.is_file()}
    overlap = set(files) & set(additions)
    if overlap: raise ValueError('Base pack already contains candidate paths: '+', '.join(sorted(overlap)[:5]))
    files.update(additions)
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (1980,1,1,0,0,0)); entry.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(entry,data)
    return out.getvalue(), info, len(additions)


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('base',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--expected-sha1',required=True,help='SHA-1 of the exact base file after independent verification')
    args=p.parse_args()
    if args.base.resolve()==args.output.resolve(): p.error('Output must differ from base')
    if args.output.exists(): p.error('Output already exists')
    result,info,count=merge(args.base.read_bytes(),args.expected_sha1)
    args.output.write_bytes(result)
    print('EXPERIMENTAL pack only:', count,'new resources; SHA-1',hashlib.sha1(result).hexdigest())
    print('Not a playable vehicle: Paper rig and client validation are still required.')
