"""Snapshot structure under lost messages, from K10's own simulator. No targets or other outcomes read."""
import importlib.util, sys
from multiprocessing import Pool
from statistics import mean
sys.dont_write_bytecode = True
EX = sys.argv[1]; sys.path.insert(0, EX)
import handover as H
def load(path, a, b):
    src = open(path).read(); assert src.count(a) == 1
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader('k10', loader=None)); m.__file__ = path; m.SNAP = []
    exec(compile(src.replace(a, b), path, 'exec'), m.__dict__); return m
K = load(EX + '/../../scripts/k10_lossy_links.py', "        if t == 80 and removed:\n", "        if t == 80:\n            SNAP.append(mask[:])\n        if t == 80 and removed:\n")
SEEDS = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 10000.5, 10001.5, 10002.5, 10003.5]
def job(a):
    arm, loss, s = a; K.run(s, arm, loss, False); m = K.SNAP.pop(); pool = H.handover(m, 0, 0, 'FULL')
    return a[:2], [((m[w] & ~pool).bit_count(), (pool & ~m[w]).bit_count(), pool.bit_count()) for w in (0, 1)]
if __name__ == '__main__':
    jobs = [(a, l, s) for a in ('T', 'ONCE', 'ACK') for l in (0, .2, .5, .8, .95) for s in SEEDS]
    out = {}
    with Pool() as p:
        for k, r in p.imap(job, jobs): out.setdefault(k, []).extend(r)
    for (arm, loss), r in out.items():
        ag = [1 - (x + y) / (z + x) for x, y, z in r]; ag2 = [1 - (x + y) / 4800 for x, y, z in r]
        print(f'10 {arm:4} lost {loss:4} | held only by the replaced walker: max {max(x for x, *_ in r):3} | FULL minus VETERAN: mean {mean(y for _, y, _ in r):5.1f} max {max(y for _, y, _ in r):3} | worst agreement: over known facts {100*min(ag):5.1f} %, over all 4800 possible facts {100*min(ag2):5.1f} %')
