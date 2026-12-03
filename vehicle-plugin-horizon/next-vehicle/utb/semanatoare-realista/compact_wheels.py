#!/usr/bin/env python3
"""Experimental exact wheel rotation batching. Never writes over an input.

For FIXED ItemDisplay's Y-180 compensation, Rx(a)*Y180 = Y180*Rx(-a).
Bake the five supported X rotations around the wheel bone pivot into element
rotations. This operates only on the cuboid approximation, not on the mesh.
"""
import argparse, json, zipfile
from pathlib import Path

def compact(files, manifest):
    parts=manifest['parts']
    for bone in ('roata_stanga','roata_dreapta'):
        members=[p for p in parts if p['bone']==bone]
        if len(members)!=5: raise ValueError(f'{bone}: expected five batches')
        base=next((p for p in members if tuple(p['rotation_degrees_xyz'])==(0,0,0)),None)
        if base is None: raise ValueError('No unrotated base')
        def paths(p):
            name=p['item_model'].split(':',1)[1]
            return f'assets/vehicle/models/item/{name}.json',f'assets/vehicle/items/{name}.json'
        target,_=paths(base); merged=json.loads(files[target]);merged['elements']=[]
        for p in members:
            angle,y,z=p['rotation_degrees_xyz']
            if y or z or angle not in (-45,-22.5,0,22.5,45): raise ValueError('Unsupported wheel rotation')
            if p['pivot']!=base['pivot'] or p['display_scale']!=base['display_scale']: raise ValueError('Mismatched pivot/scale')
            model_path,item_path=paths(p);model=json.loads(files[model_path])
            if model['textures']!=merged['textures'] or model.get('render_type')!=merged.get('render_type'):raise ValueError('Mismatched texture or render type')
            if len(model['elements'])!=p['element_count']:raise ValueError('Element count mismatch')
            for element in model['elements']:
                if 'rotation' in element:raise ValueError('Element already rotated')
                if angle:element['rotation']={'origin':[8,8,8],'axis':'x','angle':-angle,'rescale':False}
                merged['elements'].append(element)
            if p is not base:del files[model_path];del files[item_path];parts.remove(p)
        files[target]=json.dumps(merged,separators=(',',':')).encode()
        base['element_count']=len(merged['elements'])
    manifest['notes']+=' Wheels use native element rotations; client testing required.'
    return files,manifest

def main():
    p=argparse.ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);p.add_argument('output_manifest',type=Path);a=p.parse_args()
    inputs={a.pack.resolve(),a.manifest.resolve()};outputs={a.output.resolve(),a.output_manifest.resolve()}
    if len(outputs)!=2 or inputs&outputs or a.output.exists() or a.output_manifest.exists():p.error('output exists or overlaps an input')
    with zipfile.ZipFile(a.pack) as z:
        names=z.namelist()
        if len(set(names))!=len(names) or z.testzip():raise ValueError('Invalid ZIP')
        files={n:z.read(n) for n in names}
    files,m=compact(files,json.loads(a.manifest.read_text()))
    with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
        for n,data in sorted(files.items()):
            info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    a.output_manifest.write_text(json.dumps(m,separators=(',',':'))+'\n')
    print(f"Experimental compact export: {len(m['parts'])} displays; {sum(p['element_count'] for p in m['parts'])} cuboids")
if __name__=='__main__':main()
