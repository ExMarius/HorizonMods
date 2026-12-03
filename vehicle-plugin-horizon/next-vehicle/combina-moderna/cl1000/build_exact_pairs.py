#!/usr/bin/env python3
"""Merge co-moving CL1000 displays only where relative rotation is vanilla-exact.

Preserves the approved 34-display source; per-element faces/UVs are unchanged.
Native x rotations are multiples of 22.5 degrees. Test in Minecraft before
assuming renderer convention and animation match the mathematical model.
"""
import copy, json, math, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'; SOURCE=ASSETS/'experimental-fixed-header'; TARGET=ASSETS/'experimental-exact-pairs'
# Each (source, target) has the same bone, pivot, Y/Z rotation; the X
# difference is supported by vanilla per-element rotation (no rounding).
PAIRS=[('0000','0001'),('0004','0003'),('0033','0043'),('0052','0053'),('0055','0054')]
def path(n):return f'assets/vehicle/models/item/combina_cereale_{n}.json'
def item(n):return f'assets/vehicle/items/combina_cereale_{n}.json'
def encode(obj):return json.dumps(obj,separators=(',',':')).encode()
def rotate_x(p,deg):
 x,y,z=p;angle=math.radians(deg);c=math.cos(angle);s=math.sin(angle)
 return (x,c*y-s*z,s*y+c*z)
def build():
 manifest=json.loads((SOURCE/'cl1000-cereale-manifest.json').read_text())
 with zipfile.ZipFile(SOURCE/'cl1000-cereale-parts.zip') as z: files={n:z.read(n) for n in z.namelist()}
 for old,new in PAIRS:
  src=next(p for p in manifest['parts'] if p['item_model']=='vehicle:combina_cereale_'+old)
  dst=next(p for p in manifest['parts'] if p['item_model']=='vehicle:combina_cereale_'+new)
  assert src['bone']==dst['bone'] and src['pivot']==dst['pivot'] and src['display_scale']==dst['display_scale']
  assert src['rotation_degrees_xyz'][1:]==dst['rotation_degrees_xyz'][1:]
  angle=src['rotation_degrees_xyz'][0]-dst['rotation_degrees_xyz'][0]
  assert angle in (-45,-22.5,22.5,45)
  source=json.loads(files[path(old)]);target=json.loads(files[path(new)])
  assert source['display']==target['display'] and source['textures']==target['textures']
  for e in source['elements']:
   assert 'rotation' not in e
   center=tuple((a+b)/2-8 for a,b in zip(e['from'],e['to']))
   turned=rotate_x(center,angle);offset=tuple(b-a for a,b in zip(center,turned));el=copy.deepcopy(e)
   el['from']=[x+d for x,d in zip(e['from'],offset)]
   el['to']=[x+d for x,d in zip(e['to'],offset)]
   el['rotation']={'origin':[8+x for x in turned], 'axis':'x', 'angle':angle, 'rescale':False}
   assert all(-16<=v<=32 for v in el['from']+el['to']+el['rotation']['origin'])
   target['elements'].append(el)
  dst['element_count']+=src['element_count'];manifest['parts'].remove(src)
  files[path(new)]=encode(target);del files[path(old)];del files[item(old)]
 manifest['notes']+=' Exact relative-rotation pairs; Minecraft client check required.'
 TARGET.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(TARGET/'cl1000-cereale-parts.zip','w',zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
 (TARGET/'cl1000-cereale-manifest.json').write_text(encode(manifest).decode()+'\n')
 (ASSETS/'cl1000-cereale-manifest.json').write_text(encode(manifest).decode()+'\n')
 print(f"{len(manifest['parts'])} displays, {sum(p['element_count'] for p in manifest['parts'])} cubes; Minecraft validation required")
if __name__=='__main__':build()
