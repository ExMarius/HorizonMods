#!/usr/bin/env python3
"""Zip pack/build into a ready-to-serve resource pack and print its SHA-1."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / 'pack' / 'build'
ZIP_PATH = BUILD / 'horizon-v2-pack-1.21.4.zip'

def main():
    if not (BUILD / 'pack.mcmeta').exists():
        sys.exit('pack/build missing — run gen_sedan.py first')
    with zipfile.ZipFile(ZIP_PATH, 'w', zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(BUILD.rglob('*')):
            if p.is_file() and p != ZIP_PATH:
                zf.write(p, p.relative_to(BUILD))
    digest = hashlib.sha1(ZIP_PATH.read_bytes()).hexdigest()
    size = ZIP_PATH.stat().st_size
    meta = json.loads((BUILD / 'pack.mcmeta').read_text())
    print(f'pack_format={meta["pack"]["pack_format"]} entries={sum(1 for p in BUILD.rglob("*") if p.is_file()) - 1}')
    print(f'zip={ZIP_PATH}')
    print(f'size={size}')
    print(f'sha1={digest}')

if __name__ == '__main__':
    main()
