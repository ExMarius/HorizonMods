#!/usr/bin/env python3
"""Recompute the user-folder to exported-bone audit fixture.

Requires numpy and scipy; uses the same conversion pipeline as the approved
81-display export. Does not alter the resource pack or the user's model.
"""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from reassemble_user_groups import piece_paths
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
FILES={'source':ROOT/'downloads/CL1000-reasamblat-pe-bucati.bbmodel',
       'convert':HERE/'convert_bbmodel.py','flatten':HERE/'flatten_parts.py'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build():
 user=json.loads(FILES['source'].read_text());user_paths=piece_paths(user)
 with tempfile.TemporaryDirectory() as tmp:
  cubes=Path(tmp)/'cubes.bbmodel';flat=Path(tmp)/'flat.bbmodel'
  subprocess.run([sys.executable,str(FILES['convert']),str(FILES['source']),str(cubes)],check=True)
  subprocess.run([sys.executable,str(FILES['flatten']),str(cubes),str(flat)],check=True)
  flat_paths=piece_paths(json.loads(flat.read_text()))
 if set(user_paths)!=set(flat_paths):raise ValueError('Missing user elements')
 result={'input_sha256':{k:sha(p) for k,p in FILES.items()},
         'bones':{k:flat_paths[k][-1]['name'] for k in sorted(user_paths)}}
 (HERE/'assets/user-folder-motion.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
 print('Mapped',len(result['bones']),'user elements.')
if __name__=='__main__':build()
