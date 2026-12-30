"""Synthetic, paired calibration controls. Does not generate study maps."""
import copy
import unittest
from unittest.mock import patch
import handover_score as hs
import handover_spread as sp
from test_handover_strict import rows
from test_handover_spread import rows as pilot_rows

class TestEquivalence(unittest.TestCase):
    def test_zero_and_cancelled_layout_bias(self):
        data, keys, per = rows(per=2, all=200)
        for _, row in data:
            for a in row:
                row[a].update(targets=10, final_targets=19)
        kw = dict(bootstrap_seed=5, per_stratum=per)
        exact = hs.calibration_equivalence(data, keys, [], **kw)
        self.assertEqual(len(exact), 22)
        self.assertTrue(all(v == (0, 0, 0, "EQUIVALENT") for v in exact.values()))
        for seed, row in data:
            bias = 1 if seed < 10000 else -1
            row["FULL",0].update(targets=10+bias, final_targets=19+bias)
        audit = hs.calibration_equivalence(data, keys, [], **kw)
        self.assertEqual(audit["uniform","P1"], (1,1,1,"NON_EQUIVALENT"))
        self.assertEqual(audit["clustered","P1"], (-1,-1,-1,"NON_EQUIVALENT"))
        self.assertEqual(audit["uniform",("NONE", 0)][-1], "EQUIVALENT")
        with patch.object(hs, "calibration_equivalence", return_value=audit):
            metrics, _ = hs.judge_coverage(data, keys, [], **kw)
        self.assertEqual(metrics, hs.score(data, keys, [], **kw))

    def test_wide_interval_is_not_equivalence(self):
        data, keys, per = rows(per=2, all=200)
        for k, (_, row) in enumerate(data):
            for a in row:
                t = 9 if k % 2 else 11
                row[a].update(targets=t, final_targets=9+t)
        audit = hs.calibration_equivalence(data, keys, [], bootstrap_seed=5, per_stratum=per)
        self.assertEqual(audit["uniform",("NONE",0)], (0,-1,1,"UNRESOLVED"))
        self.assertEqual(audit["uniform","P1"], (0,0,0,"EQUIVALENT"))

    def test_invalid_pilot(self):
        good = pilot_rows(lambda s: [100,100,100,100,100])
        for bad in (good[:-1], good[:-1]+good[:1]):
            with self.assertRaises(ValueError): sp.spread(bad)
        for size in (0, 3, 511, True, 512.0):
            with self.assertRaises(ValueError): sp.spread(good, size)
        bad = copy.deepcopy(good)
        del bad[0][1][("FULL",0)]
        with self.assertRaises(ValueError): sp.spread(bad)
        bad = copy.deepcopy(good)
        bad[0][1][("FULL",0)]["cells"] = -1
        with self.assertRaises(ValueError): sp.spread(bad)

if __name__ == "__main__":
    unittest.main()
