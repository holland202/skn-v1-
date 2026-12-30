"""Why cells/20 is the expected number of targets, exactly and for every arm. No fresh study map is drawn here.

1. The walkers never read the targets: other targets on the same map change no step.
2. The map wraps, and every shift of a target layout is as likely as the layout itself. make_world draws the 80 targets,
   or the 8 centres, evenly from all 1,600 cells and adds wrapped steps to them.
3. Over all 1,600 shifts, 80 targets fall into any fixed set of n cells n*80/1600 = n/20 times on average.
So for the cells that an arm explores, the expected number of targets is cells/20, in both layouts, with no margin.
Assumes only that Python's random numbers behave as random numbers do. Usage: python3 test_handover_targets.py"""
import inspect
import types
import unittest
from fractions import Fraction
from random import Random
import handover_runner as hr
from handover_runner import KNOWN_USED
from test_handover_runner import fixture

ARMS = (("NONE", 0), ("FULL", 0), ("NEAR", 100), ("RANDOM", 100), ("ROTATED", 100))
MAPS = (0, 7, 128, 255, 10000, 10007, 10128, 10255)  # all in KNOWN_USED
SHIFTS = ((1, 0), (0, 1), (13, 29), (39, 39))
COUNTS = ("targets", "pre_targets", "final_targets")


def shifted(cells, a, b):
    return frozenset((z % 40 + a) % 40 + 40 * ((z // 40 + b) % 40) for z in cells)


def walkers_ignore_targets(runner):
    """The same map with three sets of targets: is everything but the target counts the same?"""
    world, seen = fixture(), []
    for targets in (world.targets, shifted(world.targets, 1, 0), frozenset(range(80))):
        other = runner.World(world.requirements, world.start, targets, world.draws)
        rows, prefix, history = runner.run_fixture(other, (11, 12), ARMS, True)
        seen.append(({arm: {k: v for k, v in row.items() if k not in COUNTS} for arm, row in rows.items()}, prefix, history))
    return seen[0] == seen[1] == seen[2]


def layout_shifts(runner):
    """Move what is drawn evenly from all 1,600 cells: do the targets move with it, and nothing else?"""
    original = runner.Random
    try:
        for seed in MAPS:
            runner.Random = original
            plain = runner.make_world(seed)
            for a, b in SHIFTS:
                class Moved(Random):
                    def sample(self, population, k):
                        got = super().sample(population, k)
                        return [z for g in got for z in shifted([g], a, b)] if len(population) == 1600 else got
                runner.Random = Moved
                moved = runner.make_world(seed)
                if moved.targets != shifted(plain.targets, a, b) or (moved.requirements, moved.start, moved.draws) != (plain.requirements, plain.start, plain.draws):
                    return False
    finally:
        runner.Random = original
    return True


def broken(old, new):
    source = inspect.getsource(hr)
    assert source.count(old) == 1, old
    module = types.ModuleType("broken_runner")
    module.__dict__["__name__"] = "broken_runner"
    import sys
    sys.modules["broken_runner"] = module  # dataclass looks its module up
    exec(compile(source.replace(old, new), "broken_runner", "exec"), module.__dict__)
    return module


class TestExpectedTargets(unittest.TestCase):
    def test_maps_are_used_ones(self):
        self.assertLessEqual(set(MAPS), KNOWN_USED)

    def test_walkers_never_read_the_targets(self):
        self.assertTrue(walkers_ignore_targets(hr))

    def test_every_shift_of_a_layout_is_equally_likely(self):
        self.assertTrue(layout_shifts(hr))

    def test_mean_over_all_shifts_is_cells_over_20(self):
        world = fixture()
        rows, prefix, history = hr.run_fixture(world, (11, 12), ARMS, True)
        before = prefix[-1][0].visited
        for seed in (0, 10000):
            targets = hr.make_world(seed).targets
            self.assertEqual(len(targets), 80)
            for arm in ARMS:
                after = history[arm][-1][0].visited - before
                self.assertEqual(len(after), rows[arm]["cells"])
                total = sum(len(shifted(targets, a, b) & after) for a in range(40) for b in range(40))
                self.assertEqual(Fraction(total, 1600), Fraction(rows[arm]["cells"], 20))

    def test_control_a_walker_that_senses_targets_is_noticed(self):
        self.assertFalse(walkers_ignore_targets(broken(
            "silent_tick(prev, world.requirements, world.draws[8*t:8*t+8])",
            "silent_tick(prev, world.requirements, tuple((u+len(world.targets & snapshot.visited)/97)%1 for u in world.draws[8*t:8*t+8]))")))

    def test_control_a_map_with_edges_is_noticed(self):
        self.assertFalse(layout_shifts(broken("x = (z % 40 + round(r.gauss(0, 2))) % 40", "x = min(39, max(0, z % 40 + round(r.gauss(0, 2))))")))

    def test_control_centres_away_from_the_edge_are_noticed(self):
        self.assertFalse(layout_shifts(broken("centers = r.sample(cells, 8)", "centers = r.sample([z for z in cells if 5 <= z % 40 < 35], 8)")))

    def test_control_an_unbroken_copy_passes(self):
        copy = broken('"""Draft mission runner.', '"""Draft  mission runner.')
        self.assertTrue(walkers_ignore_targets(copy) and layout_shifts(copy))


if __name__ == "__main__":
    unittest.main()
