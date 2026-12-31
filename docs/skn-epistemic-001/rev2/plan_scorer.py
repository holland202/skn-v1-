"""The 14 answers and the two controls once more, in plain Python. Which arm is subtracted from which, and in which world, is read out of the tables in the text of the plan and not out of contrasts.py; the interval is
written from the plan's formulas. report.py compares both and stops at any difference. independent/scorer.py is the same thing by ChatGPT and has the same interface:

    answers(rows, randomness) -> {"Q1 FIRST": [low, high, "BETTER"], ..., "Q7 TEAM": [...], "null control": [low, high, True], "positive control": [low, high, True]}

rows is the list of worlds as release.py writes it: {"world": j, "seed": s, "tape": "...", "FAULTY HV": [trace, FIRST, TEAM], ...}, the means as float.hex(). low and high are None if there is no interval."""
import hashlib
import math
import re
from pathlib import Path


def interval(d, a):
    """PLAN section 7, 'The interval'."""
    x = [(v + 1) / 2 for v in d]; n = len(x); goal = math.log(2 / a); total = squares = 0.0; v = 0.25; stake = []
    for t, now in enumerate(x, 1):
        stake.append(math.sqrt(2 * goal / (n * v))); total += now; mean = (0.5 + total) / (t + 1); squares += (now - mean) ** 2; v = (0.25 + squares) / (t + 1)

    def rejected(m, side):
        room = m if side > 0 else 1 - m; wealth = 0.0
        for s, now in zip(stake, x):
            wealth += math.log1p(side * (min(s, 0.9 / room) if room > 0 else s) * (now - m))
            if wealth >= goal: return True
        return False

    ends = []
    for side, out, inside in ((1, 0.0, 1.0), (-1, 1.0, 0.0)):
        if rejected(out, side):
            for _ in range(52):
                m = (out + inside) / 2
                if rejected(m, side): out = m
                else: inside = m
        ends.append(out)
    return (None, None) if ends[0] > ends[1] else (2 * ends[0] - 1, 2 * ends[1] - 1)


def word(low, high):
    """No interval is looked at first, so that an empty one is never a win."""
    if low is None: return "NO INTERVAL"
    return "BETTER" if low > 0.005 else "WORSE" if high < -0.005 else "NO RELEVANT DIFFERENCE" if low > -0.005 and high < 0.005 else "UNDECIDED"


def answers(rows, randomness, plan=Path(__file__).resolve().parent / "PLAN-REV2.md"):
    text = Path(plan).read_text(encoding="utf8"); table = re.findall(r"^\| (Q\d) \| (\w+) \| (\w+) - (\w+) \|", text, re.M); worlds = {w: int(n.replace(",", "")) for w, n in re.findall(r"^\| (FAULTY|CHANGING|BOTH) \|.*?\| ([\d,]+) \|", text, re.M)}
    if [q for q, *_ in table] != [f"Q{i}" for i in range(1, 8)] or len(worlds) != 3: raise ValueError("the tables of the plan cannot be read")
    by = {r["world"]: r for r in rows}
    if len(by) != len(rows): raise ValueError("a world twice")

    def apart(world, plus, minus, place, n): return [float.fromhex(by[j][f"{world} {plus}"][place]) - float.fromhex(by[j][f"{world} {minus}"][place]) for j in range(n)]

    out = {}
    for q, world, plus, minus in table:
        for place, measure in ((1, "FIRST"), (2, "TEAM")): low, high = interval(apart(world, plus, minus, place, worlds[world]), 0.01 / 14); out[f"{q} {measure}"] = [low, high, word(low, high)]
    _, world, plus, minus = table[1]; d = apart(world, plus, minus, 1, worlds[world])
    turned = [-v if hashlib.sha256(f"SKN-EPISTEMIC-001 R2|NULL_COIN|{randomness}|{j}".encode()).digest()[0] % 2 else v for j, v in enumerate(d)]
    low, high = interval(turned, 0.01); out["null control"] = [low, high, low is not None and low <= 0 <= high]
    low, high = interval(apart("RATE00", "HV", "RV", 1, 1000), 0.01); out["positive control"] = [low, high, low is not None and low > 0]
    return out
