#!/usr/bin/env python3
"""Merge three same-pivot displays using exact vanilla rotations.

For the two 67.5-degree relative rotations, Rx(67.5)=Rx(-22.5) Rx(90).
The exact signed-axis permutation is baked into cuboid bounds and face UV
orientation; it does not approximate rotation or move the cuboid corners.
Approved 29-display assets are unchanged; a Minecraft client must validate it.
"""
import copy,itertools,json,math,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent;ASSETS=ROOT/'assets';SOURCE=ASSETS/'experimental-exact-pairs';TARGET=ASSETS/'experimental-quarter-turns'
PAIRS=[('0040','0043',-22.5,0),('0035','0034',-22.5,90),('0057','0058',-22.5,90)]
FACES={'north':((0,0,-1),(-1,0,0),(0,-1,0)),'south':((0,0,1),(1,0,0),(0,-1,0)),
       'east':((1,0,0),(0,0,-1),(0,-1,0)),'west':((-1,0,0),(0,0,1),(0,-1,0)),
       'up':((0,1,0),(1,0,0),(0,0,1)),'down':((0,-1,0),(1,0,0),(0,0,-1))}
TURNS={(1,0,0,1):0,(0,-1,1,0):90,(-1,0,0,-1):180,(0,1,-1,0):270}
def quarter(v,degree):
 x,y,z=v
 return (x,y,z) if degree==0 else (x,-z,y)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def remap(faces,degree):
 result={}
 for name,face in faces.items():
  normal,u,v=FACES[name];newnormal=quarter(normal,degree)
  new=next(n for n,(normal,_,_) in FACES.items() if normal==newnormal)
  _,new_u,new_v=FACES[new];pu=quarter(u,degree);pv=quarter(v,degree)
  transform=(dot(new_u,pu),dot(new_u,pv),dot(new_v,pu),dot(new_v,pv))
  item=copy.deepcopy(face);rotation=(item.get('rotation',0)+TURNS[transform])%360
  if rotation:item['rotation']=rotation
  else:item.pop('rotation',None)
  result[new]=item
 return result
def rx(p,deg):
 x,y,z=p;a=math.radians(deg);c=math.cos(a);s=math.sin(a);return x,c*y-s*z,s*y+c*z
def path(n):return f'assets/vehicle/models/item/combina_cereale_{n}.json'
def itempath(n):return f'assets/vehicle/items/combina_cereale_{n}.json'
def encoded(x):return json.dumps(x,separators=(',',':')).encode()
def build():
 manifest=json.loads((SOURCE/'cl1000-cereale-manifest.json').read_text())
 with zipfile.ZipFile(SOURCE/'cl1000-cereale-parts.zip') as z:files={n:z.read(n) for n in z.namelist()}
 for src,dst,angle,quarter_angle in PAIRS:
  a=next(p for p in manifest['parts'] if p['item_model'].endswith('_'+src));b=next(p for p in manifest['parts'] if p['item_model'].endswith('_'+dst))
  assert a['bone']==b['bone'] and a['pivot']==b['pivot'] and a['display_scale']==b['display_scale']
  assert a['rotation_degrees_xyz'][1:]==b['rotation_degrees_xyz'][1:]
  assert a['rotation_degrees_xyz'][0]-b['rotation_degrees_xyz'][0]==angle+quarter_angle
  source=json.loads(files[path(src)]);target=json.loads(files[path(dst)])
  assert source['display']==target['display'] and source['textures']==target['textures']
  for e in source['elements']:
   assert 'rotation' not in e
   center=tuple((a+b)/2-8 for a,b in zip(e['from'],e['to']))
   pivot=rx(center,angle+quarter_angle)
   offsets=[quarter(tuple(c-8-center[i] for i,c in enumerate(corner)),quarter_angle) for corner in itertools.product(*zip(e['from'],e['to']))]
   lo=[min(x[i] for x in offsets)+8+pivot[i] for i in range(3)];hi=[max(x[i] for x in offsets)+8+pivot[i] for i in range(3)]
   element=copy.deepcopy(e);element['from']=lo;element['to']=hi;element['faces']=remap(e['faces'],quarter_angle)
   element['rotation']={'origin':[8+x for x in pivot],'axis':'x','angle':angle,'rescale':False}
   assert all(-16<=v<=32 for v in lo+hi+element['rotation']['origin'])
   target['elements'].append(element)
  b['element_count']+=a['element_count'];manifest['parts'].remove(a)
  files[path(dst)]=encoded(target);del files[path(src)];del files[itempath(src)]
 manifest['notes']+=' Exact quarter-turn rotation pairs; Minecraft client validation required.'
 TARGET.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(TARGET/'cl1000-cereale-parts.zip','w',zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
 (TARGET/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
 (ASSETS/'cl1000-cereale-manifest.json').write_text(encoded(manifest).decode()+'\n')
 print(len(manifest['parts']),'displays; cuboids',sum(p['element_count'] for p in manifest['parts']))
if __name__=='__main__':build()
