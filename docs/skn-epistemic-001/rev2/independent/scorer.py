"""Independent implementation of PLAN-REV2 section 7, third text."""
import hashlib
import math
import re

import numpy as np


# Environment, minuend, subtrahend in numbered question order.
QUESTIONS = (
    ("BOTH", "HA", "B"),
    ("FAULTY", "HV", "HA"),
    ("FAULTY", "RV", "HV"),
    ("CHANGING", "RV", "HV"),
    ("FAULTY", "HC", "HV"),
    ("FAULTY", "HC", "HT"),
    ("CHANGING", "HC", "HV"),
)


def interval(differences, alpha):
    x = (np.asarray(differences, dtype=np.float64) + 1) / 2
    n = len(x)
    threshold = math.log(2 / alpha)
    count = np.arange(1, n + 1, dtype=np.float64)
    running = (0.5 + x.cumsum()) / (count + 1)
    # The observation at i may enter the variance only after its bet.
    past = np.concatenate(([0.0], np.cumsum((x - running) ** 2)[:-1]))
    stake = np.sqrt(2 * threshold / (n * ((0.25 + past) / count)))

    def edge(direction):
        rejected, other = (0., 1.) if direction == 1 else (1., 0.)
        for _ in range(52):
            candidate = (rejected + other) / 2
            distance = candidate if direction == 1 else 1 - candidate
            bet = np.minimum(stake, 0.9 / distance)
            gains = np.log1p(direction * bet * (x - candidate))
            if gains.cumsum().max() >= threshold:
                rejected = candidate
            else:
                other = candidate
        return 2 * rejected - 1

    low, high = edge(1), edge(-1)
    return (None, None) if low > high else (low, high)


def verdict(low, high):
    if low is None:
        return "NO INTERVAL"
    if low > 0.005:
        return "BETTER"
    if high < -0.005:
        return "WORSE"
    if low > -0.005 and high < 0.005:
        return "NO RELEVANT DIFFERENCE"
    return "UNDECIDED"


def answers(rows, randomness):
    if len(rows) != 4000 or any(type(r["world"]) is not int or r["world"] != j
                                for j, r in enumerate(rows)):
        raise ValueError("Expected worlds 0 through 3999 in order")
    if not re.fullmatch("[0-9a-f]{64}", randomness):
        raise ValueError("Invalid randomness")

    def paired(env, left, right, index):
        a, b = f"{env} {left}", f"{env} {right}"
        data = rows[:1000] if env == "RATE00" else rows
        pairs = []
        for row in data:
            u = float.fromhex(row[a][index])
            v = float.fromhex(row[b][index])
            if not (0 <= u <= 1 and 0 <= v <= 1):
                raise ValueError("Endpoint outside unit interval")
            pairs.append(u - v)
        return np.array(pairs)

    prefix = f"SKN-EPISTEMIC-001 R2|NULL_COIN|{randomness}|"
    null = paired("FAULTY", "HV", "HA", 1)
    for j in range(len(null)):
        if hashlib.sha256((prefix + str(j)).encode("ascii")).digest()[0] & 1:
            null[j] *= -1
    a, b = interval(null, 0.01)
    c, d = interval(paired("RATE00", "HV", "RV", 1), 0.01)
    result = {
        "null control": [a, b, a is not None and a <= 0 <= b],
        "positive control": [c, d, c is not None and c > 0],
    }
    for q, triple in enumerate(QUESTIONS, 1):
        for index, measure in enumerate(("FIRST", "TEAM"), 1):
            bounds = interval(paired(*triple, index), 0.01 / 14)
            result[f"Q{q} {measure}"] = [*bounds, verdict(*bounds)]
    return result
