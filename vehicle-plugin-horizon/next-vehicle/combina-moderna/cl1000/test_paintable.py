#!/usr/bin/env python3
"""Offline checks: not a replacement for Minecraft tint/render testing."""
import copy, io, json, math, unittest, zipfile
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parent/'assets'

class PaintAssetsTest(unittest.TestCase):
 def test_original_assets_are_preserved(self):
  with zipfile.ZipFile(ROOT/'experimental-quarter-turns/cl1000-cereale-parts.zip') as old, zipfile.ZipFile(ROOT/'cl1000-cereale-parts.zip') as new:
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
 def test_paint_models_keep_geometry_and_color_only_red(self):
  manifest=json.loads((ROOT/'cl1000-cereale-manifest.json').read_text())
  with zipfile.ZipFile(ROOT/'cl1000-cereale-parts.zip') as z:
   def image(i):return Image.open(io.BytesIO(z.read(f'assets/vehicle/textures/item/combina/cereale/t{i}.png'))).convert('RGBA')
   original_images=[image(i) for i in (0,1)]
   counts={'plain':0,'red_only':0,'mixed':0}
   for part in manifest['parts']:
    name=part['item_model'].split(':')[1]
    def model(n):return json.loads(z.read('assets/vehicle/models/item/'+n+'.json'))
    original=model(name);base=model(name+'_paint_base')
    self.assertEqual(original['display'],base['display'],name)
    self.assertEqual(len(original['elements']),len(base['elements']))
    layers=json.loads(z.read('assets/vehicle/items/'+name+'_paint.json'))['model']['models']
    self.assertEqual(layers[0]['model'],'vehicle:item/'+name+'_paint_base')
    self.assertEqual(layers[0]['tints'][0]['type'],'minecraft:dye')
    expected_overlay=[]
    for src,dst in zip(original['elements'],base['elements']):
     self.assertEqual({k:v for k,v in src.items() if k!='faces'}, {k:v for k,v in dst.items() if k!='faces'})
     self.assertEqual(src['faces'].keys(),dst['faces'].keys())
     extra=copy.deepcopy(src);extra['faces']={}
     for key,face in src['faces'].items():
      i=int(face['texture'][2:]);im=original_images[i];w,h=im.size;u,v,x,y=face['uv']
      bounds=(max(0,math.floor(min(u,x)*w/16)-1),max(0,math.floor(min(v,y)*h/16)-1),min(w,math.ceil(max(u,x)*w/16)+1),min(h,math.ceil(max(v,y)*h/16)+1))
      pixels=im.crop(bounds).getdata()
      red=other=False
      for r,g,b,a in pixels:
       if a:
        if r>65 and r>g*1.6 and r>b*1.6:red=True
        else:other=True
      modified=copy.deepcopy(face)
      if not red:
       counts['plain']+=1;modified['texture']=f'#plain{i}'
      elif not other:
       counts['red_only']+=1;modified['texture']=f'#dye{i}';modified['tintindex']=0
      else:
       counts['mixed']+=1;modified['texture']=f'#masked{i}'
       extra['faces'][key]=copy.deepcopy(face);extra['faces'][key]['tintindex']=0
      self.assertEqual(modified,dst['faces'][key],name)
     if extra['faces']:expected_overlay.append(extra)
    self.assertEqual(len(layers), 2 if expected_overlay else 1)
    if expected_overlay:
     self.assertEqual(layers[1]['tints'][0]['type'],'minecraft:dye')
     overlay=model(name+'_paint_overlay');self.assertEqual(overlay['display'],original['display'])
     self.assertEqual(overlay['elements'],expected_overlay)
   self.assertEqual(26,len(manifest['parts']))
   # Previously every face containing red received a duplicate quad.
   self.assertEqual({'plain':988,'red_only':369,'mixed':1361},counts)
if __name__=='__main__':unittest.main()
