#!/usr/bin/env python3
"""Create isolated candidate item models, not an installable resource pack.

Preserves exact exporter rotations and pivots; does not mutate base pack or
other vehicles. ItemDisplay rig, semantics and in-game rendering remain unverified.
"""
import argparse, importlib.util, json, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXPORT=HERE.parents[1]/'combina-moderna/minecraft/build_parts.py'
spec=importlib.util.spec_from_file_location('generic_parts_export',EXPORT)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def json_bytes(value):return json.dumps(value,separators=(',',':'),ensure_ascii=False).encode()
def build(source):
    files,manifest=module.export(source,'cereale',False)
    new={}; rename={}
    for part in manifest['parts']:
        old=part['item_model'].split(':',1)[1];number=old.removeprefix('combina_cereale_')
        if not number.isdigit():raise ValueError('Unexpected model ID '+old)
        rename[old]='semanatoare_sup_'+number
        part['item_model']='vehicle:'+rename[old]
    for path,content in files.items():
        if path=='pack.mcmeta':continue
        if path.startswith('assets/vehicle/textures/item/combina/cereale/'):
            path=path.replace('item/combina/cereale/','item/semanatoare_sup/')
        elif path.startswith('assets/vehicle/models/item/'):
            old=Path(path).stem;name=rename[old];path='assets/vehicle/models/item/'+name+'.json'
            obj=json.loads(content)
            obj['textures']={k:v.replace('vehicle:item/combina/cereale/','vehicle:item/semanatoare_sup/') for k,v in obj['textures'].items()}
            content=json_bytes(obj)
        elif path.startswith('assets/vehicle/items/'):
            old=Path(path).stem;name=rename[old];path='assets/vehicle/items/'+name+'.json'
            content=json_bytes({'model':{'type':'minecraft:model','model':'vehicle:item/'+name}})
        else:raise ValueError('Unexpected asset '+path)
        if path in new:raise ValueError('Duplicate asset '+path)
        new[path]=content
    manifest['variant']='semanatoare_sup'
    manifest['notes']='Experimental isolated item models only; requires a tested Paper rig and server-side behavior.'
    return new,manifest

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
    source=HERE/'semanatoare-horizon.bbmodel'
    if a.output.resolve() in (source.resolve(),a.manifest.resolve()) or a.manifest.resolve()==source.resolve():p.error('outputs must differ from each other and source')
    if a.output.exists() or a.manifest.exists():p.error('refusing to overwrite an existing file')
    files,manifest=build(source);a.output.parent.mkdir(parents=True,exist_ok=True);a.manifest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as dst:
        for path,data in sorted(files.items()):
            entry=zipfile.ZipInfo(path,(1980,1,1,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(entry,data)
    a.manifest.write_bytes(json_bytes(manifest)+b'\n')
    print(f"Candidate only: {len(manifest['parts'])} displays, {sum(p['element_count'] for p in manifest['parts'])} elements")
if __name__=='__main__':main()
