import sys; sys.path.insert(0, sys.argv[1])
import random; from handover_phase import double_half_gap_contrast as L2
g = random.Random('algebra'); n = 0
for _ in range(20000):
    v, a, o = ([g.randrange(3) for _ in range(80)] for _ in 'van'); V, N, O = sum(v), sum(a), sum(o)
    assert L2(v, a, o) == -2 * (N - O) + (V - O); n += 1
print(n, 'triples: twice L == -2*[(NEAR-NONE) - 0.5*(VETERAN-NONE)]')
