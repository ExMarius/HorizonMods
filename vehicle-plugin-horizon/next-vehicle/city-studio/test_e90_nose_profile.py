"""Geometry tests for the rebuilt exterior; these never start a game server."""
import json
import unittest
from pathlib import Path

class NoseProfile(unittest.TestCase):
 def setUp(self):
  model=json.loads((Path(__file__).parent/'horizon_bmw_e90_studiu.bbmodel').read_text())
  self.e={e['name']:e for e in model['elements']}
 def test_new_profile_meets_fixed_wings(self):
  hood=list(self.e['E90 nou capotă profilată']['vertices'].values())
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   wing=list(self.e['Aripă superioară față '+label]['vertices'].values())
   tip=list(self.e['E90 nou colț bot '+label]['vertices'].values())
   self.assertIn([side*14,14.05,9],hood)
   self.assertIn([side*14,14.0,9],wing)
   self.assertIn([side*14,12.806,23.5],hood)
   self.assertIn([side*14,12.806,23.5],wing)
   self.assertIn([side*12.45,11.85,26.15],hood)
   self.assertIn([side*12.45,11.85,26.15],tip)
 def test_rebuilt_features_and_flat_roof(self):
  roof=self.e['E90 plafon arcuit']
  vs=list(roof['vertices'].values())
  self.assertGreater(max(v[1] for v in vs),22.9)   # crowned, not flat
  self.assertAlmostEqual(max(v[0] for v in vs),-min(v[0] for v in vs))
  for side in (-1,1):
   for n in ('far carcasă ','far interior ','far exterior ','grilă ramă ','grilă interior ','stop ','carcasă stop ','oglindă '):
    self.assertTrue(any(k.startswith('E90 nou '+n+str(side)) for k in self.e))
  self.assertIn('E90 nou număr față',self.e);self.assertIn('E90 nou număr spate',self.e)
  self.assertFalse(any('logo' in n.lower() or n.startswith('Geam ') for n in self.e))
  self.assertNotIn('Capotă sculptată',self.e)
  # Real E90's broad rear pillars must remain behind and outside the bench;
  # no beige seat geometry is moved into the fixed wheelhouses.
  self.assertAlmostEqual(min(v[0] for v in vs),-13.2);self.assertAlmostEqual(max(v[0] for v in vs),13.2)
  self.assertAlmostEqual(min(v[2] for v in vs),-11.45);self.assertGreater(max(v[2] for v in vs),5.3)
  self.assertGreater(self.e['E90 nou număr față']['from'][1],6.85)
  for side,seat_name in ((-1,'Pernă spate stânga'),(1,'Pernă spate dreapta')):
   vertices=list(self.e['E90 nou montant C '+str(side)]['vertices'].values())
   self.assertGreaterEqual(min(abs(v[0]) for v in vertices),12.45)
   seat=self.e[seat_name]
   self.assertLess(max(abs(seat['from'][0]),abs(seat['to'][0])),12.45)
   self.assertLessEqual(min(v[1] for v in vertices),13.6)
   self.assertGreater(max(v[2] for v in vertices),-11.0)
   self.assertLess(min(v[2] for v in vertices),-16.65)


if __name__=='__main__':unittest.main()
