import sys, random
from oracle import *
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else str(EX))
sys.path.append(str(EX))
import handover_phase as hp
from handover import unpack, handover
ARMS = ("NONE", "FULL", "VETERAN", "NEAR", "RANDOM", "ROTATED", "MISPLACED")
O = patched(); ticks = bad = false_claims = 0; surv = {}; worst = None
def compare(tag, state, log, draws, t0):
    global ticks, bad, worst
    for t in range(t0, 160):
        before = state.visited
        state, att, fresh = hp.silent_tick(state, FIXREQ, draws[8 * t:8 * t + 8])
        p, m, first, tr, sent = log[t]; prev = log[t - 1][2] if t else {}
        want = {(i, z) for z, i in first.items() if z not in prev}
        ok = (state.positions, state.masks, set(state.visited), att, set(fresh)) == (p, m, set(first), tr, want)
        ticks += 1
        if not ok:
            bad += 1; worst = worst or (tag, t); return
import os
PICK = os.environ.get('PICK', '').split()
for name, fix in (w for w in worlds() if not PICK or w[0] in PICK):
    FIXREQ = fix[0]; g = random.Random(fix[2]); draws = [g.random() for _ in range(1280)]
    O.FIX, O.LOG, O.HAND = fix, [], None                       # silent from the first tick: mode S
    O.run(0, 'S', False); compare(name + ' S', hp.State(fix[1], (0,) * 8, frozenset()), O.LOG, draws, 0)
    for arm in ARMS:                                           # mode T, handover, silence
        box = {}
        def hand(pos, masks, know, blocked, gap, first):
            old = masks[:]
            s = hp.State(tuple(pos), tuple(masks), frozenset(first))
            box['s'] = s = hp.replace_newcomers(s, arm, 37, [hp.packet_seed('duet fixture', 0, i) for i in (0, 1)])
            for i in (0, 1):
                masks[i] = handover(tuple(old), i, pos[i], arm, 37, seed=hp.packet_seed('duet fixture', 0, i)); know[i], blocked[i], gap[i] = unpack(masks[i], i)
        O.LOG, O.HAND = [], hand
        O.run(0, 'T', False); compare(f'{name} {arm}', box['s'], O.LOG, draws, 80)
        assert O.LOG[159][4] == O.LOG[79][4]
        path = tuple(x[3][2:] for x in O.LOG[80:]); surv.setdefault(name, set()).add(path)
        false_claims += any(not k <= O.LOG[79][2].keys() for k in (unpack(box['s'].masks[i], i)[0] for i in (0, 1)))
bad += hp.packet_seed('a', 0, 0) == hp.packet_seed('b', 0, 0)
print(f'{len(surv)} fixtures, {ticks} ticks compared, {bad} runs differ', worst or '')
print('survivor paths the same in all seven arms:', all(len(v) == 1 for v in surv.values()))
print('runs in which a newcomer starts with a false visited claim:', false_claims)
sys.exit(bool(bad))
