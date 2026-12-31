"""Second look at the two random arms, which check.py tested too weakly (it passed M7, M10, M11)."""
import sys; from collections import Counter
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
from handover import handover
one = (0, 0, 1 << 820, 0, 0, 0, 0, 0); n = 48000
c = Counter(handover(one, 0, 0, 'MISPLACED', 1, s).bit_length() - 1 for s in range(n))
ok1 = 820 not in c and len(c) == 1599
chi = sum((c[z] - n / 1599) ** 2 / (n / 1599) for z in range(1600) if z != 820)
print('shifts seen', len(c), 'of 1599, zero shift', c[820], ', chi2', round(chi), 'on 1598 df (sd 57)')
m = (0, 0, sum(1 << 16 * i for i in range(100)), 0, 0, 0, 0, 0); k = Counter(); packets = set()
for s in range(20000):
    p = handover(m, 0, 0, 'RANDOM', 25, s); packets.add(p)
    for i in range(100): k[i] += p >> 16 * i & 1
worst = max(abs(v / 20000 - .25) for v in k.values()); ok2 = worst < 5 * (.25 * .75 / 20000) ** .5 and len(packets) > 19990
print('RANDOM(25 of 100): largest error of any fact\'s chance', round(worst, 4), '(5 sd = 0.0153), distinct packets', len(packets), 'of 20000')
nest = all(handover(m, 0, 0, a, 25, 3) & ~handover(m, 0, 0, a, 50, 3) == 0 for a in ('NEAR', 'RANDOM', 'MISPLACED'))
print('smaller packets are part of larger ones', nest); sys.exit(not (ok1 and ok2 and nest and abs(chi - 1598) < 5 * 57))
