"""Lock the accepted arches, their steps and the entire rear bench to the installed design."""
import hashlib
import json
import unittest
from pathlib import Path

PREFIXES=('Aripă ', 'Prelungire treaptă jos ', 'Prelungire roșie pasaj ', 'Legătură podea pasaj ',
          'Finisaj pasaj spate ', 'Garnitură spate banchetă ', 'Pernă spate ', 'Extensie pernă spate ',
          'Extensie spătar spate ', 'Inserție pernă spate ', 'Spătar spate ', 'Inserție spătar spate ',
          'Margine față banchetă spate ', 'Tetieră spate ', 'Tijă tetieră spate ', 'Inserție tetieră spate ',
          'Susținere pernă spate ', 'Susținere spătar spate ', 'Închidere colț superior banchetă ')
class ProtectedGeometry(unittest.TestCase):
 def test_arches_and_rear_bench_are_byte_identical_as_data(self):
  model=json.loads((Path(__file__).parent/'horizon_bmw_e90_studiu.bbmodel').read_text())
  protected=sorted((e for e in model['elements'] if e['name'].startswith(PREFIXES)),key=lambda e:e['uuid'])
  self.assertEqual(len(protected),167)
  blob=json.dumps(protected,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  # SHA-256 of the 167 named elements at installed revision bdc1492.
  self.assertEqual(hashlib.sha256(blob).hexdigest(),'ac2cc00b3a52c581bdd165be8c1af1c734e2d8b1a559e875840ea9674ac0a07b')
  ids={e['uuid'] for e in protected}
  parents={child:node['uuid'] for node in model['outliner'] for child in node['children'] if isinstance(child,str) and child in ids}
  self.assertEqual(len(parents),167)
  encoded=json.dumps(parents,sort_keys=True,separators=(',',':')).encode()
  self.assertEqual(hashlib.sha256(encoded).hexdigest(),'bcfec05f0d7c682bc2b6b7c7843b3246a74ebc4968c3e3edf1f7e227e869f5a5')
if __name__=='__main__':unittest.main()
