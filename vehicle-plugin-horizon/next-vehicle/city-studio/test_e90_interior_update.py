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
   self.assertGreater(e['Bord']['from'][2]-seat['to'][2],1.5)
   self.assertLess(back['from'][2],back['to'][2])
  for side in ('stânga','mijloc','dreapta'):
   self.assertAlmostEqual(e['Pernă spate '+side]['to'][1],7.4)
  self.assertAlmostEqual(e['Bord']['from'][2],7.3)
  self.assertEqual(e['Bord']['to'][2],9)
  column=e['Coloană direcție']
  self.assertLess(column['from'][2],e['Bord']['from'][2])
  self.assertGreater(column['to'][2],e['Bord']['from'][2])

if __name__=='__main__':unittest.main()
