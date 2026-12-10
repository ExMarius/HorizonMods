#!/usr/bin/env python3
"""Merge one non-spinning header cube into its header parent, without rounding.

The 35-display approved source remains untouched. This makes a deterministic
34-display candidate using only standard-library Python; client review is still
required to validate Minecraft's transform/render convention.
"""
import copy, json, math, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
SOURCE = ASSETS / 'experimental-exact-hybrid'
TARGET = ASSETS / 'experimental-fixed-header'
HEADER = 'combina_cereale_0048'
FIXED = 'combina_cereale_0064'

def modelpath(name): return f'assets/vehicle/models/item/{name}.json'
def itempath(name): return f'assets/vehicle/items/{name}.json'
def encoded(obj): return json.dumps(obj, separators=(',', ':')).encode()

def build():
    manifest = json.loads((SOURCE/'cl1000-cereale-manifest.json').read_text())
    with zipfile.ZipFile(SOURCE/'cl1000-cereale-parts.zip') as z:
        files = {name:z.read(name) for name in z.namelist()}
    parent = next(p for p in manifest['parts'] if p['item_model'] == 'vehicle:'+HEADER)
    child = next(p for p in manifest['parts'] if p['item_model'] == 'vehicle:'+FIXED)
    assert parent['bone']=='header_assembly' and parent['rotation_degrees_xyz']==[0,0,0]
    assert child['bone']=='intake_auger' and child['rotation_degrees_xyz']==[45,0,0]
    base = json.loads(files[modelpath(HEADER)]); src = json.loads(files[modelpath(FIXED)])
    assert base['display']==src['display'] and base['textures']==src['textures']
    assert len(src['elements']) == 1 and 'rotation' not in src['elements'][0]
    source = src['elements'][0]; element = copy.deepcopy(source)
    # Model coordinates are 1/8 of Blockbench bone coordinates. The rig's
    # right Y180 and the client item-display Y180 cancel, as in the 35-export.
    delta = [(a-b)/child['display_scale'] for a,b in zip(child['pivot'],parent['pivot'])]
    center = [(a+b)/2-8 for a,b in zip(source['from'],source['to'])]
    c=math.cos(math.pi/4);s=math.sin(math.pi/4)
    rotated=[center[0], c*center[1]-s*center[2], s*center[1]+c*center[2]]
    offset=[delta[i]+rotated[i]-center[i] for i in range(3)]
    element['from']=[source['from'][i]+offset[i] for i in range(3)]
    element['to']=[source['to'][i]+offset[i] for i in range(3)]
    element['rotation']={'origin':[8+delta[i]+rotated[i] for i in range(3)], 'axis':'x','angle':45,'rescale':False}
    assert all(-16<=v<=32 for v in element['from']+element['to']+element['rotation']['origin'])
    base['elements'].append(element);parent['element_count']+=1;manifest['parts'].remove(child)
    manifest['notes'] += ' Fixed intake cube merged into header without rounding; client verification required.'
    files[modelpath(HEADER)]=encoded(base);del files[modelpath(FIXED)];del files[itempath(FIXED)]
    TARGET.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(TARGET/'cl1000-cereale-parts.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    (TARGET/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
    (ASSETS/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
    print('34 displays; one fixed header cube merged, 453 total; check in Minecraft.')
if __name__ == '__main__': build()
