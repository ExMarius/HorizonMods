#!/usr/bin/env python3
"""Make a new candidate pack from a verified base and candidate assets.
Never deploys or replaces input files. Existing seeder assets are untouched."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
MODEL=re.compile(r'assets/vehicle/models/item/semanatoare_sup_[0-9]{4}\.json\Z')
ITEM=re.compile(r'assets/vehicle/items/semanatoare_sup_[0-9]{4}\.json\Z')
TEXTURE=re.compile(r'assets/vehicle/textures/item/semanatoare_sup/t[0-9]+\.png\Z')
def read_zip(path):
 with zipfile.ZipFile(path) as z:
  names=z.namelist()
  if len(names)!=len(set(names)) or z.testzip():raise ValueError('Corrupt or duplicate ZIP entries')
  if any(n.startswith('/') or '\\' in n or '..' in n.split('/') for n in names):raise ValueError('Unsafe path')
  return {i.filename:z.read(i) for i in z.infolist() if not i.is_dir()}
def merge(base,parts,manifest,expected_sha256):
 if not re.fullmatch(r'[0-9a-fA-F]{64}',expected_sha256):raise ValueError('Expected full SHA256')
 if hashlib.sha256(base.read_bytes()).hexdigest()!=expected_sha256.lower():raise ValueError('Base SHA256 mismatch')
 existing=read_zip(base); additions=read_zip(parts); meta=json.loads(manifest.read_text())
 if json.loads(existing['pack.mcmeta'])['pack']['pack_format']!=46:raise ValueError('Only pack format 46 is supported')
 if meta.get('format')!=1 or meta.get('variant')!='semanatoare_sup':raise ValueError('Invalid seeder manifest')
 if not additions or any(not (MODEL.fullmatch(x) or ITEM.fullmatch(x) or TEXTURE.fullmatch(x)) for x in additions):raise ValueError('Unexpected candidate asset')
 collision=set(existing)&set(additions)
 if collision:raise ValueError('Cannot overwrite existing pack assets: '+str(sorted(collision)))
 expected=set();seen=set()
 for part in meta['parts']:
  ident=part.get('item_model','')
  if not re.fullmatch(r'vehicle:semanatoare_sup_[0-9]{4}',ident) or ident in seen:raise ValueError('Invalid or repeated model ID')
  seen.add(ident);name=ident.split(':',1)[1];mp='assets/vehicle/models/item/'+name+'.json';ip='assets/vehicle/items/'+name+'.json';expected.update((mp,ip))
  model=json.loads(additions[mp]);definition=json.loads(additions[ip]);
  if definition.get('model')!={'type':'minecraft:model','model':'vehicle:item/'+name}:raise ValueError('Item definition mismatch')
  if len(model.get('elements',[]))!=part['element_count']:raise ValueError('Element count mismatch')
  for texture in model['textures'].values():
   if not re.fullmatch(r'vehicle:item/semanatoare_sup/t[0-9]+',texture):raise ValueError('Invalid texture')
   tp='assets/vehicle/textures/'+texture.split(':',1)[1]+'.png';expected.add(tp)
   if not additions[tp].startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('Invalid PNG')
 if not seen or expected!=set(additions):raise ValueError('Manifest does not match candidate files')
 return {**existing,**additions}
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('parts',type=Path);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-sha256',required=True);a=p.parse_args()
 if a.output.exists() or a.output.resolve() in [x.resolve() for x in (a.base,a.parts,a.manifest)]:p.error('output exists or overlaps an input')
 files=merge(a.base,a.parts,a.manifest,a.base_sha256);a.output.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as dst:
  for path,data in sorted(files.items()):
   entry=zipfile.ZipInfo(path,(1980,1,1,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(entry,data)
 print('Candidate only:',a.output,'SHA256:',hashlib.sha256(a.output.read_bytes()).hexdigest())
if __name__=='__main__':main()
