#!/usr/bin/env python3
"""Map user's restored folders to exported rig bones; not Minecraft rendering.

Requires numpy and scipy for the same mesh converter/flattening pipeline used
by the original game export. This checks mapping before later verified exact
merges; it never writes any tracked game assets.
"""
import collections,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from reassemble_user_groups import piece_paths
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
class FolderMotionTest(unittest.TestCase):
 def test_user_folders_map_to_expected_motion_bones(self):
  source=ROOT/'downloads/CL1000-reasamblat-pe-bucati.bbmodel'
  user=json.loads(source.read_text());user_paths=piece_paths(user)
  with tempfile.TemporaryDirectory() as tmp:
   cubes=Path(tmp)/'cubes.bbmodel';flat=Path(tmp)/'flat.bbmodel'
   subprocess.run([sys.executable,str(HERE/'convert_bbmodel.py'),str(source),str(cubes)],check=True,capture_output=True)
   subprocess.run([sys.executable,str(HERE/'flatten_parts.py'),str(cubes),str(flat)],check=True,capture_output=True)
   flat_paths=piece_paths(json.loads(flat.read_text()))
  self.assertEqual(set(user_paths),set(flat_paths));counts=collections.Counter((user_paths[k][0]['name'],flat_paths[k][-1]['name']) for k in user_paths)
  self.assertEqual({('fata','header_assembly'):121,('fata','intake_auger'):1,('fata','body'):2,
   ('spate','body'):181,('spate','seat_driver'):3,('volan_restituit','body'):17,
   ('rullo_481','reel'):49,('pipe_301','unloading_auger'):11,
   ('wheel1_20','wheel_fr'):17,('wheel2_38','wheel_fl'):17,
   ('wheel3_75','wheel_rr'):17,('wheel4_93','wheel_rl'):17},dict(counts))
  # The two chassis-fixed front pieces are the approved piston attachments,
  # not floating or independently rotating header pieces.
  names={e['uuid']:e['name'] for e in user['elements']}
  fixed={names[k] for k in user_paths if user_paths[k][0]['name']=='fata' and flat_paths[k][-1]['name']=='body'}
  self.assertEqual({'Object_357','Object_359'},fixed)
  current=json.loads((HERE/'assets/cl1000-cereale-manifest.json').read_text())
  self.assertEqual(22,len(current['parts']));self.assertEqual(453,sum(p['element_count'] for p in current['parts']))
  self.assertEqual({'body','seat_driver','header_assembly','reel','unloading_auger','wheel_fl','wheel_fr','wheel_rl','wheel_rr'}, {p['bone'] for p in current['parts']})
if __name__=='__main__':unittest.main()
