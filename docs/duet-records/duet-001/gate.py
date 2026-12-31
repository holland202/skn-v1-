import sys; sys.argv = ['x', sys.argv[1]]
from multiprocessing import Pool
exec(open('lossy.py').read().split("if __name__")[0])
V = (1 << 1600) - 1
def g(a):
    arm, loss, s = a; K.run(s, arm, loss, False); m = K.SNAP.pop(); pool = H.handover(m, 0, 0, 'FULL'); r = []
    for w in (0, 1):
        x = pool ^ m[w]; u = pool | m[w]; f = lambda q: ((q | q >> 1600 | q >> 3200) & V).bit_count()
        r.append((1 - f(x) / 1600, 1 - f(x) / f(u)))
    return a[:2], r
if __name__ == '__main__':
    out = {}
    with Pool() as p:
        for k, r in p.imap(g, [(a, l, s) for a in ('T', 'ONCE', 'ACK') for l in (0, .2, .5, .8) for s in SEEDS]): out.setdefault(k, []).extend(r)
    for k, r in out.items(): print(k, 'gate as proposed (of 1600 cells): passes', sum(a >= .95 for a, _ in r), 'of', len(r), 'worst', round(100 * min(a for a, _ in r), 1), '| over known cells: passes', sum(b >= .95 for _, b in r), 'of', len(r), 'worst', round(100 * min(b for _, b in r), 1))
