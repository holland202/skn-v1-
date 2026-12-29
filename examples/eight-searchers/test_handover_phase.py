"""Hand-authored fixtures, no study seed, target, map generator or scoring run."""
import unittest
import random
import search
from unittest.mock import patch

from handover_phase import (State, choose, double_half_gap_contrast, packet_seed,
                            replace_newcomers, shortfall, silent_tick)


class PhaseTests(unittest.TestCase):
    base = State((0, 10, 20, 30, 400, 410, 420, 430),
                 (1 << 12, 1 << 13, 1 << 20, 1 << 30, 0, 0, 0, 0),
                 frozenset({12, 13, 20, 30}))
    requirements = (-1,) * 1600

    def test_same_snapshot_and_no_ledger_change(self):
        seen = []
        def fake(masks, walker, position, arm, budget, *, seed):
            seen.append((masks, walker, position, seed))
            return 1 << (100 + walker)
        with patch("handover_phase.handover", side_effect=fake):
            changed = replace_newcomers(self.base, "NONE", 100, (10, 11))
        self.assertEqual(seen, [(self.base.masks, 0, 0, 10), (self.base.masks, 1, 10, 11)])
        self.assertEqual(changed.positions, self.base.positions)
        self.assertEqual(changed.visited, self.base.visited)
        self.assertEqual(changed.masks, (1 << 100, 1 << 101) + self.base.masks[2:])

    def test_silent_survivors_equal_and_no_received_bits(self):
        traces = []
        for arm in ("NONE", "FULL", "VETERAN", "NEAR", "RANDOM", "ROTATED", "MISPLACED"):
            state = replace_newcomers(self.base, arm, 2, (4, 5))
            trace = []
            for _ in range(4):
                prev = state
                state, attempts, fresh = silent_tick(prev, self.requirements, (0.1,) * 8)
                trace.append((attempts[2:], state.positions[2:], state.masks[2:]))
                # Every packet can gain only its own attempted fact.
                for i, z in enumerate(attempts):
                    self.assertEqual(state.masks[i], prev.masks[i] | (1 << z))
                self.assertEqual(state.visited, prev.visited | frozenset(attempts))
            traces.append(trace)
        self.assertTrue(all(trace == traces[0] for trace in traces))

    def test_false_claim_does_not_create_physical_visit(self):
        state = State(self.base.positions, (1 << 999,) + self.base.masks[1:], self.base.visited)
        result, _, fresh = silent_tick(state, self.requirements, (0.1,) * 8)
        self.assertNotIn(999, result.visited)
        self.assertTrue(all(z != 999 for _, z in fresh))
        self.assertTrue(result.masks[0] & (1 << 999))

    def test_block_and_first_visit_tie(self):
        state = State((0, 0, 20, 30, 400, 410, 420, 430), (0,) * 8, frozenset())
        after, attempts, fresh = silent_tick(state, self.requirements, (0.1,) * 8)
        self.assertEqual(attempts[:2], (40, 40))
        self.assertIn((0, 40), fresh)
        self.assertNotIn((1, 40), fresh)
        req = list(self.requirements)
        req[40] = 1
        after, _, fresh = silent_tick(state, req, (0.1,) * 8)
        self.assertEqual(after.positions[:2], (0, 40))
        self.assertEqual(after.masks[0], 1 << 1640)
        self.assertIn((1, 40), fresh)

    def test_mode_t_frontier_routing(self):
        # Tie order at cell 0 is south, east, north, west. All adjacent
        # cells are known; only the east path has an immediate frontier.
        packet = sum(1 << z for z in (0, 40, 1, 1560, 39, 80, 41, 79))
        # South's three non-origin neighbors are known; east leads to 2.
        self.assertEqual(choose(0, packet, 0, 0.0), 1)
        self.assertEqual(choose(0, 0, 0, 0.0), 40)

    def test_silent_tick_is_search_mode_s(self):
        req = [(-1, -1, 0, 1)[(3*(z%40)+5*(z//40)+(z%40)*(z//40)%7)%4] for z in range(1600)]
        start = [z for z in range(1600) if req[z]<0][:16:2]
        rng = random.Random("fixture")
        draws = [rng.random() for _ in range(1280)]
        class Fake:
            def __init__(self, seed): self.feed = iter(draws)
            def shuffle(self, out): out[:] = req
            def sample(self, pool,k): return start[:] if k==8 else pool[:k]
            def random(self): return next(self.feed)
        with patch("search.random.Random", Fake):
            _, trace = search.run(0,"S",False)
        state, mine = State(tuple(start),(0,)*8,frozenset()), []
        for t in range(160):
            state, attempts, _ = silent_tick(state,req,draws[8*t:8*t+8])
            mine += attempts
        self.assertEqual(mine,trace)

    def test_gap_first_and_blocked_beats_known(self):
        self.assertEqual(choose(0,1<<3201,0,0.0),1)
        known = sum(1<<z for z in (0,40,1,1560,39))
        self.assertEqual(choose(0,known | 1<<1640,0,0.0),1)

    def test_false_block_hides_frontier(self):
        # Only east (2) is an unknown reachable frontier. South has
        # no unknown neighbor. Every other cell is marked visited.
        visited = ((1 << 1600) - 1) ^ (1 << 2)
        self.assertEqual(choose(0, visited, 0, 0.0), 1)
        # A false block at the only frontier forces tie-draw fallback.
        self.assertEqual(choose(0, visited | (1 << 1602), 0, 0.0), 40)

    def test_newcomer_observation_not_broadcast(self):
        state = State((0, 10, 20, 30, 400, 410, 420, 430), (0,)*8, frozenset())
        after, trace, fresh = silent_tick(state, self.requirements, (0.0,)*8)
        self.assertEqual(trace, (40,50,60,70,440,450,460,470))
        self.assertEqual(fresh, tuple(enumerate(trace)))
        self.assertEqual(after.masks, tuple(1 << z for z in trace))
        self.assertFalse(any(m & (1 << 40) for m in after.masks[1:]))

    def test_budget_passthrough(self):
        state = replace_newcomers(self.base,"NEAR",1,(4,5))
        self.assertEqual(tuple(m.bit_count() for m in state.masks[:2]),(1,1))

    def test_seed_domain_separation(self):
        seed = packet_seed("synthetic", 0, 0)
        self.assertEqual(seed, packet_seed("synthetic", 0, 0))
        self.assertNotEqual(seed, packet_seed("synthetic", 0, 1))
        self.assertNotEqual(seed, packet_seed("synthetic", 1, 0))
        self.assertNotEqual(seed, packet_seed("different", 0, 0))
        for bad in (None, -1, "0", True):
            with self.assertRaises(ValueError):
                packet_seed("synthetic", bad, 0)

    def test_shortfall_boundary_cases(self):
        def counts(n):
            return (1,) * n + (0,) * (80 - n)
        for v in (0, 1, 8, 40, 80):
            veteran = counts(v)
            none = counts(v // 2)
            self.assertEqual(shortfall(veteran, veteran), 0)
            self.assertEqual(double_half_gap_contrast(veteran, veteran, none), -(v - v // 2))
        self.assertEqual(double_half_gap_contrast(counts(20), counts(15), counts(10)), 0)
        self.assertGreater(double_half_gap_contrast(counts(20), counts(14), counts(10)), 0)
        self.assertLess(shortfall(counts(20), counts(25)), 0)  # improvement beyond veteran
        self.assertEqual(shortfall(counts(10), tuple(reversed(counts(10)))), 0)
        with self.assertRaises(ValueError):
            shortfall((0,) * 79, (0,) * 80)


if __name__ == "__main__":
    unittest.main()
