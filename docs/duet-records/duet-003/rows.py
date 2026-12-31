"""Published rows of SWARM-KNOWLEDGE-001 only. No new maps."""
import csv, sys
from statistics import mean, stdev
from collections import defaultdict
R = list(csv.DictReader(open(sys.argv[1])))
d = defaultdict(dict)
for r in R: d[r['layout'], r['loss'], r['mode']][r['seed']] = (int(r['targets']), int(r['unique']) / 20)
print('layout loss mode   n  targets  cells/20   diff/SE')
zs = []
for k in sorted(d):
    v = list(d[k].values()); e = [a - b for a, b in v]; se = stdev(e) / len(e) ** .5; zs.append(mean(e) / se)
    print(*k, len(v), f'{mean(a for a, _ in v):8.2f} {mean(b for _, b in v):8.2f} {zs[-1]:8.2f}')
print('largest |diff/SE|', round(max(map(abs, zs)), 2), 'of', len(zs))
print('paired differences: sd(targets), sd(cells/20), ratio')
rat = []
for lay in ('uniform', 'clusters'):
    for loss in '01':
        for x, y in ('DA', 'EA', 'CA', 'DE'):
            a, b = d[lay, loss, x], d[lay, loss, y]
            t = stdev(a[s][0] - b[s][0] for s in a); c = stdev(a[s][1] - b[s][1] for s in a); rat.append(t / c)
            print(lay, loss, x + '-' + y, f'{t:.2f} {c:.2f} {t / c:.2f}')
print('ratio min, mean, max', round(min(rat), 2), round(mean(rat), 2), round(max(rat), 2))
