import json,math,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from itertools import product
P=Path(__file__).resolve().parent
EXPORT=P.parents[1]/'combina-moderna/minecraft/build_parts.py'

def rx(v,a):
 x,y,z=v;c,s=math.cos(a),math.sin(a);return (x,c*y-s*z,s*y+c*z)
def y180(v):return (-v[0],v[1],-v[2])
class CompactWheelTests(unittest.TestCase):
 def test_preserves_all_wheel_cuboids_and_fixed_transform(self):
  self._check(False,16)
 def test_low_display_wheel_rotations_remain_exact(self):
  self._check(True,5)
 def _check(self,low_display,expected_count):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);bb=p/'model.bbmodel';pack=p/'before.zip';manifest=p/'before.json';after=p/'after.zip';am=p/'after.json'
   subprocess.run(['node',str(P/'prototype_cuboids.cjs'),str(bb)]+(['--low-display'] if low_display else []),check=True,stdout=subprocess.DEVNULL)
   subprocess.run([sys.executable,str(EXPORT),str(bb),'--variant','cereale','--output',str(pack),'--manifest',str(manifest)],check=True,stdout=subprocess.DEVNULL)
   subprocess.run([sys.executable,str(P/'compact_wheels.py'),str(pack),str(manifest),str(after),str(am)],check=True,stdout=subprocess.DEVNULL)
   before=json.loads(manifest.read_text());new=json.loads(am.read_text());self.assertEqual(len(new['parts']),expected_count)
   with zipfile.ZipFile(pack) as old,zipfile.ZipFile(after) as result:
    for bone in ['roata_stanga','roata_dreapta']:
     batches=[x for x in before['parts'] if x['bone']==bone];one=[x for x in new['parts'] if x['bone']==bone];self.assertEqual(len(batches),5);self.assertEqual(len(one),1)
     model=lambda z,p:json.loads(z.read('assets/vehicle/models/item/'+p['item_model'].split(':')[1]+'.json'))
     combined=model(result,one[0])['elements'];expected=[]
     for part in batches:
      for element in model(old,part)['elements']:expected.append((part['rotation_degrees_xyz'][0],element))
     self.assertEqual(len(combined),len(expected))
     for (angle,original),merged in zip(expected,combined):
      self.assertEqual(original['from'],merged['from']);self.assertEqual(original['to'],merged['to']);self.assertEqual(original['faces'],merged['faces'])
      self.assertEqual(merged.get('rotation',{}).get('angle',0),-angle)
      for corner in product(*zip(original['from'],original['to'])):
       v=[(x-8)*8 for x in corner]
       expect=rx(y180(v),math.radians(angle));actual=y180(rx(v,math.radians(-angle)))
       for x,y in zip(expect,actual):self.assertAlmostEqual(x,y,places=9)
   self.assertNotEqual(subprocess.run([sys.executable,str(P/'compact_wheels.py'),str(pack),str(manifest),str(after),str(am)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode,0)
