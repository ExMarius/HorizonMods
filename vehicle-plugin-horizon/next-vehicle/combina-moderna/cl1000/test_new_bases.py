#!/usr/bin/env python3
"""Local numerical tests for the new-basis orientation audit (requires numpy)."""
import unittest

import numpy as np
from audit_exact_candidates import rot
from audit_new_bases import minimum_bases, motion_group


class NewBasesTest(unittest.TestCase):
    def test_one_basis_can_cover_native_rotations(self):
        self.assertEqual(1, minimum_bases([np.asarray(rot('x', a)) for a in (0, 22.5, 45)]))

    def test_non_native_offset_needs_two_bases(self):
        self.assertEqual(2, minimum_bases([np.asarray(rot('x', a)) for a in (0, 5)]))

    def test_motion_groups_are_not_combined(self):
        self.assertEqual(motion_group('body'), motion_group('seat_driver'))
        self.assertNotEqual(motion_group('body'), motion_group('header_assembly'))
        self.assertNotEqual(motion_group('wheel_fl'), motion_group('wheel_fr'))
        self.assertNotEqual(motion_group('header_assembly'), motion_group('reel'))


if __name__ == '__main__':
    unittest.main()
