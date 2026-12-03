#!/usr/bin/env python3
"""Find pairwise, rotation-exact static-bone merge opportunities in a CL1000 export.

Checks orientations against every vanilla X/Y/Z element rotation and every
signed 90-degree axis permutation. Potential results still need bounds, pivot,
UV, transparency, animation and client checks. An empty result is not proof
that no other strategy or more complex repartitioning can reduce displays.
"""
import itertools,json,math,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'assets'

def mul(a,b):return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def transpose(a):return tuple(zip(*a))
def rot(axis,angle):
 c=math.cos(math.radians(angle));s=math.sin(math.radians(angle))
 return {'x':((1,0,0),(0,c,-s),(0,s,c)),'y':((c,0,s),(0,1,0),(-s,0,c)),'z':((c,-s,0),(s,c,0),(0,0,1))}[axis]
def euler(angles):return mul(rot('z',angles[2]),mul(rot('y',angles[1]),rot('x',angles[0])))
def determinant(m):return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
def options():
 for perm in itertools.permutations(range(3)):
  for signs in itertools.product((-1,1),repeat=3):
   p=tuple(tuple(signs[j] if perm[j]==i else 0 for j in range(3)) for i in range(3))
   if determinant(p)!=1:continue
   for axis in 'xyz':
    for angle in (0,-22.5,22.5,-45,45):yield mul(rot(axis,angle),p)
OPTIONS=tuple(options())
def supported(matrix):
 return any(max(abs(matrix[i][j]-candidate[i][j]) for i in range(3) for j in range(3))<1e-7 for candidate in OPTIONS)
def rigid_with(a,b):return a==b or {a,b}=={'body','seat_driver'}
def audit(asset):
 manifest=json.loads((asset/'cl1000-cereale-manifest.json').read_text());parts=manifest['parts']
 with zipfile.ZipFile(asset/'cl1000-cereale-parts.zip') as z:
  models={p['item_model']:json.loads(z.read('assets/vehicle/models/item/'+p['item_model'].split(':')[1]+'.json')) for p in parts}
 result=[]
 for a in parts:
  ra=euler(a['rotation_degrees_xyz']);source=models[a['item_model']]
  for b in parts:
   if a is b or not rigid_with(a['bone'],b['bone']):continue
   relative=mul(transpose(euler(b['rotation_degrees_xyz'])),ra)
   orientations=[]
   for element in source['elements']:
    r=element.get('rotation')
    if r and r.get('rescale',False):break
    orientations.append(mul(relative,rot(r['axis'],r['angle'])) if r else relative)
   else:
    if all(supported(o) for o in orientations):result.append((a['item_model'],b['item_model']))
 return result
def redistribution(asset):
 """Map each source to target lists for its cuboids, orientation-only."""
 manifest=json.loads((asset/'cl1000-cereale-manifest.json').read_text());parts=manifest['parts']
 with zipfile.ZipFile(asset/'cl1000-cereale-parts.zip') as z:
  models={p['item_model']:json.loads(z.read('assets/vehicle/models/item/'+p['item_model'].split(':')[1]+'.json')) for p in parts}
 result={}
 for source in parts:
  poses=[]
  for element in models[source['item_model']]['elements']:
   r=element.get('rotation')
   if r and r.get('rescale',False):poses.append([]);continue
   matrix=euler(source['rotation_degrees_xyz'])
   if r:matrix=mul(matrix,rot(r['axis'],r['angle']))
   poses.append([target['item_model'] for target in parts if target is not source and rigid_with(source['bone'],target['bone'])
                 and supported(mul(transpose(euler(target['rotation_degrees_xyz'])),matrix))])
  result[source['item_model']]=poses
 return result
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('asset',nargs='?',type=Path,default=ROOT/'experimental-nested-merges');args=parser.parse_args()
 matches=audit(args.asset)
 print(f'{len(matches)} candidate directed merges in {args.asset}:')
 for a,b in matches:print(a,'->',b)
 candidates=redistribution(args.asset)
 for name,choices in candidates.items():
  available=sum(bool(c) for c in choices)
  if available:print(f'{name}: {available}/{len(choices)} cubes have an existing compatible target')
 print('Orientation-only scan; not proof of impossibility or client safety.')
