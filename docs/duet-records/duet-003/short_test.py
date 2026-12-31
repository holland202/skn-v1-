import random, unittest
from unittest.mock import patch
import search
from handover_phase import State, choose, silent_tick

class OracleTest(unittest.TestCase):
    def test_silent_tick_is_search_mode_s(self):
        req = [(-1, -1, 0, 1)[(3 * (z % 40) + 5 * (z // 40) + (z % 40) * (z // 40) % 7) % 4] for z in range(1600)]
        start = [z for z in range(1600) if req[z] < 0][:16:2]
        rng = random.Random("fixture"); draws = [rng.random() for _ in range(1280)]
        class Fake:                                  # no world generator, no study seed
            def __init__(self, seed): self.feed = iter(draws)
            def shuffle(self, out): out[:] = req
            def sample(self, pool, k): return start[:] if k == 8 else pool[:k]
            def random(self): return next(self.feed)
        with patch("search.random.Random", Fake):
            _, trace = search.run(0, "S", False)
        state, mine = State(tuple(start), (0,) * 8, frozenset()), []
        for t in range(160):
            state, attempts, _ = silent_tick(state, req, draws[8 * t:8 * t + 8])
            mine += attempts
        self.assertEqual(mine, trace)

    def test_gap_first_and_blocked_beats_known(self):
        self.assertEqual(choose(0, 1 << 3201, 0, 0.0), 1)                    # reported gap to the east
        known = sum(1 << z for z in (0, 40, 1, 1560, 39))
        self.assertEqual(choose(0, known | 1 << 1640, 0, 0.0), 1)            # south is known and blocked
