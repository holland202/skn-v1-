"""The error of the whole family of six, resampled from the 20 development worlds: whole worlds are drawn, so the six contrasts keep their dependence.

    python family.py LEDGER ENGINE_FOLDER
"""
import json, math, sys
import numpy as np
from scipy import stats
sys.path.insert(0, sys.argv[2])
import skn_score as sc
rng = np.random.default_rng(list(b"skn-epistemic-001 family"))
rows = {}
for line in open(sys.argv[1]):
    q = json.loads(line.split(" ", 1)[1]); rows.setdefault(q["seed"], {})[q["arm"]] = q["f_bar"]
D = np.array([sc.contrast(rows, w) for w, _, _ in sc.PREDICTIONS.values()])             # 6 contrasts, 20 worlds
truth, runs, block = D.mean(1), 1_000_000, 10_000
Z = np.linalg.cholesky(np.cov(D) + 1e-18 * np.eye(6))                                    # control: normal data with the same covariances
for name, draw in (("the 20 development worlds", lambda b, n: D[:, rng.integers(0, 20, (b, n))]), ("control, normal data with the same covariances", lambda b, n: truth[:, None, None] + np.einsum("ij,jbn->ibn", Z, rng.standard_normal((6, b, n))))):
    for n, total in ((100, runs), (400, runs // 4)):
        crit, wrong = stats.t.ppf(1 - 0.01 / 12, n - 1), 0
        for _ in range(total // block):
            d = draw(block, n); m = d.mean(2); half = crit * d.std(2, ddof=1) / math.sqrt(n)
            wrong += int((np.abs(m - truth[:, None]) > half).any(0).sum())
        p = wrong / total; print(f"{name}, {n} worlds: at least one of six intervals misses in {p:.2%} of {total} panels (promised: at most 1%), standard error {math.sqrt(p * (1 - p) / total):.3%}", flush=True)
