import json
import unittest
from pathlib import Path

class InteriorTest(unittest.TestCase):
 def test_seats_dashboard_and_column(self):
  data=json.loads((Path(__file__).parent/'horizon_bmw_e90_studiu.bbmodel').read_text())
  e={part['name']:part for part in data['elements']}
  floor=e['Podea habitaclu']['to'][1]
  for side in ('stânga','dreapta'):
   seat=e['Pernă față '+side]; back=e['Spătar față '+side]
   self.assertAlmostEqual(seat['to'][1],7.1)
   self.assertAlmostEqual((seat['from'][2]+seat['to'][2])/2,2.02)
   self.assertGreaterEqual(seat['from'][1],floor)
   self.assertGreater(e['E90 nou bord față']['from'][2]-seat['to'][2],1.5)
   self.assertEqual(back['type'],'mesh')
   verts=list(back['vertices'].values())
   bottom=[v for v in verts if abs(v[1]-6.6)<1e-8]
   top=[v for v in verts if abs(v[1]-14.75)<1e-8]
   self.assertEqual(len(bottom),4);self.assertEqual(len(top),4)
   self.assertGreater(min(v[2] for v in bottom)-min(v[2] for v in top),1.2)
   self.assertAlmostEqual(e['Tetieră față '+side]['from'][1],15.1)
   pillar=e['Montant central '+('-1' if side=='stânga' else '1')]
   back_xs=[v[0] for v in verts]
   self.assertTrue(max(back_xs)<=pillar['from'][0] or min(back_xs)>=pillar['to'][0])
  for side in ('stânga','mijloc','dreapta'):
   self.assertAlmostEqual(e['Pernă spate '+side]['to'][1],7.4)
   self.assertAlmostEqual(e['Spătar spate '+side]['from'][1],6.9)
   self.assertLessEqual(e['Spătar spate '+side]['from'][1], e['Pernă spate '+side]['to'][1])
  self.assertAlmostEqual(e['E90 nou bord față']['from'][2],7.25)
  # The dash is now one flowing assembly anchored at the windshield base;
  # the bonnet's rear edge is capped by the deck (E90 nou punte bord).
  self.assertEqual(e['E90 nou bord față']['to'][2],8.1)
  column=e['Coloană direcție']
  self.assertLess(column['from'][2],e['E90 nou bord față']['from'][2])
  self.assertGreater(column['to'][2],e['E90 nou bord față']['from'][2])

if __name__=='__main__':unittest.main()
