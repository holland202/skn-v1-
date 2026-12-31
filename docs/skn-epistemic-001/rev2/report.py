"""Reads the released worlds and prints the answers.   python3 report.py --in RESULTS.jsonl [--forecasts DIR] [--workers 4]
Before anything is printed, every world is run again from its seed, so a results file that release.py did not write passes only if every number in it is right. Then two more programs work out all
intervals and verdicts: plan_scorer.py, wired from the text of the plan, and ChatGPT's independent/scorer.py. One difference and nothing is printed.
Order: where the numbers come from, the two controls, the 14 primary answers (PLAN section 7) with the three forecasts, then description without a verdict."""
import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path

import contrasts as c
import final
import gate
import plan_scorer
import release
from interval2 import interval

WHO = ("Claude", "ChatGPT", "Gemini")
VERDICTS = ("BETTER", "WORSE", "NO RELEVANT DIFFERENCE", "UNDECIDED")


def load(path):
    """Header and rows. The header has to be the panel that approval, lock and signature give today; the rows have to be complete."""
    top, body = Path(path).read_bytes().split(b"\n", 1); head = json.loads(top, object_pairs_hook=gate.unique); content = head.pop("body")
    if head != final.panel(head["signature"]): raise ValueError("these results belong to another approval, lock or random number")
    if hashlib.sha256(body).hexdigest() != content: raise ValueError("the results were changed after the release")
    rows = [json.loads(line, object_pairs_hook=gate.unique) for line in body.decode().splitlines()]
    final.check_rows(rows, list(enumerate(final.seeds(head["randomness"])))); return head, rows


def column(rows, env, arm, measure):
    """World number -> mean."""
    return {r["world"]: float.fromhex(r[f"{env} {arm}"][1 + c.MEASURES.index(measure)]) for r in rows if env in final.envs(r["world"])}


def size(env): return final.WORLDS if env in final.MAIN else final.CURVE_WORLDS


def difference(rows, env, a, b, measure):
    """One difference per world, paired by the number of the world and in its order. Every world of this environment has to be there."""
    x, y = column(rows, env, a, measure), column(rows, env, b, measure)
    if not list(x) == list(y) == list(range(size(env))): raise ValueError(f"{env}: not every world has both arms")
    return [x[j] - y[j] for j in x]


def controls(rows, randomness):
    """Can the instrument say no, and can it say yes? Null: Q2 FIRST with the sign of world j turned round when the lowest bit of the first byte of SHA-256(SPAN + 'NULL_COIN|' + randomness + '|' + j) is 1.
    Positive: without any wrong reading and in a world that stands still, the highest claim has to beat a random one."""
    d = difference(rows, "FAULTY", "HV", "HA", "FIRST"); coin = [1 - 2 * (hashlib.sha256(f"{final.SPAN}NULL_COIN|{randomness}|{j}".encode()).digest()[0] & 1) for j in range(len(d))]
    null = interval([a * b for a, b in zip(d, coin)], worlds=len(d), alpha=0.01); p = difference(rows, "RATE00", "HV", "RV", "FIRST"); good = interval(p, worlds=len(p), alpha=0.01)
    return ("null control", null, null is not None and null[0] <= 0 <= null[1]), ("positive control", good, good is not None and good[0] > 0)


def primary(rows):
    out = {}
    for q, (env, a, b) in c.QUESTIONS.items():
        for m in c.MEASURES:
            d = difference(rows, env, a, b, m); bounds = interval(d, worlds=len(d), alpha=c.ALPHA); out[f"{q} {m}"] = (statistics.fmean(d), bounds, c.verdict(bounds))
    return out


def second_opinions(rows, randomness, checks, answers):
    """Both other scorers have to give the same 16 intervals (to 1e-9) and the same words."""
    if (own := str(gate.HERE / "independent")) not in sys.path: sys.path.insert(0, own)
    import scorer
    mine = {name: (*(b or (None, None)), w) for name, b, w in checks} | {k: (*(b or (None, None)), w) for k, (_, b, w) in answers.items()}
    for who, other in (("plan_scorer.py", plan_scorer.answers(rows, randomness)), ("independent/scorer.py", scorer.answers(rows, randomness))):
        if set(other) != set(mine): raise ValueError(f"{who} gives other answers than the plan asks for")
        for k, (low, high, w) in mine.items():
            a, b, v = other[k]; ends = [(low, a), (high, b)]
            if type(v) is not type(w) or v != w or any((x is None) != (y is None) or x is not None and not abs(x - y) <= 1e-9 for x, y in ends): raise ValueError(f"{who} disagrees about {k}")


def forecasts(folder):
    """The guesses whose file has the SHA-256 that was locked. A file that is missing or different counts as not opened."""
    locked = json.loads((gate.HERE / "forecasts" / "COMMITMENTS.json").read_text(), object_pairs_hook=gate.unique)["sha256"]; out = {}
    if set(locked) != set(WHO): raise ValueError("not three locked forecasts")
    for who in WHO:
        f = Path(folder) / f"{who.lower()}.json"; raw = f.read_bytes() if f.is_file() else b""
        if hashlib.sha256(raw).hexdigest() != locked[who]: out[who] = None; continue
        answers = json.loads(raw, object_pairs_hook=gate.unique)["answers"]
        if set(answers) != {f"{q} {m}" for q in c.QUESTIONS for m in c.MEASURES} or any(w not in VERDICTS for _, w in answers.values()): raise ValueError(f"the forecast of {who} has another form")
        out[who] = answers
    return out


show = lambda b: "[no interval]" if b is None else f"[{b[0]:+.4f}, {b[1]:+.4f}]"


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--in", dest="path", required=True); p.add_argument("--forecasts", default=str(gate.HERE / "forecasts")); p.add_argument("--workers", type=int, default=4); a = p.parse_args(argv)
    try: head, rows = load(a.path); release.replay(rows, [(r["world"], r["seed"]) for r in rows], a.workers); checks = controls(rows, head["randomness"]); answers = primary(rows); second_opinions(rows, head["randomness"], checks, answers); guesses = forecasts(a.forecasts)
    except (ValueError, OSError, KeyError, TypeError) as why: final.stop(why)
    print(f"{len(rows)} worlds, lock {head['lock']}, drand round {head['round']}, randomness {head['randomness']}\nEvery world was run again for this report, and three scorers agree on every interval and verdict.\n\nCONTROLS (99 percent each)")
    for name, bounds, ok in checks: print(f"{name:17} {show(bounds)} {'as it has to be' if ok else 'FAILED'}")
    failed = [name for name, _, ok in checks if not ok]; empty = [k for k, v in answers.items() if v[1] is None]
    if failed: print(f"THIS PANEL IS NOT QUALIFIED: {' and '.join(failed)} failed. The answers below are printed for the record and support no conclusion.")
    if empty: print(f"NO INTERVAL for {', '.join(empty)}: every mean was rejected. This needs an explanation and is never a win.")
    print(f"\nPRIMARY{' (NOT QUALIFIED)' if failed else ''}: family error {c.FAMILY}, margin {c.MARGIN}")
    for name, (mean, bounds, word) in answers.items():
        env, x, y = c.QUESTIONS[name[:2]]; print(f"{name:9} {env:8} {x} - {y:2} {mean:+.4f} {show(bounds)} {word}" + "".join(f" | {who} {g[name][0]:+.4f} {g[name][1]}" for who, g in guesses.items() if g))
    print("\nFORECASTS, verdicts right out of 14: " + ", ".join(f"{who} {'not opened' if g is None else sum(g[k][1] == v[2] for k, v in answers.items())}" for who, g in guesses.items()))
    print("\nDESCRIPTION, no verdicts. Means per arm (standard error of the mean)")
    for m in c.MEASURES:
        print(m)
        for env in final.MAIN + final.CURVE: print(f"  {env:8} n={size(env)} " + " ".join(f"{arm} {statistics.fmean(v):.4f}({statistics.stdev(v) / len(v) ** 0.5:.4f})" for arm in final.e.ARMS for v in [list(column(rows, env, arm, m).values())]))
    print(f"\nWhere believing the best turns bad, by share of wrong readings (first {final.CURVE_WORLDS} worlds)")
    for m in c.MEASURES:
        for x, y in (("RV", "HV"), ("HA", "B"), ("HC", "HV")):
            print(f"  {m:5} {x} - {y:2} " + " ".join(f"{rate}: {statistics.fmean(d):+.4f}({statistics.stdev(d) / len(d) ** 0.5:.4f})" for rate, env in (("0", "RATE00"), ("1%", "RATE01"), ("3%", "FAULTY"), ("6%", "RATE06"), ("12%", "RATE12")) for d in [difference(rows, env, x, y, m)[: final.CURVE_WORLDS]]))


if __name__ == "__main__": main()
