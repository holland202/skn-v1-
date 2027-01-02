"""ChatGPT's interval (independent/scorer.py) against interval2.py on 400 made-up samples of many shapes, and on the ends that decide a verdict. No study world."""
import sys, numpy as np
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/independent"]
import interval2, contrasts, scorer
r = np.random.default_rng(11); worst = 0.0; none = 0; words = {}
for k in range(400):
    n = int(r.choice([1, 2, 30, 400, 1000, 4000])); a = float(r.choice([0.01, 0.01 / 14])); kind = k % 8
    d = [lambda: r.normal(r.uniform(-.02, .02), .01, n), lambda: r.uniform(-1, 1, n), lambda: r.choice([-1., 1.], n), lambda: np.zeros(n), lambda: np.ones(n), lambda: -np.ones(n), lambda: np.r_[np.ones(n // 2), -np.ones(n - n // 2)], lambda: (r.random(n) < .03) * r.uniform(-1, 1, n)][kind]()
    d = np.clip(d, -1, 1); p = interval2.interval(d, worlds=n, alpha=a); q = scorer.interval(d, a); assert (p is None) == (q[0] is None), (k, p, q)
    if p is None: none += 1
    else: worst = max(worst, abs(p[0] - q[0]), abs(p[1] - q[1]))
    w = contrasts.verdict(p); assert w == scorer.verdict(*q); words[w] = words.get(w, 0) + 1
for b in ((.005, 1.), (-1., -.005), (-.005, 0.), (0., .005), (.0050000001, 1.), (-1., -.0050000001), (-.0049999, .0049999)): assert contrasts.verdict(b) == scorer.verdict(*b)
print("400 samples, largest difference", worst, "| no interval:", none, "|", words)
