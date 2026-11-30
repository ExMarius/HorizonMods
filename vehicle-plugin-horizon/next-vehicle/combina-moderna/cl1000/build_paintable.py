#!/usr/bin/env python3
"""Add paintable item definitions without touching the approved unpainted models.

Only red pixels use dye; wheels, glass, metal, logos and all other pixels stay
on an untinted mask. Painted items combine two models at the same pose, without
adding ItemDisplay entities. Minecraft client rendering must be checked live.
"""
import copy, io, json, zipfile, math
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
SOURCE=ASSETS/'experimental-exact-hybrid'/'cl1000-cereale-parts.zip'
OUTPUT=ASSETS/'cl1000-cereale-parts.zip'
manifest=json.loads((ASSETS/'cl1000-cereale-manifest.json').read_text())

def red(r,g,b,a):return a>0 and r>65 and r>g*1.6 and r>b*1.6

def png(image):
 out=io.BytesIO();image.save(out,format='PNG',optimize=True);return out.getvalue()

def compact(value):return json.dumps(value,ensure_ascii=False,separators=(',',':')).encode()

def build():
 with zipfile.ZipFile(SOURCE) as z: files={n:z.read(n) for n in z.namelist()}
 # Texture t0/t1 are left byte-identical. Each obtains a complementary
 # untinted layer and dyeable grayscale layer; RGB is preserved for non-red.
 masks={}
 for i in range(2):
  path=f'assets/vehicle/textures/item/combina/cereale/t{i}.png'
  image=Image.open(io.BytesIO(files[path])).convert('RGBA'); base=image.copy(); overlay=image.copy()
  bp=[];op=[]
  for r,g,b,a in image.getdata():
   if red(r,g,b,a):
    shade=min(255,round(r*255/203));bp.append((0,0,0,0));op.append((shade,shade,shade,a))
   else:bp.append((r,g,b,a));op.append((0,0,0,0))
  base.putdata(bp);overlay.putdata(op);masks[f'#t{i}']=overlay.getchannel('A')
  files[f'assets/vehicle/textures/item/combina/cereale/t{2+i}.png']=png(base)
  files[f'assets/vehicle/textures/item/combina/cereale/t{4+i}.png']=png(overlay)
 for p in manifest['parts']:
  name=p['item_model'].split(':')[1];path=f'assets/vehicle/models/item/{name}.json';orig=json.loads(files[path]);base=copy.deepcopy(orig);paint=copy.deepcopy(orig)
  for i in range(2):
   base['textures'][f't{i}']=f'vehicle:item/combina/cereale/t{2+i}'
   paint['textures'][f't{i}']=f'vehicle:item/combina/cereale/t{4+i}'
  # Only emit tinted faces with red pixels in or immediately beside the UV
  # rectangle; keep a one-pixel margin for boundary sampling.
  painted=[]
  for element in paint['elements']:
   faces={}
   for key,face in element['faces'].items():
    mask=masks[face['texture']];u,v,x,y=face['uv'];w,h=mask.size
    region=(max(0,math.floor(min(u,x)*w/16)-1),max(0,math.floor(min(v,y)*h/16)-1),
            min(w,math.ceil(max(u,x)*w/16)+1),min(h,math.ceil(max(v,y)*h/16)+1))
    if mask.crop(region).getbbox():
     face['tintindex']=0;faces[key]=face
   if faces:element['faces']=faces;painted.append(element)
  paint['elements']=painted
  files[f'assets/vehicle/models/item/{name}_paint_base.json']=compact(base)
  layers=[{'type':'minecraft:model','model':f'vehicle:item/{name}_paint_base'}]
  if painted:
   files[f'assets/vehicle/models/item/{name}_paint_overlay.json']=compact(paint)
   layers.append({'type':'minecraft:model','model':f'vehicle:item/{name}_paint_overlay','tints':[{'type':'minecraft:dye','default':16777215}]})
  files[f'assets/vehicle/items/{name}_paint.json']=compact({'model':{'type':'minecraft:composite','models':layers}})
 with zipfile.ZipFile(OUTPUT,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
 print(f'Built paintable assets: {len(manifest["parts"])} displays, no extra entities; original models preserved.')
if __name__=='__main__':build()
