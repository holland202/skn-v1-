"""How wide are the intervals of the target audit in SWARM-KNOWLEDGE-003? 256 used maps, published runs of search.py, no handover arm.
Usage: python3 audit_width.py PATH_TO_eight-searchers RA"""
import os, sys, math, statistics
sys.path.insert(0, os.path.abspath(sys.argv[1])); sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from statistics import NormalDist
import search
def one(job):
    seed, mode = job; frames = []; search.run(seed, mode, 0, frames); targets = frames[0][1]; after = frames[-1][2] - frames[80][2]
    return seed, mode, len(after), len(targets & after)
if __name__ == '__main__':
    seeds = list(range(128)) + list(range(10000, 10128)); modes = sys.argv[2]
    with ProcessPoolExecutor(4) as pool: rows = list(pool.map(one, [(s, m) for s in seeds for m in modes], chunksize=4))
    z = NormalDist().inv_cdf(1 - .01 / 44); print('limit factor %.3f' % z)
    for name, keep in (('uniform', lambda s: s < 10000), ('clustered', lambda s: s >= 10000)):
        by = {m: {s: (c, t) for s, mm, c, t in rows if mm == m and keep(s)} for m in modes}
        for m in modes:
            d = [t - c / 20 for c, t in by[m].values()]; sd = statistics.stdev(d); print('%-9s %s cells after step 80 %.0f, spread %.2f, half width with 256 maps %.2f, maps needed for a half width of 0.25: %d' % (name, m, statistics.fmean(c for c, _ in by[m].values()), sd, z * sd / 16, (z * sd / .25) ** 2))
        a, b = modes[0], modes[-1]; d = [(by[a][s][1] - by[a][s][0] / 20) - (by[b][s][1] - by[b][s][0] / 20) for s in by[a]]; sd = statistics.stdev(d); print('%-9s %s minus %s spread %.2f, half width %.2f' % (name, a, b, sd, z * sd / 16))
