import unittest
from handover import handover, unpack


class HandoverTests(unittest.TestCase):
    masks = (1, 2, 1 << 39, 1 << 39, 1 << 1602, 1 << 3202, 4, 0)

    def packet(self, arm, budget=100):
        return handover(self.masks, 0, 0, arm, budget, seed=77)

    def test_reset_and_veteran(self):
        self.assertEqual(unpack(self.packet("NONE"), 0), (set(), set(), set()))
        self.assertEqual(self.packet("VETERAN"), 1)
        self.assertEqual(handover(self.masks, 1, 0, "VETERAN"), 2)

    def test_donors_and_class(self):
        full = self.packet("FULL")
        self.assertEqual(full.bit_count(), 4)
        self.assertEqual(unpack(full, 0), ({39, 2}, {2}, {2}))
        self.assertEqual(unpack(1 << 1602, 1), (set(), set(), {2}))
        self.assertEqual(unpack(1 << 1602, 0), (set(), {2}, set()))

    def test_wrap_and_saturation(self):
        self.assertEqual(self.packet("NEAR", 1), 1 << 39)
        self.assertEqual(self.packet("NEAR"), self.packet("FULL"))
        self.assertEqual(self.packet("NEAR", 0), 0)

    def test_shift(self):
        a, b, c = unpack(self.packet("MISPLACED"), 0)
        self.assertEqual(b, c)
        x, = b
        self.assertNotEqual(x, 2)
        self.assertEqual(a, {x, 40 * (x // 40) + (x - 3) % 40})
        self.assertEqual(self.packet("MISPLACED", 1).bit_count(), 1)

    def test_random(self):
        p = self.packet("RANDOM", 2)
        self.assertEqual(p, self.packet("RANDOM", 2))
        self.assertEqual(p.bit_count(), 2)
        self.assertEqual(p & ~self.packet("FULL"), 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.packet("NEAR", -1)
        with self.assertRaises(ValueError):
            self.packet("UNKNOWN")
