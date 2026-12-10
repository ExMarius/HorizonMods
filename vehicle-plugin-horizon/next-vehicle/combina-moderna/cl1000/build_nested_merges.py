#!/usr/bin/env python3
"""Further exact merges including fixed steering-wheel parts and nested cubes.

Two displays with the same bone are merged with their existing X rotations
composed exactly. Two static seat/steering displays are merged into body
models, preserving their pivot offset. The approved 26-display pack stays
untouched. This is not a substitute for checking Minecraft rendering.
"""
import copy,itertools,json,math,zipfile
from pathlib import Path
from build_quarter_turns import FACES,TURNS,dot,rx,path,itempath,encoded
ROOT=Path(__file__).resolve().parent;ASSETS=ROOT/'assets';SOURCE=ASSETS/'experimental-quarter-turns';TARGET=ASSETS/'experimental-nested-merges'
PAIRS=[('0001','0003'),('0053','0054'),('0094','0005'),('0095','0006')]
def permute(v,turns):
 x,y,z=v
 for _ in range(turns%4):y,z=-z,y
 return (x,y,z)
def remap(faces,turns):
 result={}
 for name,face in faces.items():
  normal,u,v=FACES[name];normal=permute(normal,turns)
  target=next(n for n,(normal2,_,_) in FACES.items() if normal==normal2)
  _,tu,tv=FACES[target];u=permute(u,turns);v=permute(v,turns)
  transform=dot(tu,u),dot(tu,v),dot(tv,u),dot(tv,v)
  out=copy.deepcopy(face);rot=(face.get('rotation',0)+TURNS[transform])%360
  if rot:out['rotation']=rot
  else:out.pop('rotation',None)
  result[target]=out
 return result
def decompose(angle):
 for turns in (0,1,-1,2):
  native=angle-turns*90
  if native in (0,-22.5,22.5,-45,45):return native,turns
 raise ValueError('Cannot preserve rotation '+str(angle))
def build():
 manifest=json.loads((SOURCE/'cl1000-cereale-manifest.json').read_text())
 with zipfile.ZipFile(SOURCE/'cl1000-cereale-parts.zip') as z:files={n:z.read(n) for n in z.namelist()}
 for old,new in PAIRS:
  a=next(p for p in manifest['parts'] if p['item_model'].endswith('_'+old));b=next(p for p in manifest['parts'] if p['item_model'].endswith('_'+new))
  assert a['bone']==b['bone'] or (a['bone']=='seat_driver' and b['bone']=='body')
  assert a['display_scale']==b['display_scale'] and a['rotation_degrees_xyz'][1:]==b['rotation_degrees_xyz'][1:]
  delta=a['rotation_degrees_xyz'][0]-b['rotation_degrees_xyz'][0]
  pivot_delta=tuple((x-y)/a['display_scale'] for x,y in zip(a['pivot'],b['pivot']))
  # Different bone pivots only used for the body's X-axis rotations.
  if a['pivot']!=b['pivot']:
   assert b['rotation_degrees_xyz'][1:]==[0,0]
   pivot_delta=rx(pivot_delta,-b['rotation_degrees_xyz'][0])
  source=json.loads(files[path(old)]);target=json.loads(files[path(new)])
  assert source['textures']==target['textures'] and source['display']==target['display']
  for e in source['elements']:
   nested=e.get('rotation');inner=0 if not nested else nested['angle']
   if nested:assert nested['axis']=='x' and not nested.get('rescale',False)
   native,turns=decompose(delta+inner)
   center=tuple((x+y)/2 for x,y in zip(e['from'],e['to']))
   original_pivot=nested['origin'] if nested else (8,8,8)
   transformed=tuple(v+p for v,p in zip(rx(tuple(c-o for c,o in zip(center,original_pivot)),inner),original_pivot))
   transformed=rx(tuple(v-8 for v in transformed),delta)
   newcenter=tuple(8+x+y for x,y in zip(transformed,pivot_delta))
   offsets=[permute(tuple(x-y for x,y in zip(corner,center)),turns) for corner in itertools.product(*zip(e['from'],e['to']))]
   lo=[min(x[i] for x in offsets)+newcenter[i] for i in range(3)];hi=[max(x[i] for x in offsets)+newcenter[i] for i in range(3)]
   out=copy.deepcopy(e);out['from']=lo;out['to']=hi;out['faces']=remap(e['faces'],turns);out.pop('rotation',None)
   if native:out['rotation']={'origin':list(newcenter),'axis':'x','angle':native,'rescale':False}
   assert all(-16<=v<=32 for v in lo+hi+list(newcenter))
   target['elements'].append(out)
  b['element_count']+=a['element_count'];manifest['parts'].remove(a);files[path(new)]=encoded(target);del files[path(old)];del files[itempath(old)]
 manifest['notes']+=' Exact nested and rigid seat merges; Minecraft client validation required.'
 TARGET.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(TARGET/'cl1000-cereale-parts.zip','w',zipfile.ZIP_DEFLATED) as z:
  for n,data in sorted(files.items()):
   info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
 (TARGET/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
 (ASSETS/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
 print(len(manifest['parts']),'displays;',sum(p['element_count'] for p in manifest['parts']),'cubes')
if __name__=='__main__':build()
