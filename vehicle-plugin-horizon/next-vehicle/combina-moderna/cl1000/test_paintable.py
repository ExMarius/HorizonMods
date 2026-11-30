#!/usr/bin/env python3
"""Offline checks: not a replacement for Minecraft tint/render testing."""
import copy, io, json, unittest, zipfile
from pathlib import Path
from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parent/'assets'

class PaintAssetsTest(unittest.TestCase):
 def test_original_assets_are_preserved(self):
  with zipfile.ZipFile(ROOT/'experimental-exact-hybrid/cl1000-cereale-parts.zip') as old, zipfile.ZipFile(ROOT/'cl1000-cereale-parts.zip') as new:
   for n in old.namelist():self.assertEqual(old.read(n),new.read(n),n)
 def test_masks_change_red_only(self):
  with zipfile.ZipFile(ROOT/'cl1000-cereale-parts.zip') as z:
   def image(i):return Image.open(io.BytesIO(z.read(f'assets/vehicle/textures/item/combina/cereale/t{i}.png'))).convert('RGBA')
   for i in (0,1):
    original,base,paint=image(i),image(i+2),image(i+4)
    self.assertEqual(original.size,base.size); self.assertEqual(original.size,paint.size)
    for (r,g,b,a),p,q in zip(original.getdata(),base.getdata(),paint.getdata()):
     is_red=a>0 and r>65 and r>g*1.6 and r>b*1.6
     if is_red:
      self.assertEqual((0,0,0,0),p)
      shade=min(255,round(r*255/203));self.assertEqual((shade,shade,shade,a),q)
     else:self.assertEqual((r,g,b,a),p);self.assertEqual((0,0,0,0),q)
 def test_paint_models_keep_geometry_and_untinted_faces(self):
  manifest=json.loads((ROOT/'cl1000-cereale-manifest.json').read_text())
  with zipfile.ZipFile(ROOT/'cl1000-cereale-parts.zip') as z:
   for part in manifest['parts']:
    name=part['item_model'].split(':')[1]
    def model(n):return json.loads(z.read('assets/vehicle/models/item/'+n+'.json'))
    original=model(name);base=model(name+'_paint_base')
    self.assertEqual(original['elements'],base['elements'],name)
    self.assertEqual(original['display'],base['display'],name)
    layers=json.loads(z.read('assets/vehicle/items/'+name+'_paint.json'))['model']['models']
    self.assertEqual(layers[0]['model'],'vehicle:item/'+name+'_paint_base')
    if len(layers)==2:
     self.assertEqual(layers[1]['tints'][0]['type'],'minecraft:dye')
     overlay=model(name+'_paint_overlay');self.assertEqual(overlay['display'],original['display'])
     # Each overlay element is an unchanged original cuboid with a subset of
     # its faces, plus tintindex=0; no moved or extra geometry is introduced.
     for elem in overlay['elements']:
      geometry={k:v for k,v in elem.items() if k!='faces'}
      candidates=[e for e in original['elements'] if {k:v for k,v in e.items() if k!='faces'}==geometry]
      self.assertTrue(candidates,name)
      for face_key,face in elem['faces'].items():
       plain=copy.deepcopy(face);self.assertEqual(0,plain.pop('tintindex'))
       self.assertTrue(any(e['faces'].get(face_key)==plain for e in candidates),name)
   self.assertEqual(35,len(manifest['parts']))
if __name__=='__main__':unittest.main()
