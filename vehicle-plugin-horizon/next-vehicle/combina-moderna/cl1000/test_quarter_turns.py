#!/usr/bin/env python3
"""Corner, UV mapping, rotations and asset invariants; not Minecraft rendering."""
import copy,itertools,json,math,unittest,zipfile
from pathlib import Path
from build_quarter_turns import PAIRS,path,itempath
from generate_paper_parts import generate
ROOT=Path(__file__).resolve().parent/'assets'; OLD=ROOT/'experimental-exact-pairs';NEW=ROOT/'experimental-quarter-turns'
MAP={'north':('up',180),'south':('down',0),'east':('east',270),'west':('west',90),'up':('south',0),'down':('north',180)}
def rx(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return x,c*y-s*z,s*y+c*z
def ry(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x+s*z,y,-s*x+c*z
def rz(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x-s*y,s*x+c*y,z
def rotation(p,angles):return rz(ry(rx(p,angles[0]),angles[1]),angles[2])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def corners(e):return itertools.product(*zip(e['from'],e['to']))
class ExactQuarterTests(unittest.TestCase):
 def test_merged_geometry_uv_and_unchanged_parts(self):
  old=json.loads((OLD/'cl1000-cereale-manifest.json').read_text());new=json.loads((NEW/'cl1000-cereale-manifest.json').read_text())
  self.assertEqual(29,len(old['parts']));self.assertEqual(26,len(new['parts']));self.assertEqual(453,sum(p['element_count'] for p in new['parts']))
  self.assertEqual(new,json.loads((ROOT/'cl1000-cereale-manifest.json').read_text()))
  self.assertEqual(generate(new),(ROOT.parents[3]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java').read_text())
  with zipfile.ZipFile(OLD/'cl1000-cereale-parts.zip') as before,zipfile.ZipFile(NEW/'cl1000-cereale-parts.zip') as after:
   removed={v for src,_,_,_ in PAIRS for v in (path(src),itempath(src))};modified={path(dst) for _,dst,_,_ in PAIRS}
   self.assertEqual(set(before.namelist())-removed,set(after.namelist()))
   for n in set(after.namelist())-modified:self.assertEqual(before.read(n),after.read(n),n)
   checked=0
   for src,dst,angle,quarter in PAIRS:
    a=next(p for p in old['parts'] if p['item_model'].endswith('_'+src));b=next(p for p in old['parts'] if p['item_model'].endswith('_'+dst))
    self.assertEqual(a['bone'],b['bone']);self.assertEqual(a['pivot'],b['pivot'])
    oldmodel=json.loads(before.read(path(src)));dstmodel=json.loads(before.read(path(dst)));newmodel=json.loads(after.read(path(dst)))
    self.assertEqual(dstmodel['elements'],newmodel['elements'][:len(dstmodel['elements'])]);added=newmodel['elements'][len(dstmodel['elements']):]
    self.assertEqual(len(oldmodel['elements']),len(added))
    for original,merged in zip(oldmodel['elements'],added):
     checked+=1;r=merged['rotation'];self.assertEqual('x',r['axis']);self.assertEqual(angle,r['angle']);self.assertFalse(r['rescale'])
     self.assertTrue(all(-16<=v<=32 for v in merged['from']+merged['to']+r['origin']))
     faces={}
     for name,face in original['faces'].items():
      newname,offset=MAP[name] if quarter else (name,0); f=copy.deepcopy(face);degrees=(f.get('rotation',0)+offset)%360
      if degrees:f['rotation']=degrees
      else:f.pop('rotation',None)
      faces[newname]=f
     self.assertEqual(faces,merged['faces'])
     # Compare every corner with the closest rotated candidate; the exact
     # quarter turn permutes corner ordering as well as the six UV faces.
     for vertex in corners(original):
      expected=rotation(sub(vertex,(8,8,8)),a['rotation_degrees_xyz'])
      candidates=[rotation(sub(add(r['origin'],rx(sub(point,r['origin']),r['angle'])),(8,8,8)),b['rotation_degrees_xyz']) for point in corners(merged)]
      actual=min(candidates,key=lambda p:sum((x-y)**2 for x,y in zip(expected,p)))
      for header,yaw,chassis in itertools.product((-16,0),(0,47,180),(-8,0,9)):
       x=ry(rx(rx(expected,header),chassis),yaw);y=ry(rx(rx(actual,header),chassis),yaw)
       for u,v in zip(x,y):self.assertAlmostEqual(u,v,places=10)
   self.assertEqual(50,checked)
if __name__=='__main__':unittest.main()
