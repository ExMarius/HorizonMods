#!/usr/bin/env python3
"""Regression coverage for the orientation audit, not a rendering test."""
import unittest
from audit_exact_candidates import ROOT,audit,redistribution,euler,mul,rot,supported,transpose
class ExactAuditTest(unittest.TestCase):
 def test_supported_and_incompatible_rotations(self):
  for axis in 'xyz':
   for angle in (-135,-90,-45,-22.5,0,22.5,45,90,135,180):self.assertTrue(supported(rot(axis,angle)))
  self.assertFalse(supported(rot('x',8.5)))
  self.assertFalse(supported(rot('y',72.5)))
  self.assertFalse(supported(mul(transpose(euler([0,0,0])),euler([5,0,0]))))
 def test_recovers_previous_merges_but_finds_no_remaining_pair(self):
  previous=audit(ROOT/'experimental-quarter-turns')
  short={(a[-4:],b[-4:]) for a,b in previous}
  self.assertIn(('0001','0003'),short);self.assertIn(('0053','0054'),short)
  self.assertIn(('0094','0005'),short);self.assertIn(('0095','0006'),short)
  self.assertEqual([],audit(ROOT/'experimental-nested-merges'))
  candidates=redistribution(ROOT/'experimental-nested-merges')
  self.assertFalse(any(all(cubes) for cubes in candidates.values()))
  self.assertEqual(13,sum(bool(x) for x in candidates['vehicle:combina_cereale_0006']))
if __name__=='__main__':unittest.main()
