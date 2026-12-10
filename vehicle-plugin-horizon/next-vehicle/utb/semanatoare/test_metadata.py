import subprocess,sys,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class MetadataTest(unittest.TestCase):
 def test_checked_in_metadata_matches_current_model(self):
  subprocess.run([sys.executable,str(P/'generate_metadata.py'),'--check','--output',str(P/'legacy-SeederParts.java')],check=True,stdout=subprocess.DEVNULL)
if __name__=='__main__':unittest.main()
