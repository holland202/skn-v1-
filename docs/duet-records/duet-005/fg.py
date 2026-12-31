"""Maps already used and published only (0-255, 1000-1255 and the same +10000). Modes S and T without any handover arm."""
import sys, random, pickle; from statistics import mean, stdev
sys.path.insert(0, sys.argv[1]); import search
from handover_runner import make_world, ring_tick; from handover_phase import State
part = int(sys.argv[2]); seeds = [a + i for a in (128, 1000, 10128, 11000) for i in range(0, 128, 2)][part::4]
rows = []; same = 0
for s in seeds:
    w = make_world(s); f = {}
    for m in 'ST':
        fr = []; search.run(s, m, False, fr); new = fr[160][2] - fr[80][2]; f[m] = (len(new), len(new & fr[0][1]))
    ok = tuple(fr[0][0]) == w.start and fr[0][1] == w.targets; st = State(w.start, (0,) * 8, frozenset())
    if part == 0 and len(rows) < 24:                                       # first half of the runner on real terrain
        for t in range(80): st, a, _ = ring_tick(st, w.requirements, w.draws[8 * t:8 * t + 8]); ok &= (st.positions, set(st.visited)) == (tuple(fr[t + 1][0]), fr[t + 1][2])
    same += ok; rows.append((s, f, ok))
pickle.dump(rows, open(f'fg{part}.pkl', 'wb'))
