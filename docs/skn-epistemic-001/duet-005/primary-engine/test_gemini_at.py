"""Runs at_vectors.json on the primary engine, then on wrong engines, to check what each Gemini test catches and misses.

Usage: python test_gemini_at.py ../../open/at/at_vectors.json
The vectors hold the expected values. This file holds only the adapter for my engine and the planted faults. SELF-TESTED.
"""
import dataclasses
import json
import math
import re
import sys

import skn_primary as sp
import test_engine as te
from fixtures import toy_tape
from skn_tapes import REV1, Tape

Engine, Agent, replace = sp.Engine, sp.Agent, dataclasses.replace
num = lambda v: None if v is None else float.fromhex(v)
CFG = replace(REV1, sigma_obs=0.015)


def dense(land):
    t = [[num(land["default"])] * 128 for _ in range(20)]
    for l, u, v in land["set"]: t[l][u] = num(v)
    return t


def run_landscape(v, cls):
    tape = toy_tape("vector", REV1, victims={}, shifts=False)
    tape.phi0 = dense(v["landscape"])
    if v["shift"]:
        full = dense(v["shift"]); tape.shifts = {2: (v["shift"]["loci"], [full[l] for l in v["shift"]["loci"]])}
    land = cls.Land(tape, REV1); land.shift(2)
    return [f"f({x}) = {land.value(x)!r}, expected {num(w)!r}" for x, w in v["expect"] if land.value(x) != num(w)]


def run_frame(v, cls):
    x, f, tm, ts, o, s = v["fields"]
    e = cls(toy_tape("vector", REV1), "A1"); key = sp.swarm_key(int(v["master"]))
    bad = []
    if key.hex() != v["key"]: bad.append("key")
    if e.encode(sp.Claim(x, num(f), tm, ts, o, s), key).hex() != v["expect"]: bad.append("frame bytes")
    return bad


def make_tape_of(v, master):
    rows = lambda name, blank, conv: [[conv(q) for q in v["cells"][str(t)][name]] if str(t) in v["cells"] else [blank] * 16 for t in range(1, 201)]
    shifts = {}
    for t, s in v["shifts"].items():
        full = dense(s); shifts[int(t)] = (s["loci"], [full[l] for l in s["loci"]])
    return Tape("vector", dense(v["landscape"]), shifts, rows("u_glitch", 0.99, num), rows("z_gauss", 0.0, num), rows("u_unif", 0.5, num),
                {int(t): list(s) for t, s in v["victims"].items()}, rows("fallback", 0, int), list(v.get("initial", [0] * 16)), rows("flips", 0, int), master=master)


def run_whole(v, cls, master):
    """A whole run from step 1 to 200 as in the study: no hook, no channel, only the number that the engine reports."""
    e = cls(make_tape_of(v, master), v["arm"], CFG).run(); bad = []
    for w in v["expect"]:
        got = e.f_bar() if w["kind"] == "f_bar" else e.step_sums[w["after"] - 1]
        if got != num(w["value"]): bad.append(f"{w['kind']} {w.get('after', '')} got {got!r} expected {num(w['value'])!r}")
    return bad


def run_episode(v, cls, master):
    first, last = v["first_step"], v["last_step"]
    sent = []
    see = lambda t, i, out, arrived: sent.extend((t, i, f.hex()) for f in out)

    def channel(t, i, frames):
        given = v["delivered"].get(f"{t}:{i}")
        frames = frames if given is None else [bytes.fromhex(g) for g in given]
        return frames[::-1] if v["reverse_delivery"] else frames
    mode = "AUTH_CTRL" if v["delivered"] else "DEV_CHANNEL" if v["reverse_delivery"] else "HONEST"
    e = cls(make_tape_of(v, master), v["arm"], CFG, mode=mode, channel=None if mode == "HONEST" else channel, observer=see)
    e.t, e.next_inst, e.step_sums = first - 1, v["next_instance"], [math.nan] * (first - 1)
    e.agents = [Agent(a[0], a[1], num(a[2]), a[3], a[4], a[5], bool(a[6])) for a in v["agents_before"]]
    snaps, truths = {}, {}
    while e.t < last:
        e.step(); snaps[e.t] = list(e.agents); truths[e.t] = e.endpoint_values()
    bad = []
    for w in v["expect"]:
        k = w["kind"]
        if k == "state":
            a = snaps[w["after"]][w["slot"]]; want = list(w["value"]); want[2] = num(want[2])
            got = [a.inst, a.x, a.f_hat, a.t_meas, a.orig, a.stag, int(a.pending)]
        elif k == "decision":
            ev = next((q for q in e.events if (q["t"], q["slot"]) == (w["step"], w["slot"])), None)
            want, got = w["value"], ev and [ev["decision"], None if ev["best"] is None else ev["best"].sender, len(ev["offers"])]
        elif k == "bytes": want, got = w["value"], [e.tx_bytes, e.rx_bytes]
        elif k == "rx": want, got = w["value"], e.rx_bytes
        elif k == "step_sum": want, got = num(w["value"]), e.step_sums[w["after"] - 1]
        elif k == "truth": want, got = num(w["value"]), truths[w["after"]].get(w["slot"])
        elif k == "dropped": want, got = w["value"], e.dropped
        elif k == "sent": want, got = True, (w["step"], w["receiver"], w["value"]) in sent
        else: raise ValueError(k)
        if got != want: bad.append(f"{k} {w.get('after', w.get('step', ''))} got {got} expected {want}")
    return bad


def run_all(doc, cls):
    out = {}
    for v in doc["vectors"]:
        try:
            kind = v.get("kind")
            out[v["id"]] = run_landscape(v, cls) if kind == "landscape" else run_frame(v, cls) if kind == "frame" else run_whole(v, cls, int(doc["master"])) if kind == "run" else run_episode(v, cls, int(doc["master"]))
        except sp.HarnessError as err: out[v["id"]] = [str(err)]
    return out


# ---- wrong engines named in the review -------------------------------------------------------------------------------
class Base(Engine):
    """The primary engine with one small window for this file: how a frame is encoded. The endpoint is the engine's own, not a copy in this file."""
    def encode(self, c, key): return sp.pack(c, key)


def raw(self, snap, claims): return [replace(c, f_hat=snap[c.sender].f_hat) for c in claims]


class RawEverywhere(Base):
    def offers(self, t, i, v, s): return raw(self, s, super().offers(t, i, v, s))
class RawInCheckOnly(Base):
    def offers(self, t, i, v, s): o = super().offers(t, i, v, s); return raw(self, s, o) if self.arm in ("A3", "A4") else o
class RawInA1A2Only(Base):
    def offers(self, t, i, v, s): o = super().offers(t, i, v, s); return raw(self, s, o) if self.arm in ("A1", "A2") else o
class RawInA2Only(Base):
    def offers(self, t, i, v, s): o = super().offers(t, i, v, s); return raw(self, s, o) if self.arm == "A2" else o
class AlwaysAllow(Base):
    def residual_ok(self, r, c): return True
class AlwaysRefuse(Base):
    def residual_ok(self, r, c): return False
class LimitTruncated(Base):
    def residual_ok(self, r, c): return abs(r - c.f_hat) <= 0.053
class LimitStrict(Base):
    def residual_ok(self, r, c): return abs(r - c.f_hat) < self.cfg.theta_res
class MovesOnEqual(te.F23_accept_equal_reading, Base): pass
class FailedClimbNotCounted(te.F20_failed_first_climb_not_counted, Base): pass
class InheritStampsTime(Base):
    def replace_agent(self, t, i, v, s, n):
        a, *r = super().replace_agent(t, i, v, s, n); return (replace(a, t_meas=t) if a.t_meas is not None else a, *r)
class InheritStampsMeasurer(te.F21_adopter_claims_measurement, Base): pass
class AgeFromSendStep(Base):
    def fresh(self, t, c): return t - c.send_step <= self.cfg.tau_age
class AgeIgnored(te.F17_age_ignored, Base): pass
class Age20(Base):
    def fresh(self, t, c): return t - c.t_meas <= 20
class RefreshFromMeasurementStep(Base):
    def survivor(self, t, i, a):
        if not a.pending and t - a.t_meas >= 25: return super().survivor(t, i, replace(a, stag=25))
        return super().survivor(t, i, replace(a, stag=min(a.stag, 24)))
class StagnationSeededWithAge(Base):
    def replace_agent(self, t, i, v, s, n):
        a, d, b, o = super().replace_agent(t, i, v, s, n); return (replace(a, stag=a.stag + t - b.t_meas) if d == "ADOPT" else a, d, b, o)
class RefreshAt24(te.F18_refresh_at_24, Base): pass
class RefreshAt26(Base):
    def survivor(self, t, i, a):
        if a.stag == 25 and not a.pending: return self.climb(t, i, a)
        return super().survivor(t, i, a)
class NoRefresh(te.F19_no_refresh, Base): pass
class RefreshOtherInA0A3(Base):
    def survivor(self, t, i, a): return super().survivor(t, i, replace(a, stag=25) if self.arm in ("A0", "A3") and a.stag == 20 else a)
class Sequential(te.F26_sequential_replacement, Base): pass
class DeadSend(te.F10_dead_agents_send, Base): pass
class Flat184(te.F09_fixed_184_bytes, Base): pass
class RefusedMeasuresAtOnce(te.F22_refused_agent_measures_at_once, Base): pass
class A5Checks(Base):
    def replace_agent(self, t, i, v, s, n):
        if self.arm != "A5": return super().replace_agent(t, i, v, s, n)
        self.arm = "A3"
        try: return super().replace_agent(t, i, v, s, n)
        finally: self.arm = "A5"
class PendingLeftOut(Base):
    def endpoint_values(self): return {i: x for i, x in super().endpoint_values().items() if not self.agents[i].pending}
class TieLargestSender(te.F14_last_sender_wins_tie, Base): pass
class TieByOffsetOrder(Base):
    """What Gemini's printed expectation implies: neighbours in the order -2, -1, +1, +2."""
    def replace_agent(self, t, i, v, s, n): self.at = i; return super().replace_agent(t, i, v, s, n)
    def select(self, offers):
        return super().select(sorted(offers, key=lambda c: (c.sender - self.at + 8) % 16))
class TieByArrival(Base):
    def receive(self, t, i, frames):
        order = [f[13] for f in frames]; return sorted(super().receive(t, i, frames), key=lambda c: order.index(c.sender))
class A4WaitsAfterAge(Base):
    def blank(self, t, i, n):
        return Agent(n, self.tape.fallback[t - 1][i], pending=True) if self.arm == "A4" else super().blank(t, i, n)
class A4ChecksBeforeAge(Base):
    def replace_agent(self, t, i, v, s, n):
        if self.arm != "A4": return super().replace_agent(t, i, v, s, n)
        self.arm = "A3"
        try: a, d, b, o = super().replace_agent(t, i, v, s, n)
        finally: self.arm = "A4"
        return a, d, b, o
class ArgmaxBeforeAge(Base):
    def replace_agent(self, t, i, v, s, n):
        if self.arm not in ("A2", "A4"): return super().replace_agent(t, i, v, s, n)
        keep, self.select = self.select, lambda pool: (lambda b: b if b is not None and self.fresh(t, b) else None)(keep(self.last_offers))
        try: return super().replace_agent(t, i, v, s, n)
        finally: del self.select
    def offers(self, t, i, v, s): self.last_offers = super().offers(t, i, v, s); return self.last_offers
def land(fn=None, value=None, shift=None):
    body = {k: f for k, f in (("index", fn), ("value", value), ("shift", shift)) if f}
    return type("Wrong", (Base,), {"Land": type("L", (sp.Landscape,), body)})
bits = lambda x, spots: sum(((x >> p) & 1) << j for j, p in enumerate(spots) if p is not None)
MsbFirst = land(lambda self, l, x: sum(((x >> ((l + j) % 20)) & 1) << (6 - j) for j in range(7)))
MsbLoci = land(lambda self, l, x: bits(x, [19 - (l + j) % 20 for j in range(7)]))
ReversedWrap = land(lambda self, l, x: bits(x, [(l - j) % 20 for j in range(7)]))
Wrap19 = land(lambda self, l, x: bits(x, [(l + j) % 19 for j in range(7)]))
Locus19Skipped = land(value=lambda self, x: math.fsum(self.tables[l][self.index(l, x)] for l in range(19)) / 20)
OnlyHighestBit = land(lambda self, l, x: (lambda u: 1 << (u.bit_length() - 1) if u else 0)(sp.Landscape.index(self, l, x)))
def _plain(self, x):
    s = 0.0
    for l in range(20): s += self.tables[l][self.index(l, x)]
    return s / 20
PlainSum = land(value=_plain)
FiveTables = type("FiveTables", (Base,), {"Land": te.ShiftFiveTables})
def _half(self, t):
    if t in self.tape.shifts:
        for l, row in zip(*self.tape.shifts[t]): self.tables[l][:64] = row[:64]
        self._cache = {}
HalfTables = land(shift=_half)
class RingAsymmetric(te.F12_wrong_ring_asymmetric, Base): pass
class RingSymmetricWrong(te.F13_wrong_ring_symmetric, Base): pass
class DuplicateBeforeMac(te.P5_duplicate_marked_before_mac, Base): pass
class DuplicatesKept(te.P3_duplicates_kept, Base): pass
class SendStepIgnored(te.P2_send_step_not_checked, Base): pass
class DroppedNotCounted(te.P6_dropped_frames_not_counted, Base): pass
class NoiseOnGlitch(Base):
    class Sense(sp.Sensor):
        def query(self, t, slot, x):
            r = super().query(t, slot, x)
            return min(max(r + self.cfg.sigma_obs * self.tape.z_gauss[t - 1][slot], 0.0), 1.0) if self.tape.u_glitch[t - 1][slot] < self.cfg.p_glitch else r
class ClipThenGlitchAdded(Base): Sense = te.ClipFirst
class GlitchIgnored(Base):
    class Sense(sp.Sensor):
        def __init__(self, land, tape, cfg): super().__init__(land, tape, replace(cfg, p_glitch=0.0))
class WrongPrefix(Base):
    """Packer and unpacker share the same wrong prefix, so the engine agrees with itself."""
    def _with(self, f, *a):
        keep, sp.MAC_PREFIX = sp.MAC_PREFIX, b"SKN-EPISTEMIC-001|v1|"
        try: return f(*a)
        finally: sp.MAC_PREFIX = keep
    def offers(self, *a): return self._with(super().offers, *a)
    def encode(self, *a): return self._with(super().encode, *a)

# (fault, tests that the review says catch it, tests that the review says miss it)
CLAIMS = [
    (RawInCheckOnly, "AT-01", ""), (AlwaysAllow, "AT-01", "AT-02"), (AlwaysRefuse, "AT-01", "AT-02"), (LimitTruncated, "AT-01", ""),
    (RawInA1A2Only, "AT-02", "AT-01"), (LimitStrict, "", "AT-01"), (MovesOnEqual, "AT-02", ""), (InheritStampsTime, "AT-02 AT-03", ""),
    (InheritStampsMeasurer, "AT-02 AT-03", ""), (FailedClimbNotCounted, "AT-02", ""), (AgeIgnored, "", "AT-02"), (AgeFromSendStep, "AT-03", ""),
    (RefreshFromMeasurementStep, "AT-04", "AT-03"), (StagnationSeededWithAge, "AT-04", ""), (RefreshAt24, "AT-04", ""), (RefreshAt26, "AT-04", ""),
    (NoRefresh, "AT-04", ""), (RefreshOtherInA0A3, "", "AT-04"), (Sequential, "AT-05", ""), (DeadSend, "AT-05", ""), (Flat184, "AT-05", ""),
    (RefusedMeasuresAtOnce, "AT-05", ""), (A5Checks, "AT-05", ""), (PendingLeftOut, "AT-05", ""), (TieLargestSender, "AT-05", ""),
    (TieByOffsetOrder, "", ""), (TieByArrival, "", "AT-05-A3 AT-05-A5"), (A4WaitsAfterAge, "AT-06", ""), (A4ChecksBeforeAge, "AT-06", ""), (Age20, "AT-06", ""),
    (ArgmaxBeforeAge, "", "AT-06-A4 AT-06-A3"), (MsbFirst, "AT-07", ""), (MsbLoci, "AT-07", ""), (ReversedWrap, "AT-07", ""), (Wrap19, "AT-07", ""),
    (Locus19Skipped, "AT-07", ""), (OnlyHighestBit, "AT-07", ""), (PlainSum, "", "AT-07"), (FiveTables, "", "AT-07"), (HalfTables, "", "AT-07"),
    (RingAsymmetric, "AT-07", ""), (RingSymmetricWrong, "AT-07", ""), (DuplicateBeforeMac, "AT-08", ""), (DuplicatesKept, "AT-08", ""),
    (SendStepIgnored, "AT-08", ""), (DroppedNotCounted, "AT-08", ""), (NoiseOnGlitch, "AT-08", ""), (ClipThenGlitchAdded, "AT-08", ""), (GlitchIgnored, "AT-08", ""),
    (WrongPrefix, "", "AT-08"), (RawInA2Only, "", "AT-02"),
]
NAMES = {id(v): k for k, v in list(globals().items()) if isinstance(v, type)}


def main():
    doc = json.load(open(sys.argv[1]))
    good = run_all(doc, Base)
    print("# primary engine")
    for k, bad in good.items(): print("ok  " if not bad else "FAIL", k, "; ".join(bad))
    failures = [k for k, bad in good.items() if bad]
    # what the review itself prints for AT-05: sender 14 for slot 0 and 15 for slot 1
    text = json.loads(json.dumps(doc))
    for v in text["vectors"]:
        if v["id"].startswith("AT-05"):
            for w in v["expect"]:
                if w["kind"] == "decision": w["value"][1] = {0: 14, 1: 15}[w["slot"]]
    as_printed = {k: run_all({**text, "vectors": [v for v in text["vectors"] if v["id"].startswith("AT-05")]}, c) for k, c in (("rule", Base), ("offset order", TieByOffsetOrder))}
    print("AT-05 with the senders printed in the review: my engine", "fails" if any(as_printed["rule"].values()) else "passes",
          "| an engine that breaks ties by neighbour order", "fails" if any(as_printed["offset order"].values()) else "passes")
    print("# wrong engines: which vectors catch them, against what the review claims")
    off, uncaught = [], []
    for cls, catches, misses in CLAIMS:
        name = NAMES[id(cls)]
        hit = [k for k, bad in run_all(doc, cls).items() if bad]
        gem = [k for k in hit if k.startswith("AT")]
        for want in catches.split():
            if not any(k.startswith(want) for k in gem): off.append(f"{name}: review says {want} catches it, it does not")
        for want in misses.split():
            caught = [k for k in gem if (k == want if want.count("-") > 1 else k.startswith(want) and "mixed" not in k and "reversed" not in k)]
            if caught: off.append(f"{name}: review says {want} misses it, but {', '.join(caught)} catches it")
        if not hit: uncaught.append(name)
        print(f"{'ok  ' if hit else 'FAIL'} {name}: {', '.join(hit) or 'NOT CAUGHT'}")
    print(f"\n{len(CLAIMS)} wrong engines, not caught by any vector: {uncaught or 'none'}")
    print("# differences from the review's own claims"); print("\n".join("  " + o for o in off) or "  none")
    print(f"FAILURES on the primary engine: {len(failures)}")
    return 1 if failures or uncaught else 0


if __name__ == "__main__":
    sys.exit(main())
