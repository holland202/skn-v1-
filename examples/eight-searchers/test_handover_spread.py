"""The trial may show how much maps vary and nothing about who wins. No map is generated here."""
import random
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock
import handover_spread as hs
from handover_runner import validate_manifest
from handover_score import NAMES, SCORED

HERE = Path(__file__).resolve().parent


def rows(cells):
    """cells(seed) -> five coverage numbers in the order of SCORED"""
    return [(s, {a: {"cells": c} for a, c in zip(SCORED, cells(s))}) for s in hs.MAPS]


def noisy(seed):
    r = random.Random(seed)
    return lambda s: [r.randrange(200, 300) for _ in SCORED]


class Spread(unittest.TestCase):
    def test_a_shift_of_any_arm_changes_nothing(self):
        for k in range(20):
            base = rows(noisy(k))
            shift = random.Random(k + 99).sample(range(-150, 150), len(SCORED))  # a different one for each arm
            moved = [(s, {a: {"cells": row[a]["cells"] + d} for a, d in zip(SCORED, shift)}) for s, row in base]
            for n in NAMES:
                for x, y in zip(hs.spread(base)[n], hs.spread(moved)[n]):
                    self.assertAlmostEqual(x, y, 9)
            self.assertEqual(hs.report(hs.spread(base)), hs.report(hs.spread(moved)))

    def test_better_and_worse_look_the_same(self):
        base = rows(noisy(5))
        mirrored = [(s, {a: {"cells": 500 - v["cells"]} for a, v in row.items()}) for s, row in base]
        self.assertEqual(hs.report(hs.spread(base)), hs.report(hs.spread(mirrored)))

    def test_by_hand(self):
        # FULL gains 0 or 40 cells on uniform maps, 0 or 80 on clustered ones; the other arms stand still
        got = hs.spread(rows(lambda s: [100, 100 + (s % 2) * (40 if s < 10000 else 80), 100, 100, 100]))
        k = (128 / 127) ** .5                                  # 64 of each: standard deviation 1 and 2 targets, times k
        self.assertAlmostEqual(got["P1"][0], k)
        self.assertAlmostEqual(got["P1"][1], 2 * k)
        self.assertAlmostEqual(got["P1"][2], 2.638257 * ((5 * k * k) / 1024) ** .5, 5)
        self.assertAlmostEqual(got["P2"][0], .7 * k)
        self.assertEqual(got["P3"], (0, 0, 0))

    def test_rule(self):
        ok = {n: (1, 1, .1) for n in NAMES}
        self.assertTrue(hs.enough(ok))
        for n, bad in (("P1", .51), ("P3", .26)):
            self.assertFalse(hs.enough({**ok, n: (1, 1, bad)}))
        self.assertTrue(hs.enough({**ok, "P1": (1, 1, .5), "P3": (1, 1, .25), "P4": (9, 9, 9)}))

    def test_only_used_maps(self):
        self.assertLessEqual(set(hs.MAPS), hs.KNOWN_USED)
        self.assertEqual((len(hs.MAPS), sum(s < 10000 for s in hs.MAPS)), (256, 128))
        with mock.patch.object(hs, "make_world", side_effect=AssertionError("a map was made")):
            for s in (7000, 17000, 300, 69999):
                with self.assertRaises(ValueError):
                    hs.one_map(s)

    def test_the_mission_is_the_studys_own(self):
        with mock.patch.object(hs, "make_world", return_value="world") as w, \
             mock.patch.object(hs, "run_fixture", return_value=("rows", (), {})) as f:
            self.assertEqual(hs.one_map(10007), "rows")
        w.assert_called_once_with(10007)
        world, seeds, arms = f.call_args[0]
        self.assertEqual((world, arms, len(set(seeds))), ("world", SCORED, 2))
        self.assertNotEqual(seeds, tuple(hs.packet_seed("SWARM-KNOWLEDGE-003", 10007, i) for i in (0, 1)))

    def test_the_proposed_maps_are_free(self):
        used = [int(x) for x in (HERE.parents[1] / "docs/SWARM-KNOWLEDGE-003_USED_SEEDS.txt").read_text().split()]
        self.assertEqual(used, sorted(set(used)))
        self.assertLessEqual(hs.KNOWN_USED, set(used))
        proposed = [*range(7000, 7256), *range(17000, 17256)]
        validate_manifest(proposed, used)
        for clash in (0, 3031, 54127):                       # the check must be able to refuse
            self.assertIn(clash, used)
            swapped = [clash if s == (7000 if clash < 10000 else 17000) else s for s in proposed]
            with self.assertRaises(ValueError):
                validate_manifest(swapped, used)

    def test_does_not_start_by_accident(self):
        for args in ([], ["--yes"]):
            r = subprocess.run([sys.executable, "-B", str(HERE / "handover_spread.py"), *args], capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stdout), (1, ""))
            self.assertIn("waits for Chad Holland's yes", r.stderr)


if __name__ == "__main__":
    unittest.main()
