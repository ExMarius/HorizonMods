#!/usr/bin/env python3
"""Check all corners, UVs, motions and unmodified assets; not a client test."""
import itertools, json, math, unittest, zipfile
from generate_paper_parts import generate
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'assets'
SOURCE=ROOT/'experimental-exact-hybrid'
TARGET=ROOT/'experimental-fixed-header'
HEADER='assets/vehicle/models/item/combina_cereale_0048.json'
CHILD='assets/vehicle/models/item/combina_cereale_0064.json'
ITEM='assets/vehicle/items/combina_cereale_0064.json'

def rotate_x(v,deg):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a);x,y,z=v;return (x,c*y-s*z,s*y+c*z)
def rotate_y(v,deg):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a);x,y,z=v;return (c*x+s*z,y,-s*x+c*z)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
class FixedHeader(unittest.TestCase):
 def test_unchanged_assets_and_exact_transform(self):
  oldmanifest=json.loads((SOURCE/'cl1000-cereale-manifest.json').read_text())
  newmanifest=json.loads((TARGET/'cl1000-cereale-manifest.json').read_text())
  self.assertEqual(34,len(newmanifest['parts']));self.assertEqual(453,sum(p['element_count'] for p in newmanifest['parts']))
  self.assertEqual(newmanifest,json.loads((ROOT/'cl1000-cereale-manifest.json').read_text()))
  java=ROOT.parents[3]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java'
  self.assertEqual(generate(newmanifest), java.read_text())
  parent=next(p for p in oldmanifest['parts'] if p['item_model']=='vehicle:combina_cereale_0048')
  child=next(p for p in oldmanifest['parts'] if p['item_model']=='vehicle:combina_cereale_0064')
  delta=tuple((a-b)/8 for a,b in zip(child['pivot'],parent['pivot']))
  with zipfile.ZipFile(SOURCE/'cl1000-cereale-parts.zip') as old, zipfile.ZipFile(TARGET/'cl1000-cereale-parts.zip') as new:
   self.assertEqual(set(old.namelist())-{CHILD,ITEM},set(new.namelist()))
   for name in new.namelist():
    if name!=HEADER:self.assertEqual(old.read(name),new.read(name),name)
   before=json.loads(old.read(HEADER));after=json.loads(new.read(HEADER));childmodel=json.loads(old.read(CHILD))
   self.assertEqual(before['elements'],after['elements'][:-1]);before.pop('elements');after.pop('elements');self.assertEqual(before,after)
   original=childmodel['elements'][0];merged=json.loads(new.read(HEADER))['elements'][-1]
   self.assertEqual(original['faces'],merged['faces']);self.assertEqual(merged['rotation']['axis'],'x');self.assertEqual(merged['rotation']['angle'],45)
   # For every matching corner preserve local position and orientation after
   # the child's 45 degree rotation and relative pivot; applying the shared
   # header, chassis and yaw must retain equality for raised and lowered poses.
   origin=merged['rotation']['origin']
   for flags in itertools.product((0,1),repeat=3):
    oldpt=tuple(original['to' if flags[i] else 'from'][i] for i in range(3))
    newpt=tuple(merged['to' if flags[i] else 'from'][i] for i in range(3))
    expected=add(delta,rotate_x(sub(oldpt,(8,8,8)),45))
    actual=sub(add(origin,rotate_x(sub(newpt,origin),45)),(8,8,8))
    for header,yaw,chassis in itertools.product((-16,0),(0,47,180),(-8,0,9)):
     x=rotate_y(rotate_x(rotate_x(expected,header),chassis),yaw)
     y=rotate_y(rotate_x(rotate_x(actual,header),chassis),yaw)
     for a,b in zip(x,y):self.assertAlmostEqual(a,b,places=11)
if __name__=='__main__':unittest.main()
