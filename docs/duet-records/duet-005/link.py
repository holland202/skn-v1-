import sys; sys.path.insert(0, sys.argv[1]); from handover_runner import make_world
from statistics import mean, stdev
for lay, starts in (('uniform', (0, 1000)), ('clustered', (10000, 11000))):
    v = []
    for a in starts:
        for s in range(a, a + 256):
            w = make_world(s); v.append(sum(w.requirements[z] < 0 for z in w.targets))
    print(lay, len(v), 'used maps: targets on open ground', round(mean(v), 3), 'of 80, expected 40, distance in SE', round((mean(v) - 40) / (stdev(v) / len(v) ** .5), 2))
