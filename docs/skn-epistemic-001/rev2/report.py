"""Reads the finished worlds and prints the answers.   python3 report.py --in DIR
Primary: 14 intervals (PLAN section 7). Everything after them is description without a verdict."""
import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path

import contrasts as c
from interval2 import interval


def load(folder, worlds=4000, chunk=50):
    files = [Path(folder) / f"worlds_{k:04d}.jsonl" for k in range(0, worlds, chunk)]
    if [f for f in files if not f.exists()]: sys.exit("STOPPED: not all worlds are finished, nothing is shown")
    text = "".join(f.read_text() for f in files); rows = [json.loads(line) for line in text.splitlines()]
    if [r["world"] for r in rows] != list(range(worlds)): sys.exit("STOPPED: worlds missing, twice or out of order")
    return rows, hashlib.sha256(text.encode()).hexdigest()


def column(rows, env, arm, measure): return [float.fromhex(r[f"{env} {arm}"][1 + c.MEASURES.index(measure)]) for r in rows if f"{env} {arm}" in r]


def difference(rows, env, a, b, measure): return [x - y for x, y in zip(column(rows, env, a, measure), column(rows, env, b, measure))]


def primary(rows):
    out = {}
    for q, (env, a, b) in c.QUESTIONS.items():
        for m in c.MEASURES:
            d = difference(rows, env, a, b, m); bounds = interval(d, worlds=len(rows), alpha=c.ALPHA); out[f"{q} {m}"] = (statistics.fmean(d), bounds, c.verdict(bounds))
    return out


def controls(rows):
    """Can the instrument say no, and can it say yes? Null: Q2 with the sign drawn per world from the world's number. Positive: without any wrong reading and in a world that stands still, the highest claim has to beat a random one."""
    d = difference(rows, "FAULTY", "HV", "HA", "FIRST"); coin = [1 - 2 * (hashlib.sha256(f"null {r['seed']}".encode()).digest()[0] & 1) for r in rows]
    null = interval([a * b for a, b in zip(d, coin)], worlds=len(rows), alpha=0.01); p = difference(rows, "RATE00", "HV", "RV", "FIRST"); good = interval(p, worlds=len(p), alpha=0.01)
    return ("null control", null, null is not None and null[0] <= 0 <= null[1]), ("positive control", good, good is not None and good[0] > 0)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--in", dest="folder", required=True); rows, digest = load(p.parse_args().folder)
    print(f"{len(rows)} worlds, SHA-256 of all results {digest}\n\nPRIMARY: family error {c.FAMILY}, margin {c.MARGIN}")
    for name, (mean, bounds, word) in primary(rows).items():
        env, a, b = c.QUESTIONS[name[:2]]; print(f"{name:9} {env:8} {a} - {b:2} {mean:+.4f} " + ("[none]" if bounds is None else f"[{bounds[0]:+.4f}, {bounds[1]:+.4f}]") + f" {word}")
    print("\nCONTROLS (99 percent each)")
    for name, bounds, ok in controls(rows): print(f"{name:17} [{bounds[0]:+.4f}, {bounds[1]:+.4f}] {'as it has to be' if ok else 'FAILED: read the primary answers with this in mind'}")
    print("\nDESCRIPTION, no verdicts. Means per arm (standard error of the mean)")
    arms = sorted({k.split()[1] for k in rows[0] if " " in k}); envs = ["FAULTY", "CHANGING", "BOTH", "RATE00", "RATE01", "RATE06", "RATE12"]
    for m in c.MEASURES:
        print(m)
        for env in envs: print(f"  {env:8} n={len(column(rows, env, 'B', m))} " + " ".join(f"{arm} {statistics.fmean(v):.4f}({statistics.stdev(v) / len(v) ** 0.5:.4f})" for arm in arms for v in [column(rows, env, arm, m)]))
    print("\nWhere believing the best turns bad, by share of wrong readings (first 1,000 worlds)")
    first = rows[:1000]
    for m in c.MEASURES:
        for a, b in (("RV", "HV"), ("HA", "B"), ("HC", "HV")):
            print(f"  {m:5} {a} - {b:2} " + " ".join(f"{rate}: {statistics.fmean(d):+.4f}({statistics.stdev(d) / len(d) ** 0.5:.4f})" for rate, env in (("0", "RATE00"), ("1%", "RATE01"), ("3%", "FAULTY"), ("6%", "RATE06"), ("12%", "RATE12")) for d in [difference(first, env, a, b, m)]))


if __name__ == "__main__": main()
