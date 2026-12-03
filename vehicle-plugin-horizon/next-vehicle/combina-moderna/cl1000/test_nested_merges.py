#!/usr/bin/env python3
"""Tests unchanged assets, full pivot/rotation geometry and UVs, not client rendering."""
import copy,itertools,json,math,unittest,zipfile
from pathlib import Path
from build_nested_merges import PAIRS,path,itempath
from generate_paper_parts import generate
ROOT=Path(__file__).resolve().parent/'assets';OLD=ROOT/'experimental-quarter-turns';NEW=ROOT/'experimental-nested-merges'
MINUS90={'north':('down',180),'south':('up',0),'east':('east',90),'west':('west',270),'up':('north',180),'down':('south',0)}
def rx(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return x,c*y-s*z,s*y+c*z
def ry(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x+s*z,y,-s*x+c*z
def rz(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x-s*y,s*x+c*y,z
def rotate(p,a):return rz(ry(rx(p,a[0]),a[1]),a[2])
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def corners(e):return itertools.product(*zip(e['from'],e['to']))
def element_point(v,e):
 r=e.get('rotation')
 if r:v=add(r['origin'],rx(sub(v,r['origin']),r['angle']))
 return sub(v,(8,8,8))
class NestedMergeTest(unittest.TestCase):
 def test_exact_geometry_uv_and_backup(self):
  old=json.loads((OLD/'cl1000-cereale-manifest.json').read_text());new=json.loads((NEW/'cl1000-cereale-manifest.json').read_text())
  self.assertEqual(26,len(old['parts']));self.assertEqual(22,len(new['parts']));self.assertEqual(453,sum(p['element_count'] for p in new['parts']))
  self.assertEqual(new,json.loads((ROOT/'cl1000-cereale-manifest.json').read_text()))
  self.assertEqual(generate(new),(ROOT.parents[3]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java').read_text())
  with zipfile.ZipFile(OLD/'cl1000-cereale-parts.zip') as before,zipfile.ZipFile(NEW/'cl1000-cereale-parts.zip') as after:
   removed={n for src,_ in PAIRS for n in (path(src),itempath(src))};changed={path(dst) for _,dst in PAIRS}
   self.assertEqual(set(before.namelist())-removed,set(after.namelist()))
   for n in set(after.namelist())-changed:self.assertEqual(before.read(n),after.read(n),n)
   checked=0
   for src,dst in PAIRS:
    a=next(p for p in old['parts'] if p['item_model'].endswith('_'+src));b=next(p for p in old['parts'] if p['item_model'].endswith('_'+dst))
    source=json.loads(before.read(path(src)));target=json.loads(before.read(path(dst)));output=json.loads(after.read(path(dst)))
    self.assertEqual(target['elements'],output['elements'][:len(target['elements'])]);converted=output['elements'][len(target['elements']):]
    self.assertEqual(len(source['elements']),len(converted))
    for orig,merged in zip(source['elements'],converted):
     checked+=1;inner=orig.get('rotation',{}).get('angle',0);total=a['rotation_degrees_xyz'][0]-b['rotation_degrees_xyz'][0]+inner
     angle=merged.get('rotation',{}).get('angle',0);turns=(total-angle)/90
     self.assertIn(turns,(0,-1));face_map={}
     for name,face in orig['faces'].items():
      newname,off=MINUS90[name] if turns==-1 else (name,0);face=copy.deepcopy(face);rot=(face.get('rotation',0)+off)%360
      if rot:face['rotation']=rot
      else:face.pop('rotation',None)
      face_map[newname]=face
     self.assertEqual(face_map,merged['faces'])
     # Apply the source element's rotation, its part rotation and distinct
     # pivot; then compare with the new parent's full pose for every corner.
     for pt in corners(orig):
      expected=add(tuple(x/8 for x in a['pivot']),rotate(element_point(pt,orig),a['rotation_degrees_xyz']))
      candidates=[add(tuple(x/8 for x in b['pivot']),rotate(element_point(q,merged),b['rotation_degrees_xyz'])) for q in corners(merged)]
      actual=min(candidates,key=lambda p:sum((u-v)**2 for u,v in zip(expected,p)))
      for header,yaw,chassis in itertools.product((-16,0),(0,47,180),(-8,0,9)):
       # Header rotates around its own pivot. Both models share that pivot;
       # seat/body models instead only receive the common chassis motion.
       if a['bone']=='header_assembly':
        pivot=tuple(x/8 for x in a['pivot']);x=add(pivot,rx(sub(expected,pivot),header));y=add(pivot,rx(sub(actual,pivot),header))
       else:x,y=expected,actual
       x=ry(rx(x,chassis),yaw);y=ry(rx(y,chassis),yaw)
       for u,v in zip(x,y):self.assertAlmostEqual(u,v,places=10)
   self.assertEqual(12,checked)
if __name__=='__main__':unittest.main()
