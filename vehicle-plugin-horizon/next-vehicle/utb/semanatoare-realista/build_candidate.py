#!/usr/bin/env python3
"""Build the five-display experimental SUP candidate, never modify a base pack."""
import argparse, importlib.util, json, subprocess, tempfile, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXPORT=HERE.parents[1]/'combina-moderna/minecraft/build_parts.py'
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
exporter=load('generic_export',EXPORT)
compact=load('compact_wheels',HERE/'compact_wheels.py')
def encoded(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def build():
 with tempfile.TemporaryDirectory() as temp:
  bb=Path(temp)/'low.bbmodel'
  subprocess.run(['node',str(HERE/'prototype_cuboids.cjs'),str(bb),'--low-display'],check=True,capture_output=True,text=True)
  files,manifest=exporter.export(bb,'cereale',False)
  files,manifest=compact.compact(files,manifest)
 if len(manifest['parts'])!=5:raise ValueError('Expected five animated bones')
 new={}
 for p in manifest['parts']:
  old=p['item_model'].split(':',1)[1]
  name='semanatoare_realista_'+p['bone']
  p['item_model']='vehicle:'+name
  oldpath='assets/vehicle/models/item/'+old+'.json'
  model=json.loads(files.pop(oldpath));files.pop('assets/vehicle/items/'+old+'.json')
  model['textures']={k:v.replace('vehicle:item/combina/cereale/','vehicle:item/semanatoare_realista/') for k,v in model['textures'].items()}
  # Composite item definitions allow independent submodels, while the entire
  # rigid bone still uses only one ItemDisplay. This also bounds each JSON.
  chunks=[model['elements'][i:i+256] for i in range(0,len(model['elements']),256)]
  children=[]
  for i,chunk in enumerate(chunks):
   sub=name+'_'+str(i).zfill(2);copy={**model,'elements':chunk}
   new['assets/vehicle/models/item/'+sub+'.json']=encoded(copy)
   children.append({'type':'minecraft:model','model':'vehicle:item/'+sub})
  new['assets/vehicle/items/'+name+'.json']=encoded({'model':{'type':'minecraft:composite','models':children}})
 for path,content in files.items():
  if path=='pack.mcmeta':continue
  if not path.startswith('assets/vehicle/textures/item/combina/cereale/'):raise ValueError('Unexpected leftover asset '+path)
  path=path.replace('item/combina/cereale/','item/semanatoare_realista/');new[path]=content
 manifest['variant']='semanatoare_realista'
 manifest['notes']='Five-display cuboid approximation. Native client rendering and performance not validated.'
 return new,manifest

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
 if a.output.exists() or a.manifest.exists() or a.output.resolve()==a.manifest.resolve():p.error('refusing existing or overlapping outputs')
 files,m=build();a.output.parent.mkdir(parents=True,exist_ok=True);a.manifest.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
 a.manifest.write_bytes(encoded(m)+b'\n')
 print(f"Candidate only: {len(m['parts'])} displays, {sum(x['element_count'] for x in m['parts'])} cuboids")
if __name__=='__main__':main()
