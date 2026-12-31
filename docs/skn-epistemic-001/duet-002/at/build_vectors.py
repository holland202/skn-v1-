"""Builds at_vectors.json from Gemini's Review 010, section 5 (AT-01 to AT-08), plus extra vectors X1 to X6.

Every expected value is typed in here from the review or worked out by hand from Revision 1. No engine is imported or run.
Written by Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland, 2026-12-30.
"""
import hashlib
import hmac
import json
import math
import random
import struct
import sys

MASTER = int.from_bytes(b"AT-VECTORS-ONLY!", "big")          # a text label, not a study seed
KEY = hashlib.sha256(b"SKN-EPISTEMIC-001|K_SWARM|" + MASTER.to_bytes(16, "big")).digest()
THETA = float.fromhex("0x1.b27247aff148fp-5")
f32 = lambda v: struct.unpack(">f", struct.pack(">f", v))[0]
hx = lambda v: None if v is None else float(v).hex()


def frame(x, f, t_meas, send, orig, sender, key=KEY, prefix=b"SKN-EPISTEMIC-001|v2|"):
    body = struct.pack(">IfHHBB", x, f, t_meas, send, orig, sender)
    return body + hmac.new(key, prefix + body, hashlib.sha256).digest()


def agent(slot, x=None, f=0.10, t_meas=19, orig=None, stag=0, pending=False, inst=None):
    inst = slot if inst is None else inst
    return [inst, 1000 + slot if x is None else x, hx(f), t_meas, inst if orig is None else orig, stag, int(pending)]


def case(cid, arm, first, last, agents, victims, expect, read=None, land=None, shifts=None, fallback=None, flips=None, frames=None,
         z=None, u_glitch=None, reverse=False, note="", next_inst=16):
    """read: {step: {slot or '*': value}} forces a reading: u_glitch = 0 and u_unif = value. All other cells: u_glitch 0.99, z 0, u_unif 0.5."""
    rows = {}
    for t in range(first, last + 1):
        r = dict(u_glitch=[0.99] * 16, z_gauss=[0.0] * 16, u_unif=[0.5] * 16, fallback=[500 + s for s in range(16)], flips=[0] * 16)
        for s in range(16):
            v = (read or {}).get(t, {}); v = v.get(s, v.get("*"))
            if v is not None: r["u_glitch"][s], r["u_unif"][s] = 0.0, v
            for name, src in (("fallback", fallback), ("flips", flips), ("z_gauss", z), ("u_glitch", u_glitch)):
                v = (src or {}).get(t, {}).get(s)
                if v is not None: r[name][s] = v
        for name in ("u_glitch", "z_gauss", "u_unif"): r[name] = [hx(v) for v in r[name]]
        rows[str(t)] = r
    return dict(id=cid, arm=arm, first_step=first, last_step=last, next_instance=next_inst, note=note,
                agents_before=[agents.get(s, agent(s)) for s in range(16)], landscape=land or dict(default=hx(0.5), set=[]),
                shifts={str(t): s for t, s in (shifts or {}).items()}, victims={str(t): v for t, v in victims.items()}, cells=rows,
                delivered={k: [f.hex() for f in v] for k, v in (frames or {}).items()}, reverse_delivery=reverse, expect=expect)


def state(after, slot, inst, x, f, t_meas, orig, stag, pending=0):
    return dict(kind="state", after=after, slot=slot, value=[inst, x, hx(f), t_meas, orig, stag, pending])


decision = lambda t, slot, what, sender, n: dict(kind="decision", step=t, slot=slot, value=[what, sender, n])
total = lambda tx, rx: dict(kind="bytes", value=[tx, rx])
truth = lambda after, slot, v: dict(kind="truth", after=after, slot=slot, value=hx(v))
dropped = lambda **k: dict(kind="dropped", value=k)
sent = lambda t, to, f: dict(kind="sent", step=t, receiver=to, value=f.hex())


def window(l, x):
    return sum(((x >> ((l + j) % 20)) & 1) << j for j in range(7))


def table(entries, default=0.5):
    """entries: {(locus, state): value} -> sparse landscape."""
    return dict(default=hx(default), set=[[l, window(l, x), hx(v)] for (l, x), v in entries.items()])


def by_rule(land, x):
    """Pin B2 applied by hand to a sparse table: correctly rounded sum of the 20 entries, divided by 20."""
    cell = {(l, u): float.fromhex(v) for l, u, v in land["set"]}
    return math.fsum(cell.get((l, window(l, x)), float.fromhex(land["default"])) for l in range(20)) / 20.0


V = []
# ---- AT-01 ----
for name, sign, want in (("a", -1, "ALLOW"), ("b", 1, "REFUSE_RESIDUAL")):
    r = f32(0.7) + sign * THETA + 6.0e-9
    end = state(20, 0, 16, 1, r, 20, 16, 0) if want == "ALLOW" else state(20, 0, 16, 5, None, None, None, 0, 1)
    V.append(case(f"AT-01{name}", "A3", 20, 20, {2: agent(2, 1, 0.7, 18)}, {20: [0]}, [decision(20, 0, want, 2, 4), end],
                  read={20: {0: r}}, fallback={20: {0: 5}}, note="Slots 1, 14 and 15 hold 0.10, so slot 2 is chosen as if it were alone."))
# ---- AT-02 ----
for name, r, end in (("a", 0.699999994, state(20, 0, 16, 1, 0.699999994, 20, 16, 0)), ("b", f32(0.7), state(20, 0, 16, 0, f32(0.7), 12, 2, 1))):
    V.append(case(f"AT-02{name}", "A1", 20, 20, {2: agent(2, 0, 0.7, 12, stag=7)}, {20: [0]}, [decision(20, 0, "ADOPT", 2, 4), end], read={20: {0: r}}))
# ---- AT-03, as one run that can really happen ----
quiet = {t: {"*": 0.40} for t in range(20, 31)}
quiet[28] = {"*": 0.40, 4: 0.60}
start = {s: agent(s, f=0.50, t_meas=19) for s in range(16)}
start[1] = agent(1, 7, 0.90, 10, stag=9)
start[4] = agent(4, 8, 0.50, 19)
V.append(case("AT-03", "A2", 20, 30, start, {20: [2, 10], 30: [3, 11]},
              [decision(20, 2, "ADOPT", 1, 4), state(20, 2, 16, 7, f32(0.90), 10, 1, 1), state(29, 2, 16, 7, f32(0.90), 10, 1, 10),
               sent(30, 3, frame(7, 0.90, 10, 30, 1, 2)), decision(30, 3, "ADOPT", 4, 4), state(30, 3, 18, 9, f32(0.60), 28, 4, 1)], read=quiet,
              note="Changed: the review gives slots 1, 4 and 5 the same claim measured by agent 4, which no run can produce. Here slot 1 keeps its own "
                   "old claim, and slot 4 reaches (9, 0.60) at step 28 by itself. The expected end is the same."))
# ---- AT-04 ----
r4 = {t: {"*": 0.40} for t in range(20, 46)}
r4[45] = {"*": 0.40, 2: 0.62}
a4 = {s: agent(s, f=0.50, t_meas=19) for s in range(16)}
a4[1] = agent(1, 3, 0.95, 5, stag=14)
V.append(case("AT-04", "A1", 20, 45, a4, {20: [2]}, [state(20, 2, 16, 3, f32(0.95), 5, 1, 1), state(30, 2, 16, 3, f32(0.95), 5, 1, 11),
              state(43, 2, 16, 3, f32(0.95), 5, 1, 24), state(44, 2, 16, 3, f32(0.95), 5, 1, 25), state(45, 2, 16, 3, 0.62, 45, 16, 0)], read=r4))
# ---- AT-05 ----
land5 = table({(l, 4): 1.0 for l in (1, 2, 16, 17)})
after5 = {(15, 5): 1.0, (16, 5): 1.0, (17, 5): 1.0, (18, 5): 0.6, (19, 99): 0.9}
shift5 = {21: dict(loci=[14, 15, 16, 17, 18, 19], default=hx(0.5), set=[[l, window(l, x), hx(v)] for (l, x), v in after5.items()])}
a5 = {j: agent(j, 4, 0.80, 18) for j in (14, 15, 2, 3)} | {0: agent(0, 10, 0.99), 1: agent(1, 11, 0.98)}
for arm in ("A3", "A5"):
    if arm == "A3":
        ends = [decision(20, 0, "REFUSE_RESIDUAL", 2, 3), decision(20, 1, "REFUSE_RESIDUAL", 2, 3), state(20, 0, 16, 99, None, None, None, 0, 1),
                truth(20, 0, 0.50), state(21, 0, 16, 99, 0.52, 21, 16, 0), truth(21, 0, 0.52)]
    else:
        ends = [decision(20, 0, "MEASURE", 2, 3), decision(20, 1, "MEASURE", 2, 3), state(20, 0, 16, 4, 0.60, 20, 16, 0), truth(20, 0, 0.60),
                state(21, 0, 16, 5, 0.63, 21, 16, 0), truth(21, 0, 0.63)]
    for rev in (False, True):
        V.append(case(f"AT-05-{arm}" + ("-reversed" if rev else ""), arm, 20, 21, a5, {20: [0, 1]}, ends + [total(276, 276)], land=land5, shifts=shift5,
                      fallback={20: {0: 99, 1: 200}}, reverse=rev,
                      note="Corrected: the review expects senders 14 and 15. The rule 'smallest sender_slot_id' gives 2 for both newcomers."))
# ---- AT-06 ----
land6 = table({(1, 33): 1.0, (2, 33): 0.8, (0, 32): 1.0, (19, 32): 1.0, (0, 12): 1.0, (19, 12): 1.0, (1, 12): 1.0, (2, 12): 1.0})
assert abs(by_rule(land6, 32) - 0.59) < 1e-15 and by_rule(land6, 33) == 0.54 and by_rule(land6, 12) == 0.60
a6 = {j: agent(j, 12, 0.85, 5, stag=19) for j in (14, 15, 1, 2)}
V.append(case("AT-06-A4", "A4", 25, 26, a6, {25: [0]}, [decision(25, 0, "EMPTY_POOL", None, 4), state(25, 0, 16, 33, 0.54, 25, 16, 0),
              state(26, 0, 16, 32, by_rule(land6, 32), 26, 16, 0), total(184, 184)], land=land6, fallback={25: {0: 33}},
              note="0.59 in the review. By pin B2 this table gives the float64 just above it, 0.5900000000000001."))
V.append(case("AT-06-A3", "A3", 25, 26, a6, {25: [0]}, [decision(25, 0, "REFUSE_RESIDUAL", 1, 4), state(25, 0, 16, 33, None, None, None, 0, 1),
              state(26, 0, 16, 33, 0.54, 26, 16, 0)], land=land6, fallback={25: {0: 33}}))
V.append(case("AT-06-mixed", "A4", 25, 25, a6 | {2: agent(2, 34, 0.70, 20, stag=4)}, {25: [0]},
              [decision(25, 0, "ALLOW", 2, 4), state(25, 0, 16, 34, f32(0.70), 25, 16, 0)], land=land6, fallback={25: {0: 33}}, read={25: {0: f32(0.70)}},
              note="Gemini's suggested extension: one fresh claim among three higher old ones."))
# ---- AT-07 ----
f = {1 << m: 0.0 for m in range(20)}
f |= {1 << 19: 0.1 / 20, 1: 0.2 / 20, 2: 0.3 / 20, 4: 0.4 / 20, 8: 0.5 / 20, 16: 0.6 / 20, 32: 0.7 / 20, (1 << 19) | 1: 0.77 / 20}
V.append(dict(id="AT-07a", kind="landscape", landscape=dict(default=hx(0.0), set=[[19, 1 << j, hx((j + 1) / 10)] for j in range(7)] + [[19, 3, hx(0.77)]]),
              shift=None, expect=[[x, hx(v)] for x, v in f.items()], note=""))
ring = {14: 0.40, 15: 0.50, 1: 0.60, 2: 0.80} | {s: 0.95 for s in range(3, 14)}
for name, claims, who in (("AT-07b", ring, 2), ("AT-07b-mirrored", {(16 - s) % 16: v for s, v in ring.items()}, 14)):
    V.append(case(name, "A1", 20, 20, {s: agent(s, f=v, t_meas=18) for s, v in claims.items()}, {20: [0]},
                  [decision(20, 0, "ADOPT", who, 4), state(20, 0, 16, 1000 + who, f32(0.80), 18, who, 1), total(184, 184)]))
# ---- AT-08 ----
bad = bytearray(frame(16, 0.99, 18, 20, 2, 2)); bad[45] ^= 1
four = [bytes(bad), frame(17, 0.72, 18, 20, 2, 2), frame(18, 0.95, 19, 20, 2, 2), frame(19, 0.98, 18, 19, 1, 1)]
V.append(case("AT-08a", "A1", 20, 20, {}, {20: [0]}, [decision(20, 0, "ADOPT", 2, 1), state(20, 0, 16, 17, f32(0.72), 18, 2, 1),
              dropped(HMAC_INVALID=1, REPLAY_DUPLICATE_SENDER=1, REPLAY_STEP_MISMATCH=1), dict(kind="rx", value=184)], frames={"20:0": four},
              note="Reason names follow Revision 1 section 7. The review writes DUPLICATE_SENDER and SEND_STEP_MISMATCH."))
V.append(case("AT-08b", "A0", 20, 20, {}, {20: [0]}, [state(20, 0, 16, 500, 0.42, 20, 16, 0)], land=dict(default=hx(0.99), set=[]), read={20: {0: 0.42}},
              z={20: {0: 4.0}}, u_glitch={20: {0: 0.05}}))
# ---- extra vectors for what the review says its tests miss ----
low = {j: agent(j, f=0.0, t_meas=18) for j in range(16)}
V.append(case("X1-equality", "A3", 20, 20, low, {20: [0]}, [decision(20, 0, "ALLOW", 1, 4), state(20, 0, 16, 1001, THETA, 20, 16, 0)], read={20: {0: THETA}},
              note="Residual exactly at the limit is allowed."))
V.append(case("X1-one-step-above", "A3", 20, 20, low, {20: [0]}, [decision(20, 0, "REFUSE_RESIDUAL", 1, 4), state(20, 0, 16, 500, None, None, None, 0, 1)],
              read={20: {0: math.nextafter(THETA, 1)}}))
for arm in ("A0", "A1", "A2", "A3", "A4", "A5"):
    V.append(case(f"X2-refresh-{arm}", arm, 20, 45, {5: agent(5, 77, 0.95, 19)}, {}, [state(44, 5, 5, 77, 0.95, 19, 5, 25), state(45, 5, 5, 77, 0.61, 45, 5, 0)],
                  read={t: {5: 0.61 if t == 45 else 0.40} for t in range(20, 46)}, note="The survivor's 25-step clock is the same in every arm."))
mix = []
for index, x, label in ((0, 0, "x3 108"), (127, 0xFFFFF, "x3 135"), (None, 0b01010101010101010101, "x3 160")):
    r = random.Random(label)
    vals = [r.random() * 2.0 ** -r.randrange(0, 12) for _ in range(20)]
    mix.append((x, vals))
V.append(dict(id="X3-rounding", kind="landscape", landscape=dict(default=hx(0.0), set=[[l, window(l, x), hx(v)] for x, vals in mix for l, v in enumerate(vals)]), shift=None,
              expect=[[x, hx(math.fsum(vals) / 20.0)] for x, vals in mix],
              note="Chosen so that adding from left to right, from right to left, by Kahan's method and by numpy.sum all end one rounding step away. "
                   "Python's own sum() adds plainly before version 3.12 and more exactly since, so its answer depends on the version."))
loci = [0, 3, 7, 11, 15, 19]
V.append(dict(id="X4-six-tables", kind="landscape", landscape=dict(default=hx(0.0), set=[]),
              shift=dict(loci=loci, default=hx(0.0), set=[[l, 0, hx(2.0 ** -(n + 1))] for n, l in enumerate(loci)] + [[l, 127, hx(2.0 ** -(n + 7))] for n, l in enumerate(loci)]),
              expect=[[0, hx(sum(2.0 ** -(n + 1) for n in range(6)) / 20)], [0xFFFFF, hx(sum(2.0 ** -(n + 7) for n in range(6)) / 20)]],
              note="Each redrawn table adds a different power of two, so a skipped or half-written table shows."))
V.append(case("X5-A2-wire-value", "A2", 20, 20, {2: agent(2, 0, 0.7, 12, stag=7)}, {20: [0]}, [decision(20, 0, "ADOPT", 2, 4), state(20, 0, 16, 1, 0.699999994, 20, 16, 0)],
              read={20: {0: 0.699999994}}))
kat = frame(0xABCDE, 0.7, 18, 20, 16, 2)
V.append(dict(id="X6-known-answer-frame", kind="frame", master=str(MASTER), key=KEY.hex(), fields=[0xABCDE, hx(0.7), 18, 20, 16, 2], expect=kat.hex(),
              note="46 bytes. An engine with a wrong prefix, key, byte order or field order gives other bytes."))
json.dump(dict(format="skn-epistemic-001 vectors 1", master=str(MASTER), theta_res=hx(THETA), vectors=V), open(sys.argv[1], "w"), indent=None, separators=(",", ":"))
print(len(V), "vectors;", sum(len(v["expect"]) if isinstance(v["expect"], list) else 1 for v in V), "expected values")
print("known-answer frame", kat.hex())
