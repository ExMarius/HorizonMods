"""Numerically audit the generic exporter, not Minecraft client rendering."""
import json, math, subprocess, sys, tempfile, unittest, zipfile
from collections import defaultdict
from itertools import product
from pathlib import Path
P=Path(__file__).resolve().parent
EXPORTER=P.parents[1]/'combina-moderna/minecraft/build_parts.py'
def rotate(v, angles):
 x,y,z=v; a,b,c=map(math.radians,angles)
 # Blockbench ZYX, applied to a column vector: X, then Y, then Z.
 y,z=y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a)
 x,z=x*math.cos(b)+z*math.sin(b),-x*math.sin(b)+z*math.cos(b)
 x,y=x*math.cos(c)-y*math.sin(c),x*math.sin(c)+y*math.cos(c)
 return (x,y,z)
def corners(e):return product(*zip(e['from'],e['to']))
class ExportTest(unittest.TestCase):
 def test_export_reconstructs_every_rotated_cube(self):
  import tempfile
  with tempfile.TemporaryDirectory() as work:
   source=Path(work)/'prototype.bbmodel'
   subprocess.run(['node',str(P/'prototype_cuboids.cjs'),str(source)],check=True,stdout=subprocess.DEVNULL)
   self.check_export(source)
 def test_low_display_export_reconstructs_every_cuboid(self):
  with tempfile.TemporaryDirectory() as work:
   source=Path(work)/'low.bbmodel'
   subprocess.run(['node',str(P/'prototype_cuboids.cjs'),str(source),'--low-display'],check=True,stdout=subprocess.DEVNULL)
   self.check_export(source)
 def check_export(self,source):
  src=json.loads(source.read_text()); by_uuid={e['uuid']:e for e in src['elements']}
  groups={g['uuid']:g for g in src['groups']}; batches=[]
  for node in src['outliner']:
   g=groups[node['uuid']]; by_rot=defaultdict(list)
   for child in node['children']:
    e=by_uuid[child];by_rot[tuple(e.get('rotation',[0,0,0]))].append(e)
   batches.extend((g,r,es) for r,es in by_rot.items())
  with tempfile.TemporaryDirectory() as tmp:
   pack=Path(tmp)/'pack.zip';manifest=Path(tmp)/'manifest.json'
   subprocess.run([sys.executable,str(EXPORTER),str(source),'--variant','cereale','--output',str(pack),'--manifest',str(manifest)],check=True,stdout=subprocess.DEVNULL)
   parts=json.loads(manifest.read_text())['parts']; self.assertEqual(len(batches),len(parts)); count=0
   with zipfile.ZipFile(pack) as z:
    for (g,angles,source),p in zip(batches,parts):
     self.assertEqual(g['name'],p['bone']);self.assertEqual(list(angles),p['rotation_degrees_xyz'])
     model=json.loads(z.read('assets/vehicle/models/item/'+p['item_model'].split(':')[1]+'.json'))
     self.assertEqual(len(source),len(model['elements']))
     for orig,exported in zip(source,model['elements']):
      for co,ce in zip(corners(orig),corners(exported)):
       v=rotate([co[i]-orig['origin'][i] for i in range(3)],angles)
       expected=[orig['origin'][i]+v[i] for i in range(3)]
       # Generic exporter stores local coordinates at 1/8 scale about pivot.
       pivot=p['pivot']; v2=rotate([(ce[i]-8)*8 for i in range(3)],angles)
       got=[pivot[i]+v2[i] for i in range(3)]
       for a,b in zip(expected,got):self.assertAlmostEqual(a,b,places=8)
      self.assertEqual(set(orig['faces']),set(exported['faces']))
      count+=1
   self.assertEqual(len(src['elements']),count)
if __name__=='__main__':unittest.main()
