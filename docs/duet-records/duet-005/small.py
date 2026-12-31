import sys, random, copy; sys.path.insert(0, sys.argv[1])
from handover_runner import *; import handover_score as hs
g = random.Random('made-up rows')
def base(c, t): return dict(cells=c, targets=t, pre_targets=2, final_targets=2 + t, accepted=1200, blocked=80, newcomer=(1,) * 80, packets=(0, 0))
keys = [5000 + i for i in range(16)] + [15000 + i for i in range(16)]
rows = [(s, {a: base(g.randrange(180, 260), g.randrange(5, 15)) for a in ARMS}) for s in keys]
a = hs.score(rows, keys, [], bootstrap_seed=1, replicates=4000, per_stratum=16)
b = hs.score(rows[::-1], keys, [], bootstrap_seed=1, replicates=4000, per_stratum=16)
print('D. same rows, same seed, reversed order:', a['P1'], b['P1'])
def ok(f):
    try: f(); return 'ACCEPTED'
    except ValueError as e: return f'refused ({e})'
print('E. used seed given as text:', ok(lambda: validate_manifest(keys, ['5000'], 16)))
print('E. empty used list:', ok(lambda: validate_manifest(keys, [], 16)))
print('E. used seed as float 5000.0:', ok(lambda: validate_manifest(keys, [5000.0], 16)))
def edit(**kw):
    r = copy.deepcopy(rows); r[0][1]['NONE', 0].update(kw); return lambda: hs.validate_rows(r, keys, [], 16)
print('pre_targets differ between arms of one map:', ok(edit(pre_targets=5, final_targets=5 + rows[0][1]['NONE', 0]['targets'])))
print('new cells more than accepted moves:', ok(edit(accepted=100, blocked=1180)))
print('packets above the budget (NEAR 100 with 4000 facts):', ok(lambda: hs.validate_rows([(rows[0][0], {**rows[0][1], ('NEAR', 100): {**rows[0][1]['NEAR', 100], 'packets': (4000, 4000)}})] + rows[1:], keys, [], 16)))
W = World((-1,) * 1600, tuple(range(8)), frozenset(range(80)), (0.5,) * 1280)
import dataclasses as dc
for n, w in (('terrain True for 1', dc.replace(W, requirements=(-1,) * 1599 + (True,))), ('terrain 1.0', dc.replace(W, requirements=(-1,) * 1599 + (1.0,))), ('start True', dc.replace(W, start=(True, 0, 2, 3, 4, 5, 6, 7))), ('draw nan', dc.replace(W, draws=(float('nan'),) + W.draws[1:])), ('draw 1.0', dc.replace(W, draws=(1.0,) + W.draws[1:])), ('target 5.0', dc.replace(W, targets=frozenset(list(range(1, 80)) + [100.0])))):
    print('world,', n + ':', ok(lambda: run_fixture(w, (1, 2), arms=(('NONE', 0),))))
print('packet seeds from one wrong label:', ok(lambda: run_fixture(W, (1, 1), arms=(('NONE', 0),))))
import json
try: json.dumps(rows[0][1]); print('rows go to JSON')
except TypeError as e: print('rows to JSON fail:', e)
