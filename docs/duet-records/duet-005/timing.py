import sys, time, random, pickle; sys.path.insert(0, sys.argv[1]); from statistics import mean, stdev
import handover_score as hs; from handover_runner import ARMS; from test_handover_runner import fixture; from handover_runner import run_fixture
g = random.Random(1); keys = [5000 + i for i in range(256)] + [15000 + i for i in range(256)]
b = lambda: dict(cells=g.randrange(150, 300), targets=9, pre_targets=9, final_targets=18, accepted=1200, blocked=80, newcomer=(1,) * 80, packets=(0, 0))
rows = [(s, {a: b() for a in ARMS}) for s in keys]; t = time.time(); hs.score(rows, keys, [], bootstrap_seed=1, replicates=2000); t = time.time() - t
print('scorer, 512 maps, 100000 resamples: about', round(t * 50), 's'); t = time.time(); run_fixture(fixture(), (1, 2)); t = time.time() - t; print('runner, one map, 28 arms:', round(t, 2), 's; 512 maps', round(t * 512 / 60), 'min')
R = [r for i in range(4) for r in pickle.load(open(f'fg{i}.pkl', 'rb'))]
for lay, sel in (('uniform', lambda s: s < 10000), ('clustered', lambda s: s >= 10000)):
    e = [r[1]['T'][1] - r[1]['T'][0] / 20 for r in R if sel(r[0])]; print(lay, 'sd of targets minus cells/20 per map', round(stdev(e), 2))
import math
sd_t, sd_c = ((4.89**2 + 8.58**2) / 2) ** .5, ((1.82**2 + 1.79**2) / 2) ** .5
for n, sd in (('targets', sd_t), ('cells/20', sd_c)): print(n, 'half width, 512 maps, six comparisons', round(2.638 * sd / 512 ** .5, 2))
