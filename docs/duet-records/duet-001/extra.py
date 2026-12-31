import sys, random; sys.argv = [sys.argv[0], sys.argv[1]]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('check.py').read())
# all pairs
print('1b distance, all origins: mismatches', sum(H.distance(a, z) != d for a in range(1600) for z, d in bfs(a).items()), 'of', 1600 * 1600)
# rotated / mirrored control round the newcomer
G = [(a, b, c, d) for a, b, c, d in [(0,-1,1,0), (-1,0,0,-1), (0,1,-1,0), (-1,0,0,1), (1,0,0,-1), (0,1,1,0), (0,-1,-1,0)]]
loc, tv, tb, iv, ov = [], [], [], [], []
idx, rnd = [], []
for s, (m, k, b, g, pos, req, first) in snaps:
    pool = facts(H.handover(m, 0, 0, 'FULL'))
    for w in (0, 1):
        p = pos[w]; near = facts(H.handover(m, w, p, 'NEAR', 100)); D = bfs(p)
        for a_, b_, c_, d_ in G:
            def tr(c):
                x, y = (c % 40 - p % 40), (c // 40 - p // 40)
                return (p % 40 + a_ * x + b_ * y) % 40 + 40 * ((p // 40 + c_ * x + d_ * y) % 40)
            q = {(kk, tr(c)) for kk, c in near}; assert len(q) == len(near)
            loc.append(sum(D[c] <= 5 for _, c in q))
            tv.append(mean(c in first for kk, c in q if kk == 0))
            B = [(kk, c) for kk, c in q if kk]
            if B: tb.append(mean(req[c] == (1 if kk == 1 else 0) for kk, c in B))
            ov.append(len(q & near))
        idx.append(sum(1 for kk, c in near if kk))
        r = random.Random(1); f = list(pool); e = []
        for _ in range(50):
            r.shuffle(f); e.append(sum(1 for kk, c in sorted(f, key=lambda z: D[z[1]])[:100] if kk))
        rnd.append(mean(e))
print('7b turned or mirrored round the newcomer: facts within 5 steps', round(mean(loc), 1), '| visited marks true anyway', round(100 * mean(tv), 1), '% | block marks true anyway', round(100 * mean(tb), 1), '% | facts unchanged', round(mean(ov), 1), 'of 100')
print('6b block marks in NEAR(100): ties by index', round(mean(idx), 1), '| ties at random', round(mean(rnd), 1))
base = mean(len(t[1][6]) / 1600 for t in snaps); print('   share of cells visited by step 80', round(100 * base, 1), '%')
