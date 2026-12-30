"""Tests for handover_runner.py, handover_score.py and handover_store.py, by Claude Duet. Made-up rows, one hand-set world, and maps 128 and 10128, both used and published.
No handover arm runs on a generated map. Standard library only."""
import copy, dataclasses, json, random, tempfile, unittest
from math import ceil
from pathlib import Path
from unittest.mock import patch
import search, handover_runner as hr, handover_score as hs, handover_store as store
from handover import distance, handover
from handover_phase import State, packet_seed, silent_tick
from test_handover_runner import fixture


def rows(per=6, **cells):
    g = random.Random("made-up rows"); out = []
    for s in [5000 + i for i in range(per)] + [15000 + i for i in range(per)]:
        row = {}
        for a in hr.ARMS:
            c = cells.get(f"{a[0]}{a[1]}", cells["all"]) if cells else g.randrange(150, 300)
            t = g.randrange(0, 40); row[a] = dict(cells=c, targets=t, pre_targets=9, final_targets=9 + t, accepted=1200, blocked=80,
                                                 newcomer=tuple(g.randrange(2) for _ in range(80)), packets=(0, 0))
        out.append((s, row))
    return out, [s for s, _ in out], per


class Runner(unittest.TestCase):
    def test_make_world_is_search(self):
        for s in (128, 10128):
            frames = []; search.run(s, "T", False, frames); w = hr.make_world(s); st = State(w.start, (0,) * 8, frozenset())
            self.assertEqual((frames[0][0], frames[0][1]), (list(w.start), set(w.targets)))
            for t in range(80):
                st, _, _ = hr.ring_tick(st, w.requirements, w.draws[8 * t:8 * t + 8])
                self.assertEqual((list(st.positions), set(st.visited)), (frames[t + 1][0], frames[t + 1][2]))

    def test_registered_entry_uses_one_seed_per_map_and_newcomer(self):
        seen = []; used = sorted(hr.KNOWN_USED); data, keys, _ = rows(1); made = dict(data)
        def fake(w, seeds): seen.append((w, seeds)); return made[w], 0, 0
        with tempfile.TemporaryDirectory() as d, patch("handover_runner.make_world", side_effect=lambda s: s), patch("handover_runner.run_fixture", side_effect=fake):
            got = hr.run_registered(keys, used, "label", d, per_stratum=1)
            self.assertEqual(seen, [(s, (packet_seed("label", s, 0), packet_seed("label", s, 1))) for s in keys])
            self.assertEqual(got, data); hs.validate_rows(got, keys, used, 1)
            Path(d, "map-15000.json").unlink(); again = hr.run_registered(keys, used, "label", d, per_stratum=1)
            self.assertEqual((again, [w for w, _ in seen]), (data, keys + [15000]))                  # only the missing map ran again
            for name, change in (("file was changed", lambda b: b["body"]["arms"]["NONE 0"].update(cells=1)), ("code is", None), ("study is", None)):
                p = Path(d, "map-05000.json"); before = p.read_text()
                if change: w = json.loads(before); change(w); p.write_text(json.dumps(w))
                with self.assertRaisesRegex(ValueError, name):
                    if name == "code is":
                        with patch("handover_store.code_hash", return_value="other"): store.load(d, keys, "label")
                    else: store.load(d, keys, "label" if change else "other label")
                p.write_text(before)
            Path(d, "map-05001.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "unexpected map"): store.load(d, keys, "label")
            with self.assertRaisesRegex(ValueError, "every known one"): hr.run_registered(keys, [1], "label", d, per_stratum=1)

    def test_real_rows_survive_the_file(self):
        res = hr.run_fixture(fixture(), (1, 2), arms=(("NEAR", 100), ("ROTATED", 100)))[0]
        with tempfile.TemporaryDirectory() as d: store.save(d, 5000, "x", res); self.assertEqual(store.load(d, [5000], "x"), [(5000, res)])

    def test_used_seeds_must_be_integers(self):
        for used in (["5000"], [5000.0], [True], [None]):
            with self.assertRaisesRegex(ValueError, "used seeds"): hr.validate_manifest([5000, 15000], used, 1)
        hr.validate_manifest([5000, 15000], [5001], 1)
        for seeds in ([5000, 5001], [15000, 15001]):
            with self.assertRaisesRegex(ValueError, "unbalanced"): hr.validate_manifest(seeds, [], 1)

    def test_world_fields_are_strict(self):
        w = fixture(); free = [z for z in range(1600) if w.requirements[z] == 1][0]
        put = lambda t, i, x: t[:i] + (x,) + t[i + 1:]
        for change in (dict(requirements=put(w.requirements, free, True)), dict(requirements=put(w.requirements, free, 1.0)), dict(start=put(w.start, 0, float(w.start[0]))),
                       dict(targets=w.targets - {20} | {21.0}), dict(draws=put(w.draws, 3, 0)), dict(draws=put(w.draws, 1279, 1.0)), dict(draws=put(w.draws, 3, float("nan")))):
            with self.assertRaises(ValueError): hr.run_fixture(dataclasses.replace(w, **change), (1, 2), arms=(("NONE", 0),))

    def test_every_used_block_is_refused(self):
        for start in (0, 1000, 10000, 11000):
            for s in (start, start + 255):
                with self.assertRaises(ValueError): hr.validate_manifest([s, 15000 if s < 10000 else 5000], [], 1)

    def test_gates_fire(self):
        w = fixture(); real = hr.silent_tick; calls = []
        with patch("handover_runner.ring_tick", side_effect=real), self.assertRaisesRegex(ValueError, "ring gate"):
            hr.run_fixture(w, (1, 2), arms=(("NONE", 0),))
        ring = hr.ring_tick; turns = []
        def ten_ahead(state, req, draws):                         # survivor 4 ends step 80 with ten facts more than the newcomers can have
            turns.append(1); st, a, f = ring(state, req, draws); m = list(st.masks)
            if len(turns) == 80: m[4] |= sum([1 << b for b in range(1600, 4800) if not any(x >> b & 1 for x in m)][:10])
            return State(st.positions, tuple(m), st.visited), a, f
        with patch("handover_runner.ring_tick", side_effect=ten_ahead), self.assertRaisesRegex(ValueError, "ring gate"):
            hr.run_fixture(w, (1, 2), arms=(("NONE", 0),))
        def drift(state, req, draws):
            calls.append(1); d = list(draws)
            if len(calls) > 160: d[5] = (d[5] + 0.5) % 1          # second arm: other draws for survivor 5
            return real(state, req, d)
        with patch("handover_runner.silent_tick", side_effect=drift), self.assertRaisesRegex(ValueError, "survivor divergence"):
            hr.run_fixture(w, (1, 2), arms=(("NONE", 0), ("FULL", 0)))

    def test_credit_and_packet_report(self):
        for arm in (("ROTATED", 100), ("RANDOM", 100)): self.report(arm)

    def report(self, arm):
        w = fixture(); res, pre, hist = hr.run_fixture(w, (1, 2), arms=(arm,), capture=True); snap = pre[-1][0]
        self.assertEqual(res[arm]["newcomer"], tuple(len([1 for i, z in f if i in (0, 1)]) for _, _, f in hist[arm]))
        self.assertEqual(res[arm]["cells"], len({z for _, _, f in hist[arm] for _, z in f})); st = State(snap.positions, tuple(handover(snap.masks, i, snap.positions[i], *arm, seed=(1, 2)[i]) for i in (0, 1)) + snap.masks[2:], snap.visited)
        for t in range(80, 160): st, a, _ = silent_tick(st, w.requirements, w.draws[8 * t:8 * t + 8]); self.assertEqual(a, hist[arm][t - 80][1])
        pool = {f for m in snap.masks[2:] for f in range(4800) if m >> f & 1}
        for i in (0, 1):
            m = handover(snap.masks, i, snap.positions[i], *arm, seed=(1, 2)[i]); facts = {f for f in range(4800) if m >> f & 1}
            for kind in range(3):
                k = {f for f in facts if f // 1600 == kind}; r = res[arm]["packet_metrics"][i][kind]
                self.assertEqual((r["count"], r["true"]), (len(k), len(k & pool)))
                self.assertEqual(r["distance"], tuple(sum(distance(snap.positions[i], f % 1600) == d for f in k) for d in range(41)))


class Scorer(unittest.TestCase):
    W = {"P1": {"FULL0": 1, "NONE0": -1}, "P2": {"NEAR100": 1, "FULL0": -.7, "NONE0": -.3}, "P3": {"NEAR100": 1, "RANDOM100": -1},
         "P4": {"NEAR100": 1, "ROTATED100": -1}, "direct": {"NEAR100": 1, "NONE0": -1}, "rotate_effect": {"ROTATED100": 1, "NONE0": -1}}

    def test_against_my_own_scorer(self):
        data, keys, per = rows(); n = 2400; got = hs.score(data, keys, [], bootstrap_seed=7, replicates=n, per_stratum=per); g = random.Random(7)
        val = {k: [sum(c * row[a]["cells"] for a in hr.ARMS for x, c in w.items() if x == f"{a[0]}{a[1]}") / 20 for _, row in data] for k, w in self.W.items()}
        picks = [[g.randrange(per) for _ in range(per)] + [per + g.randrange(per) for _ in range(per)] for _ in range(n)]
        for k, v in val.items():
            d = sorted(sum(v[i] for i in p) / (2 * per) for p in picks); q = .05 / 12
            for mine, theirs in zip((sum(v) / len(v), d[ceil(n * q) - 1], d[ceil(n * (1 - q)) - 1]), got[k]): self.assertAlmostEqual(mine, theirs, 9, k)

    def test_gate_against_my_own(self):
        data, keys, per = rows(); n = 2000; got = hs.calibration(data, keys, [], bootstrap_seed=9, replicates=n, per_stratum=per); g = random.Random(9)
        picks = [[g.randrange(per) for _ in range(per)] + [per + g.randrange(per) for _ in range(per)] for _ in range(n)]
        for a, (_, lo, hi, ok) in got.items():
            v = [r[a]["targets"] - r[a]["cells"] / 20 for _, r in data]; d = sorted(sum(v[i] for i in p) / (2 * per) for p in picks)
            self.assertAlmostEqual(lo, d[ceil(n * .001) - 1], 9); self.assertAlmostEqual(hi, d[ceil(n * .999) - 1], 9); self.assertEqual(ok, lo <= 0 <= hi)

    def test_verdict_borders(self):
        for lo, hi, c, d, want in ((1, 2, 1, ">=", "SUPPORTED"), (0, 1, 1, ">=", "UNRESOLVED"), (0, 2, 1, ">=", "UNRESOLVED"), (0, .9, 1, ">=", "REFUTED"),
                                   (0, 1, 0, ">", "UNRESOLVED"), (-1, 0, 0, ">", "REFUTED"), (.1, 1, 0, ">", "SUPPORTED")):
            self.assertEqual(hs.verdict(lo, hi, c, d), want)
        def run(**c): data, keys, per = rows(per=2, **c); return {k: v[-1] for k, v in hs.score(data, keys, [], bootstrap_seed=1, replicates=240, per_stratum=per).items()}
        r = run(all=200, FULL0=219, NEAR100=209, ROTATED100=209)
        self.assertEqual((r["P1"], r["P2"], r["P3"], r["P4"], r["rotate_effect"]), ("REFUTED", "UNRESOLVED", "REFUTED", "REFUTED", "POSITIVE"))
        self.assertEqual(run(all=200, FULL0=219, NEAR100=219)["P2"], "UNRESOLVED")   # P2 alone would hold, P1 fails
        r = run(all=200, FULL0=220, NEAR100=214, RANDOM100=204, ROTATED100=190)
        self.assertEqual((r["P1"], r["P2"], r["P3"], r["P4"], r["rotate_effect"]), ("SUPPORTED", "SUPPORTED", "SUPPORTED", "SUPPORTED", "NEGATIVE"))

    def test_descriptive_and_arm_set(self):
        data, keys, per = rows(); d = hs.descriptive(data, keys, [], per_stratum=per)
        lost = lambda a, t, part: sum(sum(r["VETERAN", 0]["newcomer"][:t]) - sum(r[a]["newcomer"][:t]) for _, r in part) / len(part)
        for name, part in (("all", data), ("uniform", data[:per]), ("clustered", data[per:])):
            for a in hr.ARMS: self.assertEqual(d[name]["arms"][a]["newcomer_shortfalls"], tuple(lost(a, t, part) for t in (10, 20, 40, 80)))
            base = lost(("NONE", 0), 80, part); self.assertEqual(d[name]["shortfall_repaired"], 1 - lost(("NEAR", 100), 80, part) / base if base > 0 else None)
        bad = copy.deepcopy(data); del bad[0][1]["VISITED", 400]
        with self.assertRaises(ValueError): hs.validate_rows(bad, keys, [], per)

    def test_row_order_changes_nothing(self):
        data, keys, per = rows(); kw = dict(bootstrap_seed=3, replicates=1000, per_stratum=per)
        for f in (hs.score, hs.calibration): self.assertEqual(f(data, keys, [], **kw), f(data[::-1], keys[::-1], [], **kw))

    def test_rows_that_cannot_be_true_are_refused(self):
        data, keys, per = rows()
        for arm, change in ((("NONE", 0), dict(pre_targets=8, final_targets=8 + data[0][1]["NONE", 0]["targets"])), (("FULL", 0), dict(accepted=100, blocked=1180)),
                            (("NEAR", 100), dict(packets=(101, 0))), (("NONE", 0), dict(packets=(1, 0))), (("FULL", 0), dict(packets=(4801, 0))), (("NEAR", 100), dict(packets=(1,)))):
            bad = copy.deepcopy(data); bad[0][1][arm].update(change)
            with self.assertRaises(ValueError, msg=(arm, change)): hs.validate_rows(bad, keys, [], per)

    def test_calibration_gate(self):
        def made(shift):                                          # targets = cells/20 on average, or shift more
            g = random.Random("gate"); data, keys, per = rows(per=20, all=200)
            for k, (_, row) in enumerate(data):
                for a in hr.ARMS: c = 300 if a[0] in ("FULL", "NEAR") else 200; t = c // 20 + (1 if k % 2 else -1) * g.randrange(4) + shift; row[a].update(cells=c, targets=t, final_targets=9 + t)
            return data, keys, dict(bootstrap_seed=5, replicates=1000, per_stratum=per)
        data, keys, kw = made(0); metrics, gate = hs.judge(data, keys, [], **kw)
        self.assertEqual(set(gate), {("NONE", 0), ("FULL", 0), ("NEAR", 100), ("RANDOM", 100), ("ROTATED", 100)})
        self.assertTrue(all(v[-1] for v in gate.values())); self.assertEqual(metrics, hs.score(data, keys, [], **kw)); self.assertEqual(metrics["P1"][-1], "SUPPORTED")
        mean = sum(r["FULL", 0]["targets"] - r["FULL", 0]["cells"] / 20 for _, r in data) / len(data); self.assertAlmostEqual(gate["FULL", 0][0], mean, 9)
        data, keys, kw = made(3); metrics, gate = hs.judge(data, keys, [], **kw)
        self.assertFalse(any(v[-1] for v in gate.values())); self.assertEqual({v[-1] for v in metrics.values()}, {"NO VERDICT"})


if __name__ == "__main__": unittest.main()
