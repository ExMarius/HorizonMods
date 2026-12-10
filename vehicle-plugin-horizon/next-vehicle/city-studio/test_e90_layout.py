import json
import unittest
import e90_layout as e


class LayoutTest(unittest.TestCase):
    def test_visual_layout_only(self):
        layout = e.layout(json.loads(e.MODEL.read_text()))
        seats, wheels = layout['seats'], layout['wheels']
        self.assertEqual(len(seats), 5)
        self.assertEqual(sum(s['driver'] for s in seats), 1)
        self.assertGreater(next(s for s in seats if s['driver'])['cushion_top'][0], 0)
        self.assertEqual(len(wheels), 4)
        self.assertEqual(sum(w['front'] for w in wheels), 2)
        for wheel in wheels:
            self.assertAlmostEqual(wheel['center'][1] - wheel['radius_blocks'], layout['wheel_bottom'])
        self.assertIn('not Minecraft passenger coordinates', layout['status'])


if __name__ == '__main__': unittest.main()
