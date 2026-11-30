#!/usr/bin/env python3
"""Regression tests for exact pair grouping, not a Minecraft rendering test."""
import itertools,json,math,unittest,zipfile
from pathlib import Path
from build_exact_pairs import PAIRS,path,item
from generate_paper_parts import generate
ROOT=Path(__file__).resolve().parent/'assets';OLD=ROOT/'experimental-fixed-header';NEW=ROOT/'experimental-exact-pairs'
def rx(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return x,c*y-s*z,s*y+c*z
def ry(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x+s*z,y,-s*x+c*z
def rz(p,a):
 x,y,z=p;c=math.cos(math.radians(a));s=math.sin(math.radians(a));return c*x-s*y,s*x+c*y,z
def rot(p,angles):return rz(ry(rx(p,angles[0]),angles[1]),angles[2])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
class ExactPairsTest(unittest.TestCase):
 def test_preserves_geometry_uv_and_other_files(self):
  old=json.loads((OLD/'cl1000-cereale-manifest.json').read_text());new=json.loads((NEW/'cl1000-cereale-manifest.json').read_text())
  self.assertEqual(34,len(old['parts']));self.assertEqual(29,len(new['parts']));self.assertEqual(453,sum(p['element_count'] for p in new['parts']))
  self.assertEqual(new,json.loads((ROOT/'cl1000-cereale-manifest.json').read_text()))
  self.assertEqual(generate(new),(ROOT.parents[3]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java').read_text())
  with zipfile.ZipFile(OLD/'cl1000-cereale-parts.zip') as before, zipfile.ZipFile(NEW/'cl1000-cereale-parts.zip') as after:
   removed={n for src,_ in PAIRS for n in (path(src),item(src))};modified={path(dst) for _,dst in PAIRS}
   self.assertEqual(set(before.namelist())-removed,set(after.namelist()))
   for n in set(after.namelist())-modified:self.assertEqual(before.read(n),after.read(n),n)
   checked=0
   for src,dst in PAIRS:
    a=next(p for p in old['parts'] if p['item_model'].endswith('_'+src));b=next(p for p in old['parts'] if p['item_model'].endswith('_'+dst))
    self.assertEqual(a['bone'],b['bone']);self.assertEqual(a['pivot'],b['pivot'])
    model_src=json.loads(before.read(path(src)));model_dst=json.loads(before.read(path(dst)));result=json.loads(after.read(path(dst)))
    self.assertEqual(model_dst['elements'],result['elements'][:len(model_dst['elements'])])
    expected_tail=result['elements'][len(model_dst['elements']):];self.assertEqual(len(model_src['elements']),len(expected_tail))
    for orig,merged in zip(model_src['elements'],expected_tail):
     checked+=1;self.assertEqual(orig['faces'],merged['faces'])
     r=merged['rotation'];self.assertEqual('x',r['axis']);self.assertFalse(r['rescale']);self.assertIn(r['angle'],(-45,-22.5,22.5,45))
     self.assertTrue(all(-16<=v<=32 for v in merged['from']+merged['to']+r['origin']))
     for flags in itertools.product((0,1),repeat=3):
      p=tuple(orig['to' if flags[i] else 'from'][i] for i in range(3));q=tuple(merged['to' if flags[i] else 'from'][i] for i in range(3))
      expected=rot(sub(p,(8,8,8)),a['rotation_degrees_xyz'])
      actual=rot(sub(add(r['origin'],rx(sub(q,r['origin']),r['angle'])),(8,8,8)),b['rotation_degrees_xyz'])
      # Same shared bone motion applies after each part rotation.
      for header,yaw,chassis in itertools.product((-16,0),(0,47,180),(-8,0,9)):
       expected_global=ry(rx(rx(expected,header),chassis),yaw);actual_global=ry(rx(rx(actual,header),chassis),yaw)
       for x,y in zip(expected_global,actual_global):self.assertAlmostEqual(x,y,places=11)
   self.assertEqual(10,checked)
if __name__=='__main__':unittest.main()
