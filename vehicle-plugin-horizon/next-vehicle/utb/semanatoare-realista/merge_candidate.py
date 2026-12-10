#!/usr/bin/env python3
"""Add realistic SUP assets to a verified pack without replacing existing files."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
PATTERN=re.compile(r'assets/vehicle/(?:items/semanatoare_realista_[a-z_]+\.json|models/item/semanatoare_realista_[a-z_]+_[0-9]{2}\.json|textures/item/semanatoare_realista/t[0-9]+\.png)\Z')
def read(path):
 with zipfile.ZipFile(path) as z:
  names=z.namelist()
  if len(names)!=len(set(names)) or z.testzip() or any(n.startswith('/') or '\\' in n or '..' in n.split('/') for n in names):raise ValueError('Unsafe, corrupt or duplicate archive')
  return {n:z.read(n) for n in names if not n.endswith('/')}
def merge(base,extra,expected):
 if not re.fullmatch(r'[0-9a-fA-F]{64}',expected) or hashlib.sha256(base.read_bytes()).hexdigest()!=expected.lower():raise ValueError('Base SHA256 mismatch')
 a,b=read(base),read(extra)
 if json.loads(a['pack.mcmeta'])['pack']['pack_format']!=46:raise ValueError('Wrong Minecraft pack format')
 if not b or any(not PATTERN.fullmatch(x) for x in b):raise ValueError('Unexpected candidate path')
 if set(a)&set(b):raise ValueError('Candidate would overwrite an existing asset')
 return {**a,**b}
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('candidate',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-sha256',required=True);a=p.parse_args()
 if a.output.exists() or a.output.resolve() in {a.base.resolve(),a.candidate.resolve()}:p.error('output exists or overlaps input')
 files=merge(a.base,a.candidate,a.base_sha256);a.output.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
  for name,content in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,content)
 print('Candidate only:',a.output,'SHA256',hashlib.sha256(a.output.read_bytes()).hexdigest())
if __name__=='__main__':main()
