"""How likely is each answer of score7.verdict, for a given true effect and number of maps? Uses the spread seen on development rows.
Usage: python3 power7.py DEVELOPMENT.csv ..."""
import math, random, statistics, sys
import score7
rows = score7.read(sys.argv[1:]); f = {}
for r in rows:
    if r['borders'] == 'hidden' and r['condition'] == '30' and r['arm'] in ('all-near', 'all-learned', 'own-near'): f.setdefault(r['arm'], {})[int(r['seed'])] = int(r['finds'])
own = f['own-near']; near = [f['all-near'][s] - own[s] for s in sorted(own)]; learned = [f['all-learned'][s] - own[s] for s in sorted(own)]
sd = statistics.stdev(near), statistics.stdev(learned); rho = statistics.correlation(near, learned)
print('development: %d maps, nearness %+.2f (sd %.1f), learned %+.2f (sd %.1f), correlation %.2f' % (len(own), statistics.fmean(near), sd[0], statistics.fmean(learned), sd[1], rho))
rng = random.Random(7); names = ['YES, by a', 'YES, but by', 'YES, but wh', 'NO useful', 'NO: ', 'NOT']
print('%6s %14s   ' % ('maps', 'true effects') + '  '.join('%-11s' % n for n in names) + '  half width')
for n in (1024, 2048, 4096, 8192):
    half = [score7.Z * s / math.sqrt(n) for s in sd]
    for e in ((-2, -2), (0, 0), (1, 1), (1.5, 1.5), (2, 2), (statistics.fmean(near), statistics.fmean(learned)), (4, 4), (6, 6)):
        count = dict.fromkeys(names, 0)
        for _ in range(20000):
            a = rng.gauss(0, 1); b = rho * a + math.sqrt(1 - rho * rho) * rng.gauss(0, 1); results = {'K1': (0, 0, 0, 'SUPPORTED'), 'K2': (0, 0, 0, 'SUPPORTED')}
            for p, x, i in (('P1', a, 0), ('P2', b, 1)):
                m = e[i] + x * sd[i] / math.sqrt(n); results[p] = m, m - half[i], m + half[i], ''
            text = score7.verdict(results, []); count[next(k for k in names if text.startswith(k))] += 1
        print('%6d  %+5.1f, %+5.1f   ' % (n, *e) + '  '.join('%-11s' % ('%.1f%%' % (count[k] / 200)) for k in names) + '  %.2f, %.2f' % tuple(half))
