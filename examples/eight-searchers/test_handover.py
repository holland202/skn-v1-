import unittest
from random import Random
from unittest.mock import patch

from handover import SIZE, distance, handover, unpack


def mask(*facts):
    return sum(1 << f for f in set(facts))


def bits(packet):
    return {f for f in range(3 * SIZE) if packet & (1 << f)}


class FixedRandom:
    def __init__(self, value):
        self.value = value

    def randrange(self, start, stop):
        assert start <= self.value < stop
        return self.value


class HandoverTests(unittest.TestCase):
    # Deliberately asymmetric donor-only fixture to detect accidental donor inclusion.
    masks = (1, 2, mask(39, 40), mask(39, 1560), mask(1602),
             mask(3203), mask(4, 5, 41, 1599), 0)

    def packet(self, arm, budget=100, seed=77, position=0, walker=0):
        return handover(self.masks, walker, position, arm, budget, seed=seed)

    def test_reset_and_veteran(self):
        self.assertEqual(unpack(self.packet("NONE"), 0), (set(), set(), set()))
        self.assertEqual(self.packet("VETERAN"), 1)
        self.assertEqual(self.packet("VETERAN", walker=1), 2)

    def test_donors_and_class(self):
        full = self.packet("FULL")
        self.assertEqual(bits(full), {39, 40, 1560, 1602, 3203, 4, 5, 41, 1599})
        self.assertEqual(unpack(full, 0), ({39, 40, 1560, 4, 5, 41, 1599}, {2}, {3}))
        self.assertEqual(unpack(full, 1), ({39, 40, 1560, 4, 5, 41, 1599}, {3}, {2}))

    def test_distance_and_position(self):
        for a, b, expected in [(0, 39, 1), (0, 1560, 1), (0, 1599, 2),
                               (1599, 0, 2), (41, 82, 2), (780, 0, 39),
                               (0, 820, 40)]:
            self.assertEqual(distance(a, b), expected)
        self.assertEqual(self.packet("NEAR", 1, position=41), mask(41))
        self.assertEqual(self.packet("NEAR", 1, position=1560), mask(1560))

    def test_ties_and_budget(self):
        # Three equidistant bits: exact ascending bit tie order.
        self.assertEqual(bits(self.packet("NEAR", 2)), {39, 40})
        self.assertEqual(bits(self.packet("NEAR", 3)), {39, 40, 1560})
        self.assertEqual(self.packet("NEAR", 0), 0)
        self.assertEqual(self.packet("NEAR"), self.packet("FULL"))

    def test_shift_exact_and_wrapping(self):
        near = bits(self.packet("NEAR", 6))
        for offset in (1, 39, 40, 41, 1570, 1599):
            dx, dy = divmod(offset, 40)
            expected = {f // SIZE * SIZE + ((f % SIZE // 40 + dy) % 40) * 40
                        + ((f % 40 + dx) % 40) for f in near}
            with patch("handover.Random", return_value=FixedRandom(offset)):
                actual = bits(self.packet("MISPLACED", 6))
            self.assertEqual(actual, expected)
            self.assertEqual(len(actual), len(near))

    def test_shift_excludes_zero_and_uses_seed(self):
        near = bits(self.packet("NEAR", 2))
        for seed in range(20):
            dx, dy = divmod(Random(seed).randrange(1, SIZE), 40)
            expected = {f // SIZE * SIZE + ((f % SIZE // 40 + dy) % 40) * 40
                        + ((f % 40 + dx) % 40) for f in near}
            self.assertEqual(bits(self.packet("MISPLACED", 2, seed)), expected)
            self.assertNotEqual(expected, near)

    def test_rotated_exact_and_shells(self):
        position = 1598
        near = bits(self.packet("NEAR", 6, position=position))
        for turns in (1, 2, 3):
            expected = set()
            for f in near:
                x, y = f % 40 - 38, f % SIZE // 40 - 39
                x, y = [(-y, x), (-x, -y), (y, -x)][turns - 1]
                expected.add(f // SIZE * SIZE + (38 + x) % 40 + 40 * ((39 + y) % 40))
            with patch("handover.Random", return_value=FixedRandom(turns)):
                actual = bits(self.packet("ROTATED", 6, position=position))
            self.assertEqual(actual, expected)
            shells = lambda facts: sorted((f // SIZE, distance(position, f % SIZE)) for f in facts)
            self.assertEqual(shells(actual), shells(near))

    def test_rotated_real_rng(self):
        # Off-centre singleton with three distinct, nonidentity rotations.
        donor = mask(41)
        masks = (0, 0, donor, 0, 0, 0, 0, 0)
        expected = {1: mask(79), 2: mask(1599), 3: mask(1561)}
        seen = set()
        for seed in range(32):
            turn = Random(seed).randrange(1, 4)
            actual = handover(masks, 0, 0, "ROTATED", 1, seed=seed)
            self.assertEqual(actual, expected[turn])
            self.assertNotEqual(actual, donor)
            seen.add(actual)
        self.assertEqual(seen, set(expected.values()))

    def test_visited_only(self):
        self.assertEqual(bits(self.packet("VISITED", 100)), {39,40,1560,4,5,41,1599})
        self.assertEqual(bits(self.packet("VISITED", 2)), {39,40})

    def test_default_budget(self):
        masks = (0, 0, mask(*range(200)), 0, 0, 0, 0, 0)
        self.assertEqual(handover(masks, 0, 0, "NEAR", seed=1).bit_count(), 100)

    def test_seed_validation(self):
        for seed in (None, -5, 0.0, "5", True):
            for arm in ("NONE", "FULL", "VETERAN", "NEAR", "RANDOM", "ROTATED", "MISPLACED", "VISITED"):
                with self.subTest(seed=seed, arm=arm), self.assertRaises(ValueError):
                    self.packet(arm, seed=seed)
        self.assertEqual(self.packet("NONE", seed=0), 0)

    def test_random_exact_and_seed(self):
        full = sorted(bits(self.packet("FULL")))
        outputs = set()
        for seed in range(12):
            expected = full[:]
            Random(seed).shuffle(expected)
            actual = self.packet("RANDOM", 3, seed)
            self.assertEqual(bits(actual), set(expected[:3]))
            self.assertEqual(actual, self.packet("RANDOM", 3, seed))
            outputs.add(actual)
        self.assertGreater(len(outputs), 1)

    def test_strict_integer_inputs(self):
        for bad in (True, False, 1.0, None, "1", -1, 1 << (3 * SIZE)):
            with self.subTest(mask=repr(bad)):
                with self.assertRaises(ValueError):
                    handover((bad,) + self.masks[1:], 0, 0, "NONE", seed=1)
                with self.assertRaises(ValueError):
                    unpack(bad, 0)
        for bad in (True, False, 1.0, None, "1", -1, 4801):
            with self.subTest(budget=bad), self.assertRaises(ValueError):
                self.packet("NEAR", budget=bad)
        for bad in (True, 0.0, -1, 8):
            with self.assertRaises(ValueError):
                unpack(0, bad)
            with self.assertRaises(ValueError):
                self.packet("FULL", walker=bad)
        for bad in (True, 0.0, -1, 1600):
            with self.assertRaises(ValueError):
                self.packet("FULL", position=bad)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.packet("NEAR", -1)
        with self.assertRaises(ValueError):
            self.packet("UNKNOWN")
        with self.assertRaises(TypeError):
            handover(self.masks, 0, 0, "FULL")
        for bad in (-1, 1 << (3 * SIZE)):
            with self.assertRaises(ValueError):
                unpack(bad, 0)
        with self.assertRaises(ValueError):
            unpack(0, 8)


if __name__ == "__main__":
    unittest.main()
