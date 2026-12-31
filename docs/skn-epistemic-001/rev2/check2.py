"""Second program for Revision 2, same author, no line shared with engine2.py. It follows one slot history at a time through whole tables of numbers
and works the landscape out bit by bit. Agreement of the two is a self-test, not independent validation."""
import hashlib
import math
import struct

import tapes2

RATE = {"FAULTY": 0.03, "CHANGING": 0.0, "BOTH": 0.12, "RATE00": 0.0, "RATE01": 0.01, "RATE06": 0.06, "RATE12": 0.12}
MOVES = {"CHANGING", "BOTH"}
LIMIT = float.fromhex("0x1.b27247aff148fp-5")


def expected(tape, env, arm, measure=True):
    phi = [list(r) for r in tape.phi0]
    out, truth_rows, memo = [], [], {}

    def truth(x):
        if x not in memo:
            bit = [(x // 2 ** b) % 2 for b in range(20)]
            memo[x] = math.fsum(phi[l][sum(bit[(l + j) % 20] * 2 ** j for j in range(7))] for l in range(20)) / 20
        return memo[x]

    def sensor(t, i, x):
        raw = tape.u_unif[t - 1][i] if tape.u_glitch[t - 1][i] < RATE[env] else truth(x) + 0.015 * tape.z_gauss[t - 1][i]
        return 0.0 if raw < 0 else 1.0 if raw > 1 else raw

    who, place, number, when, idle, nxt = list(range(16)), list(tape.init), [], [1] * 16, [0] * 16, [None] * 16
    number = [sensor(1, i, place[i]) for i in range(16)]
    born = 16
    for t in range(1, 201):
        if t > 1:
            if env in MOVES and t in tape.shifts:
                for l, row in tape.shifts[t]: phi[l] = list(row)
                memo.clear()
            before = (list(place), list(number), list(when))
            gone = set(tape.victims.get(t, ()))
            for i in sorted(gone):
                who[i], idle[i], nxt[i] = born, 0, None
                born += 1
                if arm == "B":
                    place[i] = tape.fallback[t - 1][i]; number[i] = sensor(t, i, place[i]); when[i] = t
                    out.append(f"R {t} {i} BLANK - -")
                    continue
                near = sorted({(i + 1) % 16, (i + 2) % 16, (i + 14) % 16, (i + 15) % 16} - gone)
                told = {j: struct.unpack("f", struct.pack("f", before[1][j]))[0] for j in near}
                if arm.startswith("R"):
                    a = near[math.floor(tape.pick1[t - 1][i] * len(near))]
                    left = [j for j in near if j != a]
                    b = left[math.floor(tape.pick2[t - 1][i] * len(left))]
                else:
                    a = min(j for j in near if told[j] == max(told.values()))
                    left = {j: told[j] for j in near if j != a}
                    b = min(j for j in left if left[j] == max(left.values()))
                    if arm.startswith("S"): a, b = b, a
                place[i] = before[0][a]
                if arm.endswith("A"):
                    word, number[i], when[i] = "ADOPT", told[a], before[2][a]
                    other = place[i] ^ 2 ** tape.flips[t - 1][i]
                    got = sensor(t, i, other)
                    if got > number[i]: place[i], number[i], when[i] = other, got, t
                    else: idle[i] = 1
                else:
                    number[i], when[i] = sensor(t, i, place[i]), t
                    off = abs(number[i] - told[a]) > LIMIT
                    word = {"V": "VISIT", "T": "TWO", "C": "MISMATCH" if off else "MATCH"}[arm[1]]
                    if word in ("TWO", "MISMATCH"): nxt[i] = (before[0][b], told[b])
                out.append(f"R {t} {i} {word} {a} {b}")
            for i in range(16):
                if i in gone: continue
                if nxt[i]:
                    other, claim = nxt[i]
                    got = sensor(t, i, other)
                    fits = arm[1] == "C" and not abs(got - claim) > LIMIT
                    out.append(f"L {t} {i} " + ("CONFIRMED" if fits else "BETTER" if got > number[i] else "STAYED"))
                    if fits or got > number[i]: place[i], number[i], when[i] = other, got, t
                    nxt[i] = None
                elif idle[i] == 25:
                    number[i], when[i], idle[i] = sensor(t, i, place[i]), t, 0
                else:
                    other = place[i] ^ 2 ** tape.flips[t - 1][i]
                    got = sensor(t, i, other)
                    if got > number[i]: place[i], number[i], when[i], idle[i] = other, got, t, 0
                    else: idle[i] += 1
        for i in range(16):
            out.append(f"S {t} {i} {who[i]} {place[i]} {float(number[i]).hex()} {when[i]} {idle[i]} " + ("-" if nxt[i] is None else f"{nxt[i][0]}:{nxt[i][1].hex()}"))
        if measure: truth_rows.append([truth(x) for x in place])
    sha = hashlib.sha256(("\n".join(out) + "\n").encode()).hexdigest()
    if not measure: return out, sha, None, None
    first_ten = [truth_rows[e + s - 1][i] for e in range(20, 191, 10) for i in tape.victims[e] for s in range(10)]
    late = [v for row in truth_rows[20:] for v in row]
    return out, sha, math.fsum(first_ten) / 360, math.fsum(late) / 2880
