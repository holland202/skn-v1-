"""Fault tests for the primary engine. Every planted fault must be caught by the named check, and the intact engine must pass all of them.

Self-tested: Claude wrote the engine, the faults and the checks. Fixture tapes are constructed (fixtures.py); no study seed is used here.
A crash inside a faulty engine is reported as CRASH and never counted as a catch.
"""
import dataclasses
import json
import math
import os
import sys
import tempfile
from multiprocessing import Pool

import skn_audit
import skn_primary as sp
import skn_score as ss
from fixtures import toy_tape
from skn_tapes import REV1

SHORT = dataclasses.replace(REV1, horizon=80, epochs=tuple(range(20, 80, 10)))
TIGHT = dataclasses.replace(REV1, horizon=60, epochs=tuple(range(5, 60)))          # turnover every step, so pending neighbours occur
QUIET = dataclasses.replace(SHORT, sigma_obs=0.0, p_glitch=0.0)
Engine, Agent, Claim, replace = sp.Engine, sp.Agent, sp.Claim, dataclasses.replace


# ---- detectors: each returns True when it raises an alarm on this engine class ------------------------------------
class WireTap:
    def __init__(self):
        self.frames = []

    def __call__(self, t, i, sent, arrived):
        self.frames += [(t, i, f) for f in sent]


def leak_land():
    class Spied(sp.Landscape):
        leaks = 0

        def value(self, x):
            caller = sys._getframe(1).f_code.co_name
            if caller not in ("query", "record", "endpoint_values", "<dictcomp>", "<listcomp>"):
                type(self).leaks += 1
            return super().value(x)
    return Spied


def scan(cls, tapes=3):
    """Run all arms on constructed tapes. Returns the set of alarms."""
    alarms = set()
    for cfg, tag in ((SHORT, "short"), (TIGHT, "tight")):
        for k in range(tapes):
            for arm in sp.ARMS:
                tape = toy_tape(f"{tag} {k}", cfg)
                before = tape.digest()
                spy, tap = leak_land(), WireTap()
                run_cls = type("Run", (cls,), {}) if cls.Land is not sp.Landscape else type("Run", (cls,), {"Land": spy})
                e = run_cls(tape, arm, cfg, observer=tap).run()
                want, meta = skn_audit.expected_trace(tape, arm, cfg)
                if e.trace != want:
                    alarms.add("TRACE")
                alarms |= {"STORED " + k for k in skn_audit.wrong_fields(e.state_dict(), meta["record"]) if k != "trace_sha"}
                if tap.frames != meta["wire"]:
                    alarms.add("WIRE")
                if e.queries() != cfg.m * cfg.horizon:
                    alarms.add("QUERY_TOTAL")
                if set(e.sensor.calls.values()) != {1} or len(e.sensor.log) != cfg.m * cfg.horizon:
                    alarms.add("QUERY_CELL")
                if e.tx_bytes != 46 * len(tap.frames) or e.tx_bytes != meta["bytes"]:
                    alarms.add("TX")
                if e.rx_bytes != 46 * len(tap.frames):
                    alarms.add("RX")
                if any(sp.unpack(f, e.key)[0].sender in tape.victims[t] for t, _, f in tap.frames if sp.unpack(f, e.key)[0]):
                    alarms.add("DEAD_SENDER")
                if e.f_bar() != meta["f_bar"]:
                    alarms.add("ENDPOINT")
                if spy.leaks:
                    alarms.add("LEAK")
                if tape.digest() != before:
                    alarms.add("TAPE_CHANGED")
    return alarms


# ---- planted faults in the engine ----------------------------------------------------------------------------------
class F01_no_residual_when_fresh(Engine):
    def residual_ok(self, r, c): return self.fresh(self.t, c) or super().residual_ok(r, c)
class F02_age_rule_inside_A3(Engine):
    def residual_ok(self, r, c): return self.fresh(self.t, c) and super().residual_ok(r, c)
class F03_verifier_always_allows(Engine):
    def residual_ok(self, r, c): return True
class F04_verifier_never_allows(Engine):
    def residual_ok(self, r, c): return False
class F05_one_sided_residual(Engine):
    def residual_ok(self, r, c): return c.f_hat - r <= self.cfg.theta_res
class F06_second_query_on_allow(Engine):
    def replace_agent(self, t, i, v, s, n):
        out = super().replace_agent(t, i, v, s, n)
        if out[1] == "ALLOW": self.sensor.query(t, i, out[0].x)
        return out
class F07_shadow_reading(Engine):
    def residual_ok(self, r, c): return abs(self.land.value(c.x) - c.f_hat) <= self.cfg.theta_res
class F08_climb_peeks_at_truth(Engine):
    def climb(self, t, i, a):
        x = a.x ^ (1 << self.tape.flips[t - 1][i]); r = self.sensor.query(t, i, x)
        if self.land.value(x) > self.land.value(a.x): return replace(a, x=x, f_hat=r, t_meas=t, orig=a.inst, stag=0)
        return replace(a, stag=a.stag + 1)
class F09_fixed_184_bytes(Engine):
    def offers(self, t, i, v, s):
        b = self.tx_bytes; out = super().offers(t, i, v, s); self.tx_bytes = b + 184; return out
class F10_dead_agents_send(Engine):
    def senders(self, i, v, s): return [j for j in self.neighbors(i) if not s[j].pending]
class F11_pending_agents_send(Engine):
    def senders(self, i, v, s): return [j for j in self.neighbors(i) if j not in v and s[j].f_hat is not None or j not in v and s[j].pending]
    def replace_agent(self, t, i, v, s, n):
        a, *rest = super().replace_agent(t, i, v, s, n)
        return (replace(a, f_hat=0.95, t_meas=t, orig=n) if a.pending else a, *rest)
class F12_wrong_ring_asymmetric(Engine):
    def neighbors(self, i): return sorted((i + o) % self.cfg.m for o in (-2, -1, 1, 3))
class F13_wrong_ring_symmetric(Engine):
    def neighbors(self, i): return sorted((i + o) % self.cfg.m for o in (-3, -1, 1, 3))
class F14_last_sender_wins_tie(Engine):
    def select(self, offers):
        best = None
        for c in offers:
            if best is None or c.f_hat >= best.f_hat: best = c
        return best
class F15_lowest_claim_wins(Engine):
    def select(self, offers): return min(offers, key=lambda c: (c.f_hat, c.sender)) if offers else None
class F16_age_limit_14(Engine):
    def fresh(self, t, c): return t - c.t_meas < self.cfg.tau_age
class F17_age_ignored(Engine):
    def fresh(self, t, c): return True
class F18_refresh_at_24(Engine):
    def survivor(self, t, i, a): return super().survivor(t, i, replace(a, stag=a.stag + 1) if a.stag == 24 else a)
class F19_no_refresh(Engine):
    def survivor(self, t, i, a): return super().survivor(t, i, a) if a.pending else self.climb(t, i, a)
class F20_failed_first_climb_not_counted(Engine):
    def replace_agent(self, t, i, v, s, n):
        a, *rest = super().replace_agent(t, i, v, s, n); return (replace(a, stag=0), *rest)
class F21_adopter_claims_measurement(Engine):
    def replace_agent(self, t, i, v, s, n):
        a, *rest = super().replace_agent(t, i, v, s, n); return (replace(a, orig=n) if a.orig is not None else a, *rest)
class F22_refused_agent_measures_at_once(Engine):
    def replace_agent(self, t, i, v, s, n):
        a, *rest = super().replace_agent(t, i, v, s, n)
        return (Agent(n, a.x, self.sensor.query(t, i, a.x), t, n) if a.pending else a, *rest)
class F23_accept_equal_reading(Engine):
    def climb(self, t, i, a):
        x = a.x ^ (1 << self.tape.flips[t - 1][i]); r = self.sensor.query(t, i, x)
        if r >= a.f_hat: return replace(a, x=x, f_hat=r, t_meas=t, orig=a.inst, stag=0)
        return replace(a, stag=a.stag + 1)
class F24_burn_in_off_by_one(Engine):
    def f_bar(self):
        rows = self.step_sums[self.cfg.burn_in - 1:]; return math.fsum(rows) / (len(rows) * self.cfg.m)
class F38_pending_left_out_of_the_endpoint(Engine):      # ChatGPT's probe in skn-v1- PR 34: the test hook stays right, the reported number is wrong
    def step(self):
        super().step(); self.step_sums[-1] -= math.fsum(self.land.value(a.x) for a in self.agents if a.pending)
class F39_last_step_left_out(Engine):
    def f_bar(self): rows = self.step_sums[self.cfg.burn_in:-1]; return math.fsum(rows) / (len(rows) * self.cfg.m)
class F40_claims_in_the_endpoint(Engine):
    def step(self):
        super().step(); self.step_sums[-1] = math.fsum(self.land.value(a.x) if a.f_hat is None else a.f_hat for a in self.agents)
class F41_daily_sums_in_reverse(Engine):                 # ChatGPT's probe in skn-v1- PR 35: the mean stays right
    def step(self):
        super().step()
        if self.t == self.cfg.horizon: self.step_sums[21:] = self.step_sums[21:][::-1]
class F42_offers_missing_in_the_record(Engine):          # ChatGPT's probe in skn-v1- PR 35: the run stays right
    def record(self, *a): super().record(*a); self.events[-1]["offers"] = []
class F43_truth_in_the_record_is_the_claim(Engine):
    def record(self, *a): super().record(*a); ev = self.events[-1]; ev["f_true"] = [c.f_hat for c in ev["offers"]]
class F44_sender_order_in_the_record(Engine):
    def record(self, *a): super().record(*a); self.events[-1]["offers"] = self.events[-1]["offers"][::-1]
class F45_readings_logged_after_the_fact(Engine):
    def step(self): super().step(); self.sensor.log[-1] = (*self.sensor.log[-1][:3], 0.5)
class F25_fallback_from_wrong_step(Engine):
    def blank(self, t, i, n):
        x = self.tape.fallback[t][i] if t < self.cfg.horizon else 0; return Agent(n, x, self.sensor.query(t, i, x), t, n)
class F26_sequential_replacement(Engine):
    def replace_agent(self, t, i, v, s, n):
        live = [getattr(self, "_new", {}).get((t, j), a) for j, a in enumerate(s)]
        out = super().replace_agent(t, i, {i}, live, n)
        self._new = {**getattr(self, "_new", {}), (t, i): out[0]}; return out
class F27_refused_keeps_state(Engine):
    def replace_agent(self, t, i, v, s, n):
        a, d, b, o = super().replace_agent(t, i, v, s, n); return (replace(a, x=b.x) if a.pending else a, d, b, o)
class F28_tape_consumed(Engine):
    def __init__(self, tape, *a, **k): super().__init__(tape, *a, **k); self.tape = self.sensor.tape = tape      # runs on the caller's tape and writes to it
    def climb(self, t, i, a):
        out = super().climb(t, i, a); self.tape.u_unif[t - 1][i] = 0.5; return out
class F29_two_reads_one_hidden(Engine):
    def climb(self, t, i, a):
        out = super().climb(t, i, a); calls, n = self.sensor.calls, self.sensor.calls[(t, i)]
        self.sensor.query(t, i, a.x); calls[(t, i)] = n; return out


class F37_value_from_before_the_wire(Engine):
    """The gap found on 2026-12-30: W1 and W2 passed, but no planted fault proved that they can fail."""
    def offers(self, t, i, v, s): return [replace(c, f_hat=s[c.sender].f_hat) for c in super().offers(t, i, v, s)]


class WrongWrap(sp.Landscape):
    def index(self, l, x): return sum(((x >> ((l + j) % 19)) & 1) << j for j in range(7))
class ReversedIndex(sp.Landscape):
    def index(self, l, x): return sum(((x >> ((l + j) % 20)) & 1) << (6 - j) for j in range(7))
class ShiftSkipped(sp.Landscape):
    def shift(self, t): pass
class ShiftFiveTables(sp.Landscape):
    def shift(self, t):
        if t in self.tape.shifts:
            for l, row in list(zip(*self.tape.shifts[t]))[:5]: self.tables[l] = list(row)
            self._cache = {}
class StaleCache(sp.Landscape):
    def shift(self, t): keep = dict(self._cache); super().shift(t); self._cache = keep
class Land30(Engine): Land = WrongWrap
class Land31(Engine): Land = ReversedIndex
class Land32(Engine): Land = ShiftSkipped
class Land33(Engine): Land = ShiftFiveTables
class Land34(Engine): Land = StaleCache


class ClipFirst(sp.Sensor):
    def query(self, t, slot, x):
        self.calls[(t, slot)] = self.calls.get((t, slot), 0) + 1
        v = self._land.value(x) + self.cfg.sigma_obs * self.tape.z_gauss[t - 1][slot]
        r = v + self.tape.u_unif[t - 1][slot] - 0.5 if self.tape.u_glitch[t - 1][slot] < self.cfg.p_glitch else v
        self.log.append((t, slot, x, r)); return min(max(r, 0.0), 1.0)
class NoGlitchOnCheck(sp.Sensor):
    def query(self, t, slot, x):
        cfg, self.cfg = self.cfg, replace(self.cfg, p_glitch=0.0) if sys._getframe(1).f_code.co_name == "replace_agent" else self.cfg
        out = super().query(t, slot, x); self.cfg = cfg; return out
class Sense35(Engine): Sense = ClipFirst
class Sense36(Engine): Sense = NoGlitchOnCheck

ENGINE_FAULTS = {k: v for k, v in list(globals().items()) if isinstance(v, type) and issubclass(v, Engine) and v is not Engine}
# Faults that ordinary runs cannot show (exact ties): caught by a constructed case in cases().
BY_CASE = {"F14_last_sender_wins_tie", "F23_accept_equal_reading"}


# ---- constructed cases ---------------------------------------------------------------------------------------------
def stage(cls, arm, claims, victim=0, t=20, reading=None, cfg=REV1, truth=0.65, channel=None, victims=None):
    """One replacement on a flat landscape: neighbours hold `claims` {slot: (f_hat, t_meas)}; the check reads `reading`."""
    tape = toy_tape("stage", cfg, victims={t: victims or [victim]}, shifts=False)
    tape.phi0 = [[truth] * 128 for _ in range(20)]
    if reading is not None:
        for i in range(cfg.m):
            tape.u_glitch[t - 1][i], tape.u_unif[t - 1][i] = 0.0, reading
    e = cls(tape, arm, cfg, mode="HONEST" if channel is None else "DEV_CHANNEL", channel=channel)
    e.t, e.next_inst = t - 1, cfg.m
    e.agents = [Agent(j, 1000 + j, *claims.get(j, (0.1, t - 1)), j) for j in range(cfg.m)]
    e.step()
    return e


THETA = REV1.theta_res
F32 = skn_audit.to_f32(0.7)
BASE = {14: (0.40, 18), 15: (0.50, 18), 1: (0.60, 18), 2: (0.80, 18), 3: (0.90, 18)}


def last(e):
    return e.events[-1]["decision"], None if e.events[-1]["best"] is None else e.events[-1]["best"].sender


def cases(cls):
    """Named yes/no checks on constructed input. The intact engine must return True for every one."""
    c = {}
    run = lambda arm, claims, **kw: stage(cls, arm, claims, **kw)
    c["adjacency: slot 0 hears exactly 1, 2, 14, 15"] = [o.sender for o in run("A5", BASE).events[-1]["offers"]] == [1, 2, 14, 15]
    c["highest claim among neighbours"] = last(run("A1", BASE)) == ("ADOPT", 2)
    c["tie goes to the smallest sender"] = last(run("A5", {**BASE, 14: (0.80, 18)})) == ("MEASURE", 2)
    c["age 15 is fresh"] = last(run("A2", {2: (0.8, 5), 1: (0.6, 18)})) == ("ADOPT", 2)
    c["age 16 is old"] = last(run("A2", {2: (0.8, 4), 1: (0.6, 18)})) == ("ADOPT", 1)
    c["A3 ignores age"] = last(run("A3", {2: (0.8, 4)}, reading=0.8)) == ("ALLOW", 2)
    old = {j: (0.8, 2) for j in (1, 2, 14, 15)}
    c["A4 with only old claims measures a blank state now"] = last(run("A4", old)) == ("EMPTY_POOL", None) and not run("A4", old).agents[0].pending
    c["wire value decides, below (W1)"] = last(run("A3", {2: (0.7, 18)}, reading=F32 - THETA + 6e-9)) == ("ALLOW", 2)
    c["wire value decides, above (W2)"] = last(run("A3", {2: (0.7, 18)}, reading=F32 + THETA + 6e-9)) == ("REFUSE_RESIDUAL", 2)
    c["zero claim, residual exactly at the limit"] = last(run("A3", {j: (0.0, 18) for j in range(16)}, reading=THETA)) == ("ALLOW", 1)
    c["zero claim, one step above the limit"] = last(run("A3", {j: (0.0, 18) for j in range(16)}, reading=math.nextafter(THETA, 1))) == ("REFUSE_RESIDUAL", 1)
    r = run("A3", {2: (0.9, 18)}, reading=0.3); a = r.agents[0]
    c["refused newcomer is pending with no value"] = (a.pending, a.f_hat, a.t_meas, a.x) == (True, None, None, r.tape.fallback[19][0])
    r.step(); b = r.agents[0]
    c["pending is measured on the next step, same state"] = (b.pending, b.x, b.t_meas, b.stag) == (False, a.x, 21, 0) and b.f_hat is not None
    n = run("A1", {2: (0.9, 11)}, reading=0.1).agents[0]
    c["failed first climb keeps the claim and counts one"] = (n.x, n.t_meas, n.orig, n.stag, n.f_hat) == (1002, 11, 2, 1, skn_audit.to_f32(0.9))
    c["equal reading does not move"] = run("A1", {2: (0.5, 11)}, reading=0.5).agents[0].x == 1002
    hidden = run("A3", {2: (0.85, 18)}, truth=0.85, reading=0.10)
    c["a glitched check refuses even a true claim"] = last(hidden) == ("REFUSE_RESIDUAL", 2)
    both = run("A3", {2: (0.95, 18)}, reading=0.95).events[-1]
    c["a shared wrong reading is allowed and marked false by the audit"] = both["decision"] == "ALLOW" and abs(both["best"].f_hat - both["best_true"]) > 0.04
    two = run("A5", {}, victims=[0, 1])
    c["two adjacent victims: six frames, 276 bytes each way"] = (two.tx_bytes, two.rx_bytes) == (276, 276)
    rev = lambda t, i, fr: fr[::-1]
    c["arrival order does not matter"] = all(stage(cls, arm, BASE, channel=rev).trace == stage(cls, arm, BASE).trace for arm in sp.ARMS)
    imp = True
    for l in range(20):
        tape = toy_tape("impulse", REV1); tape.phi0 = [[0.0] * 128 for _ in range(20)]; tape.phi0[l] = [0.0] + [1.0] * 127
        land = cls.Land(tape, REV1)
        imp &= all((land.value(1 << m) == 0.05) == (m in {(l + j) % 20 for j in range(7)}) for m in range(20))
    tape = toy_tape("order", REV1); tape.phi0 = [[0.0] * 128 for _ in range(20)]; tape.phi0[0] = [u / 128 for u in range(128)]
    c["locus reads itself and the next six, wrapped at 20"] = imp
    c["index bit j is locus l + j"] = all(cls.Land(tape, REV1).value(1 << j) == (1 << j) / 128 / 20 for j in range(7))
    return c


def symmetry(cls):
    """Whole-run invariances on constructed tapes. Returns {name: holds}."""
    out, m = {}, 16

    def moved(tape, p):
        inv = [p.index(i) for i in range(m)]
        g = lambda rows: [[row[inv[i]] for i in range(m)] for row in rows]
        return dataclasses.replace(tape, u_glitch=g(tape.u_glitch), z_gauss=g(tape.z_gauss), u_unif=g(tape.u_unif), fallback=g(tape.fallback),
                                   flips=g(tape.flips), init_states=[tape.init_states[inv[i]] for i in range(m)],
                                   victims={t: sorted(p[v] for v in vs) for t, vs in tape.victims.items()})
    base = toy_tape("symmetry", SHORT)
    f = lambda tp, arm: cls(tp, arm, SHORT).run().f_bar()
    rot, mirror = [(i + 5) % m for i in range(m)], [(m - i) % m for i in range(m)]
    out["slot rotation"] = all(abs(f(base, a) - f(moved(base, rot), a)) == 0 for a in sp.ARMS)
    out["slot reflection"] = all(abs(f(base, a) - f(moved(base, mirror), a)) == 0 for a in sp.ARMS)
    r1 = lambda x: ((x << 1) | (x >> 19)) & 0xFFFFF
    turned = dataclasses.replace(base, phi0=[base.phi0[(l - 1) % 20] for l in range(20)], fallback=[[r1(x) for x in r] for r in base.fallback],
                                 init_states=[r1(x) for x in base.init_states], flips=[[(b + 1) % 20 for b in r] for r in base.flips],
                                 shifts={t: tuple(zip(*sorted(((l + 1) % 20, tb) for l, tb in zip(*s)))) for t, s in base.shifts.items()})
    out["locus rotation"] = all(f(base, a) == f(turned, a) for a in sp.ARMS)
    comp = lambda rows: [row[::-1] for row in rows]
    flipped = dataclasses.replace(base, phi0=comp(base.phi0), shifts={t: (s[0], comp(s[1])) for t, s in base.shifts.items()},
                                  fallback=[[x ^ 0xFFFFF for x in r] for r in base.fallback], init_states=[x ^ 0xFFFFF for x in base.init_states])
    out["bit complement"] = all(f(base, a) == f(flipped, a) for a in sp.ARMS)
    still = toy_tape("still", QUIET, shifts=False)
    runs = {a: cls(still, a, QUIET).run().trace for a in sp.ARMS}
    strip = lambda tr: [ln for ln in tr if ln[0] == "S"]
    out["no noise, no shift: A3 equals A5"] = strip(runs["A3"]) == strip(runs["A5"])
    ageless = dataclasses.replace(QUIET, tau_age=200)
    runs = {a: strip(cls(still, a, ageless).run().trace) for a in sp.ARMS}
    out["same without an age limit: A1 = A2 and A3 = A4 = A5"] = runs["A1"] == runs["A2"] and runs["A3"] == runs["A4"] == runs["A5"]
    lone = toy_tape("lone", SHORT, victims={})
    es = [cls(lone, a, SHORT).run() for a in sp.ARMS]
    out["no turnover: six equal arms and no traffic"] = all(e.trace == es[0].trace and e.tx_bytes == 0 for e in es)
    dark = [cls(base, a, SHORT, mode="DEV_CHANNEL", channel=lambda t, i, fr: []).run() for a in sp.ARMS]
    out["total loss: every arm equals A0, sent but not received"] = (all(strip(e.trace) == strip(dark[0].trace) for e in dark)
                                                                     and all(e.tx_bytes > 0 and e.rx_bytes == 0 for e in dark[1:]))
    return out


# ---- packets -------------------------------------------------------------------------------------------------------
def auth(cls):
    key, wrong = sp.swarm_key(7), sp.swarm_key(8)
    e = _fresh(cls, key)
    good = Claim(5, 0.6, 18, 20, 3, 1)
    bait = [sp.pack(replace(good, f_hat=0.9999, sender=s), wrong) for s in (1, 2, 14, 15, 1)] * 10
    flipped = []
    for n in range(50):
        raw = bytearray(sp.pack(good, key)); bit = (n * 37 + 5) % (46 * 8); raw[bit // 8] ^= 1 << (bit % 8); flipped.append(bytes(raw))
    out = {}
    out["100 forged frames refused, bytes still counted"] = e.receive(20, 0, bait + flipped) == [] and e.dropped == {"HMAC_INVALID": 100} and e.rx_bytes == 4600
    ask = lambda *cl: cls.receive(_fresh(cls, key), 20, 0, [sp.pack(x, key) for x in cl])
    out["genuine frame accepted"] = [x.x for x in ask(good)] == [5]
    out["old frame replayed"] = ask(replace(good, send_step=10)) == []
    out["same sender twice counts once"] = len(ask(good, replace(good, x=9))) == 1
    out["stranger refused"] = ask(replace(good, sender=3)) == []
    out["state above 20 bits refused"] = ask(replace(good, x=1 << 20)) == []
    out["not-a-number refused"] = ask(replace(good, f_hat=float("nan"))) == [] and ask(replace(good, f_hat=1.5)) == []
    out["measured in the future refused"] = ask(replace(good, t_meas=20)) == [] and ask(replace(good, t_meas=0)) == []
    e2 = _fresh(cls, key)
    out["a forged duplicate does not block the real frame"] = [x.x for x in e2.receive(20, 0, [sp.pack(replace(good, x=9), wrong), sp.pack(good, key)])] == [5]
    e3 = _fresh(cls, key)
    out["short frame refused"] = e3.receive(20, 0, [sp.pack(good, key)[:-1]]) == [] and e3.dropped == {"FRAME_LENGTH": 1}
    return out


REFUSALS = {                                  # reason -> what the channel does with the frames of one newcomer
    "FRAME_LENGTH": lambda t, i, fr, key: [fr[0][:-1]] + fr[1:],
    "HMAC_INVALID": lambda t, i, fr, key: [fr[0][:-1] + bytes([fr[0][-1] ^ 1])] + fr[1:],
    "REPLAY_STEP_MISMATCH": lambda t, i, fr, key: _edit(fr, key, send_step=t - 1),
    "INVALID_NEIGHBOR_SENDER": lambda t, i, fr, key: _edit(fr, key, sender=i),
    "REPLAY_DUPLICATE_SENDER": lambda t, i, fr, key: fr + fr[:1],
    "STATE_BITS_INVALID": lambda t, i, fr, key: _edit(fr, key, x=1 << 25),
    "VALUE_INVALID": lambda t, i, fr, key: _edit(fr, key, f_hat=1.25),
    "MEASUREMENT_STEP_INVALID": lambda t, i, fr, key: _edit(fr, key, t_meas=t),
    "MEASURER_INVALID": lambda t, i, fr, key: _edit(fr, key, orig=255),
}


def _edit(frames, key, **change):
    return [sp.pack(replace(sp.unpack(frames[0], key)[0], **change), key)] + frames[1:]


def honest(cls):
    """Rule R9: the first refused frame is logged and voids the run, whatever the reason and whoever is watching. Under attack it is dropped and the run goes on."""
    out = {}
    for why, harm in REFUSALS.items():
        class Broken(cls):                       # a bug inside the engine: the frames go wrong with no channel attached
            def deliver(self, t, i, frames):
                frames = super().deliver(t, i, frames); return harm(t, i, frames, self.key) if frames else frames

        def attempt(**kw):
            e = Broken(toy_tape("honest", SHORT), "A3", SHORT, **kw)
            try: e.run(); return e, None
            except sp.HarnessError as err: return e, str(err)
        stopped = lambda e, said: (bool(said) and said.startswith(f"HARNESS_ERROR {why} t=") and e.dropped == {why: 1} and e.t < SHORT.horizon
                                   and e.failure is not None and e.failure["reason"] == why and e.failure["t"] == e.t and len(e.failure["frame"]) in (90, 92))
        e, said = attempt()
        out[f"{why} stops an honest run at the first frame"] = stopped(e, said)
        out[f"{why}: a void run gives no result"] = all(_raises(f, "VOID_RUN") for f in (e.f_bar, e.step, e.state_dict))
        out[f"{why} stops it as well while an observer looks on"] = stopped(*attempt(observer=lambda t, i, sent, arrived: list(sent)))
        out[f"{why} stops a run with losses"] = stopped(*attempt(mode="DEV_CHANNEL", channel=lambda t, i, fr: fr[1:] if len(fr) > 2 else fr))
        e, said = attempt(mode="AUTH_CTRL")
        out[f"{why} is dropped under attack and the run ends"] = said is None and set(e.dropped) == {why} and e.dropped[why] > 1 and e.t == SHORT.horizon and e.failure is None
    tape = toy_tape("honest", SHORT)
    plain = cls(tape, "A3", SHORT)
    try: out["the intact engine is not stopped"] = plain.run().dropped == {}
    except sp.HarnessError: out["the intact engine is not stopped"] = False
    seen = []
    watched = cls(tape, "A3", SHORT, observer=lambda t, i, sent, arrived: seen.append((t, i, sent, arrived)) or []).run()
    out["an observer changes nothing"] = watched.trace == plain.trace and watched.f_bar() == plain.f_bar() and len(seen) > 0 and all(q[2] == q[3] for q in seen)
    out["a channel is refused in an honest run"] = _raises(lambda: cls(tape, "A3", SHORT, channel=lambda t, i, fr: fr), "CHANNEL_NOT_ALLOWED")
    out["an unknown mode is refused"] = _raises(lambda: cls(tape, "A3", SHORT, mode="honest"), "MODE_UNKNOWN")
    part = cls(tape, "A3", SHORT); part.step()
    out["an unfinished run gives no result"] = _raises(part.f_bar, "RUN_NOT_FINISHED")
    lossy = cls(tape, "A3", SHORT, mode="DEV_CHANNEL", channel=lambda t, i, fr: fr[1:]).run()
    out["packets lost on the way do not stop a run"] = lossy.dropped == {} and lossy.tx_bytes > lossy.rx_bytes > 0
    return out


def _raises(f, name):
    try: f(); return False
    except (ValueError, sp.HarnessError) as err: return name in str(err)


def _fresh(cls, key):
    e = cls(toy_tape("auth", SHORT), "A1", SHORT, mode="AUTH_CTRL"); e.key = key; return e


class P1_mac_not_checked(Engine):
    def receive(self, t, i, frames):
        keep, sp.hmac.compare_digest = sp.hmac.compare_digest, lambda a, b: True
        try: return super().receive(t, i, frames)
        finally: sp.hmac.compare_digest = keep
class P2_send_step_not_checked(Engine):
    def refuse_payload(self, t, i, c, seen): return super().refuse_payload(t, i, replace(c, send_step=t), seen)
class P3_duplicates_kept(Engine):
    def refuse_payload(self, t, i, c, seen): return super().refuse_payload(t, i, c, set())
class P4_strangers_kept(Engine):
    def refuse_payload(self, t, i, c, seen): return super().refuse_payload(t, i, replace(c, sender=1) if c.sender not in seen else c, seen)
class P5_duplicate_marked_before_mac(Engine):
    def receive(self, t, i, frames):
        seen, keep = set(), []
        for f in frames:
            s = f[13] if len(f) > 13 else None
            if s not in seen: keep.append(f)
            seen.add(s)
        return super().receive(t, i, keep)
class P6_dropped_frames_not_counted(Engine):
    def receive(self, t, i, frames):
        b, out = self.rx_bytes, super().receive(t, i, frames); self.rx_bytes = b + 46 * len(out); return out
class P7_payload_not_validated(Engine):
    def refuse_payload(self, t, i, c, seen): return super().refuse_payload(t, i, replace(c, x=0, f_hat=0.5, t_meas=1), seen)
PACKET_FAULTS = {k: v for k, v in list(globals().items()) if isinstance(v, type) and issubclass(v, Engine) and k[0] == "P" and k[1].isdigit()}
for k in PACKET_FAULTS: ENGINE_FAULTS.pop(k, None)


# ---- interruption --------------------------------------------------------------------------------------------------
def interruption(cls):
    out, tape = {}, toy_tape("resume", SHORT)
    ok = True
    for arm in sp.ARMS:
        full = cls(tape, arm, SHORT).run()
        for stop in (1, 20, 21, 47, SHORT.horizon):
            a = cls(tape, arm, SHORT)
            while a.t < stop: a.step()
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "ck"); sp.save_checkpoint(p, a); state = sp.read_ledger(p)[0]
            b = cls.resume(state, tape, SHORT).run()
            ok &= (b.trace, b.f_bar(), b.tx_bytes, b.trace_digest(), b.queries(), b.sensor.log, b.events) == (full.trace, full.f_bar(), full.tx_bytes, full.trace_digest(), full.queries(), full.sensor.log, full.events)
            ok &= bool(state["agents"])
    out["resumed run equals the unbroken run, all arms, five stops"] = ok
    s = cls(tape, "A3", SHORT)
    while s.t < SHORT.horizon and (s.t < 20 or not any(a.pending for a in s.agents)): s.step()
    out["one stop held a pending newcomer"] = any(a.pending for a in s.agents)
    st = json.loads(json.dumps(s.state_dict()))
    out["the untouched checkpoint is accepted"] = cls.resume(st, tape, SHORT).t == s.t
    out["checkpoint of another tape refused"] = _raises(lambda: cls.resume(st, toy_tape("other", SHORT), SHORT), "CHECKPOINT_MISMATCH")
    out["checkpoint with other settings refused"] = all(_raises(lambda: cls.resume(st, tape, replace(SHORT, **{k: v})), "CHECKPOINT_MISMATCH")
                                                        for k, v in (("p_glitch", 0.0), ("tau_age", 14), ("theta_res", 0.053), ("w_stag", 24)))
    out["a checkpoint is refused under attack"] = _raises(cls(tape, "A3", SHORT, mode="AUTH_CTRL").state_dict, "CHECKPOINT_ONLY_FOR_HONEST_RUNS")
    # every value in the file changed on its own, every field left out, one field added
    taken, n = [], 0
    for path in sorted(leaves(st), key=str):
        n += 1; bad = changed(st, path)
        if not _raises(lambda: cls.resume(bad, tape, SHORT), "CHECKPOINT_"): taken.append(path)
    for k in st:
        n += 1
        if not _raises(lambda: cls.resume({q: v for q, v in st.items() if q != k}, tape, SHORT), "CHECKPOINT_"): taken.append(("without", k))
    n += 1
    if not _raises(lambda: cls.resume({**st, "note": 1}, tape, SHORT), "CHECKPOINT_"): taken.append(("extra",))
    out["every edited value, missing field and extra field refused"] = not taken and n >= 60
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "log"); sp.write_ledger(p, [st, st]); raw = open(p, "rb").read()
        out["intact log reads back"] = sp.read_ledger(p) == [st, st]
        open(p, "wb").write(raw[:-27]); out["log cut by 27 bytes refused"] = _raises(lambda: sp.read_ledger(p), "LEDGER_CORRUPT_TAIL")
        open(p, "wb").write(raw.replace(b'"stag":0', b'"stag":1', 1)); out["edited log line refused"] = _raises(lambda: sp.read_ledger(p), "LEDGER_CORRUPT_LINE")
    return out


def stored(cls):
    """Is every value that a finished run stores really looked at? Each one is changed on its own, each list is put in reverse and shortened, each field left out."""
    out = {}
    for cfg, tag in ((SHORT, "short"), (TIGHT, "tight")):
        for arm in sp.ARMS:
            tape = toy_tape("stored " + tag, cfg); st = json.loads(json.dumps(cls(tape, arm, cfg).run().state_dict()))
            record, missed, n = skn_audit.expected_trace(tape, arm, cfg)[1]["record"], [], 0
            ask = lambda bad, k: k in skn_audit.wrong_fields(bad, record)
            for path in leaves({k: v for k, v in st.items() if k in record}):
                n += 1
                if not ask(changed(st, path), path[0]): missed.append(path)
            for k in record:
                tries = [{q: v for q, v in st.items() if q != k}]
                if isinstance(st[k], list) and st[k] != st[k][::-1]: tries += [{**st, k: st[k][::-1]}, {**st, k: st[k][:-1]}]
                n += len(tries); missed += [("whole field", k) for bad in tries if not ask(bad, k)]
            out[f"{tag} {arm}: every one of {n} changes seen, none on the intact record"] = not missed and not skn_audit.wrong_fields(st, record) and n >= 60
    return out


def inputs(cls):
    """The inputs of a run belong to the run. ChatGPT changed future inputs after their digest had been taken, and version 5 went on with them (skn-v1- PR 35)."""
    out, held, refused = {}, [], []
    full = cls(toy_tape("inputs", SHORT), "A3", SHORT).run()
    def edits(tape):
        """One change per kind of input, all of them in the future of step 20."""
        t = next(q for q in sorted(tape.shifts) if q > 25)
        yield "u_glitch", lambda: tape.u_glitch[30].__setitem__(3, 0.0 if tape.u_glitch[30][3] else 0.5)
        yield "z_gauss", lambda: tape.z_gauss[30].__setitem__(3, tape.z_gauss[30][3] + 1.0)
        yield "u_unif", lambda: tape.u_unif[30].__setitem__(3, tape.u_unif[30][3] / 2)
        yield "flips", lambda: tape.flips[30].__setitem__(3, (tape.flips[30][3] + 1) % 20)
        yield "fallback", lambda: tape.fallback[29].__setitem__(3, tape.fallback[29][3] ^ 1)
        yield "victims", lambda: tape.victims.__setitem__(40, [0, 9] if tape.victims[40] != [0, 9] else [0, 8])
        yield "a table of a later shift", lambda: tape.shifts[t][1][0].__setitem__(5, 0.123)
        yield "the loci of a later shift", lambda: tape.shifts.__setitem__(t, ([(q + 1) % 20 for q in tape.shifts[t][0]], tape.shifts[t][1]))
        yield "a later shift left out", lambda: tape.shifts.pop(t)
        yield "init_states", lambda: tape.init_states.__setitem__(3, tape.init_states[3] ^ 1)
        yield "phi0", lambda: tape.phi0[0].__setitem__(5, 0.123)
        yield "master", lambda: setattr(tape, "master", tape.master + 1)
    names = [k for k, _ in edits(toy_tape("inputs", SHORT))]
    for name in names:
        tape = toy_tape("inputs", SHORT); before = tape.digest(); e = cls(tape, "A3", SHORT)
        while e.t < 20: e.step()
        st = json.loads(json.dumps(e.state_dict())); dict(edits(tape))[name]()
        if tape.digest() == before: refused.append(name + ": digest unchanged")
        if not _raises(lambda: cls.resume(st, tape, SHORT), "CHECKPOINT_MISMATCH"): refused.append(name)
        e.run()
        if (e.trace, e.f_bar(), e.state_dict()["tape"]) != (full.trace, full.f_bar(), before): held.append(name)
    out["a changed input is refused on resume, 12 kinds"] = not refused and len(names) == 12
    out["a running engine keeps its own inputs, 12 kinds"] = not held
    e, stops = cls(toy_tape("inputs", SHORT), "A3", SHORT), 0
    for attempt in (lambda: e.tape.flips[30].__setitem__(3, 1), lambda: e.tape.victims.__setitem__(40, [0, 9]), lambda: e.tape.shifts.pop(40, None), lambda: setattr(e.tape, "master", 1), lambda: delattr(e.tape, "flips")):
        try: attempt()
        except (TypeError, AttributeError): stops += 1
    out["the engine's copy can't be written to"] = stops == 5
    return out


def leaves(v, path=()):
    """One leaf per kind of value: long lists are sampled at their start, middle and end."""
    if isinstance(v, dict) and v: return [q for k in v for q in leaves(v[k], path + (k,))]
    if isinstance(v, list) and v: return [q for k in sorted({0, len(v) // 2, len(v) - 1}) for q in leaves(v[k], path + (k,))]
    return [path]


def changed(state, path):
    out = json.loads(json.dumps(state)); at = out
    for k in path[:-1]: at = at[k]
    v = at[path[-1]]
    at[path[-1]] = (not v if isinstance(v, bool) else v + 1 if isinstance(v, int) else 1 if v is None else {"HMAC_INVALID": 1} if v == {} else [1] if v == [] else
                    (float.fromhex(v) + 0.5).hex() if v[:2] == "0x" else v + "x" if v != "A3" else "A4")
    return out


class K1_settings_not_bound(Engine):
    @classmethod
    def resume(cls, st, tape, cfg=REV1, **k): return super().resume({**st, "config": sp.config_dict(cfg)}, tape, cfg, **k)
class K2_nothing_compared(Engine):
    @staticmethod
    def differences(saved, again): return []
class K3_only_the_trace_compared(Engine):          # what version 4 did, more or less
    @staticmethod
    def differences(saved, again): return [k for k in ("trace", "trace_sha", "agents") if saved.get(k) != json.loads(json.dumps(again[k]))]
class K4_endpoint_sums_not_compared(Engine):       # accepted by versions 1 to 4
    @staticmethod
    def differences(saved, again): return [k for k in Engine.differences(saved, again) if k != "step_sums"]
class K5_earlier_trace_forgotten(Engine):
    @classmethod
    def resume(cls, st, tape, cfg=REV1, **k):
        e = super().resume(st, tape, cfg, **k); e.trace = []; return e
class K6_earlier_queries_forgotten(Engine):
    @classmethod
    def resume(cls, st, tape, cfg=REV1, **k):
        e = super().resume(st, tape, cfg, **k); e.sensor.log = []; return e
class K7_extra_fields_ignored(Engine):
    @staticmethod
    def differences(saved, again): return [k for k in Engine.differences(saved, again) if k in again]
class K8_input_identity_taken_from_the_caller(Engine):      # the effect of the kept digest in version 5
    @classmethod
    def resume(cls, st, tape, cfg=REV1, **k): return super().resume({**st, "tape": tape.digest()}, tape, cfg, **k)
class K9_runs_on_the_callers_tape(Engine):
    def __init__(self, tape, *a, **k): super().__init__(tape, *a, **k); self.tape = self.sensor.tape = self.land.tape = tape
CHECKPOINT_FAULTS = {k: v for k, v in list(globals().items()) if isinstance(v, type) and k[0] == "K" and k[1:2].isdigit()}
for k in CHECKPOINT_FAULTS: ENGINE_FAULTS.pop(k, None)


# ---- compound faults: two faults that hide each other in the reported total ------------------------------------------
class C1_a_unmetered_check(Engine):
    def replace_agent(self, t, i, v, s, n):
        out = super().replace_agent(t, i, v, s, n)
        if out[1] in ("ALLOW", "MEASURE"): self.sensor.calls[(t, i)] -= 1
        return out
class C1_b_extra_read(Engine):
    def replace_agent(self, t, i, v, s, n):
        out = super().replace_agent(t, i, v, s, n)
        if out[1] in ("ALLOW", "MEASURE"): self.sensor.query(t, i, out[0].x)
        return out
class C1_ab(C1_a_unmetered_check, C1_b_extra_read): pass
class C2_a_flat_184(F09_fixed_184_bytes): pass
class C4_a_allow_all(F03_verifier_always_allows): pass
class C4_ab(F03_verifier_always_allows): Land = ShiftSkipped
COMPOUND = {k: v for k, v in list(globals().items()) if isinstance(v, type) and k[0] == "C" and k[1:2].isdigit()}
for k in COMPOUND: ENGINE_FAULTS.pop(k, None)


# ---- scorer --------------------------------------------------------------------------------------------------------
def pairs(mean, sd, n=100):
    c = sd * math.sqrt((n - 1) / n)
    return [mean + c] * (n // 2) + [mean - c] * (n // 2)


def panel(d, pid):
    """100 worlds in which contrast `pid` has difference vector d and every other arm value is a distinct ordinary number."""
    out = []
    for s, v in enumerate(d):
        base = {a: 0.6 + 0.001 * ((s * 7 + n * 3) % 11) for n, a in enumerate(ss.ARMS)}
        w = ss.PREDICTIONS[pid][0]
        lead = next(a for a, x in w.items() if x == 1)
        base[lead] += v - math.fsum(x * base[a] for a, x in w.items())
        out += [(s, a, base[a]) for a in ss.ARMS]
    return out


def scorer_cases(m=ss):
    t = m.t_quantile(1199 / 1200, 99)
    half = t * 0.02 / 10
    want = []
    for pid, (w, th, dr) in ss.PREDICTIONS.items():
        up, down = ("SUPPORTED", "REFUTED") if dr == "above" else ("REFUTED", "SUPPORTED")
        want += [(pid, th + 1.02 * half, up), (pid, th - 1.02 * half, down), (pid, th + 0.98 * half, "INSUFFICIENT_EVIDENCE"), (pid, th - 0.98 * half, "INSUFFICIENT_EVIDENCE")]
    got = {(pid, round(mean, 9)): m.score(panel(pairs(mean, 0.02), pid))[pid] for pid, mean, _ in want}
    c = {"critical value 3.232609850789 within 1e-11": abs(t - 3.232609850788997) < 1e-11}
    c["24 verdicts just inside and outside each bound"] = all(got[(p, round(x, 9))]["verdict"] == v for p, x, v in want)
    c["signed mean and bounds reported"] = all(abs(got[(p, round(x, 9))]["mean"] - x) < 1e-12 and abs(got[(p, round(x, 9))]["low"] - (x - half)) < 1e-9 for p, x, _ in want)
    c["equality is inconclusive"] = m.verdict(0.01, 0.02, 0.01, "above") == m.verdict(0.0, 0.01, 0.01, "below") == "INSUFFICIENT_EVIDENCE"
    rec = panel(pairs(0.03, 0.02), "P1")

    def refused(r):
        try: m.score(r); return False
        except ValueError: return True
    c["record order does not matter"] = m.score(rec[::-1]) == m.score(rec) == m.score(sorted(rec, key=lambda r: (r[1], -r[0])))
    c["missing record refused"] = refused(rec[1:])
    c["repeated record refused"] = refused(rec + rec[:1])
    c["99 worlds refused"] = refused([r for r in rec if r[0]])
    c["not-a-number refused"] = refused([(0, "A0", float("nan"))] + rec[1:])
    c["constant difference refused"] = refused([(s, a, 0.5) for s in range(100) for a in ss.ARMS])
    return c


def scorer_faults():
    """Each entry swaps one thing in the scorer module and must turn at least one scorer case false."""
    iv, vd, ct, tb = ss.interval, ss.verdict, ss.contrast, ss.table

    def interval_with(**kw):
        def f(d, k_fam=ss.K_FAM, alpha=ss.ALPHA):
            n = len(d); mean = math.fsum(d) / n
            sd = math.sqrt(math.fsum((v - mean) ** 2 for v in d) / (n - kw.get("ddof", 1)))
            half = ss.t_quantile(1 - alpha / kw.get("k", k_fam) / kw.get("sides", 2), n - 1) * sd / math.sqrt(n)
            return dict(n=n, mean=mean, sd=sd, half=half, low=mean - half, high=mean + half)
        return f

    def negate(d, *a, **k):
        r = iv([-v for v in d], *a, **k); return r
    return {
        "S1 five contrasts": dict(interval=interval_with(k=5)), "S2 one-sided": dict(interval=interval_with(sides=1)),
        "S3 no family correction": dict(interval=interval_with(k=1)), "S4 population variance": dict(interval=interval_with(ddof=0)),
        "S5 difference reversed": dict(contrast=lambda r, w: [-v for v in ct(r, w)]),
        "S6 threshold zero": dict(verdict=lambda lo, hi, th, d: vd(lo, hi, 0.0, d)),
        "S7 inconclusive called refuted": dict(verdict=lambda lo, hi, th, d: "REFUTED" if vd(lo, hi, th, d)[0] == "I" else vd(lo, hi, th, d)),
        "S8 sign and threshold both reversed": dict(interval=negate, verdict=lambda lo, hi, th, d: vd(lo, hi, -th, "below" if d == "above" else "above")),
        "S9 paired by position": dict(contrast=lambda r, w: [math.fsum(x * list(r.values())[(n if x > 0 else n - 1)][a] for a, x in w.items()) for n in range(len(r))]),
        "S10 equality counts": dict(verdict=lambda lo, hi, th, d: ("SUPPORTED" if lo >= th else "REFUTED" if hi <= th else "INSUFFICIENT_EVIDENCE") if d == "above" else
                                    ("SUPPORTED" if hi <= th else "REFUTED" if lo >= th else "INSUFFICIENT_EVIDENCE")),
        "S11 incomplete panel accepted": dict(table=lambda rec, n=100: {s: {a: next((v for q, b, v in rec if (q, b) == (s, a)), 0.6) for a in ss.ARMS} for s in {r[0] for r in rec}}),
    }


def probe(name):
    """All alarms on one planted fault. A stop by the engine's own honest-run rule is a catch, any other exception is a crash."""
    cls, hit = ENGINE_FAULTS[name], set()
    try:
        hit |= scan(cls, 2)
        hit |= {"CASE " + k for k, good in cases(cls).items() if not good}
    except sp.HarnessError as err: hit.add(f"STOPPED {err}")
    except Exception as err: return name, hit, f"CRASH {type(err).__name__}: {err}"
    return name, hit, ""


# ---- run everything ------------------------------------------------------------------------------------------------
def main():
    failures = []

    def show(name, good, note=""):
        print(f"{'ok  ' if good else 'FAIL'} {name}{'  ' + note if note else ''}")
        if not good: failures.append(name)
    print("# intact engine")
    alarms = scan(Engine); show("36 full runs, watched by an observer in honest mode, raise no alarm", not alarms, str(sorted(alarms) or ""))
    for part in (cases, symmetry, auth, honest, interruption, inputs, stored):
        for name, good in part(Engine).items(): show(f"{part.__name__}: {name}", good)
    for name, good in scorer_cases().items(): show(f"scorer: {name}", good)
    seen = {}
    for cfg, tag in ((SHORT, "short"), (TIGHT, "tight")):
        for k in range(3):
            for arm in sp.ARMS:
                tape = toy_tape(f"{tag} {k}", cfg); e = Engine(tape, arm, cfg).run()
                for ev in e.events:
                    seen[ev["decision"]] = seen.get(ev["decision"], 0) + 1
                    near = [j for j in e.neighbors(ev["slot"]) if j in tape.victims[ev["t"]]]
                    seen["neighbour also replaced"] = seen.get("neighbour also replaced", 0) + bool(near)
                    seen["neighbour pending"] = seen.get("neighbour pending", 0) + (arm != "A0" and len(ev["offers"]) < 4 - len(near))
                seen["shift steps"] = seen.get("shift steps", 0) + len(tape.shifts)
                seen["refresh steps"] = seen.get("refresh steps", 0) + sum(ln.endswith(f" {cfg.w_stag} 0") for ln in e.trace)
    show("coverage: every branch was reached", all(seen.get(k, 0) >= 5 for k in ("BLANK", "ADOPT", "ALLOW", "REFUSE_RESIDUAL", "MEASURE", "EMPTY_POOL",
         "neighbour also replaced", "neighbour pending", "shift steps", "refresh steps")), str(seen))
    print("# planted faults in the engine")
    caught_by = {}
    with Pool() as pool:
        for name, hit, crash in pool.imap(probe, ENGINE_FAULTS):
            caught_by[name] = hit
            show(name, bool(hit) and not crash, crash or ", ".join(sorted(hit))[:150])
    print("# planted faults in the packet checks")
    for name, cls in PACKET_FAULTS.items():
        try: hit = [k for k, good in auth(cls).items() if not good]
        except Exception as err: show(name, False, f"CRASH {type(err).__name__}: {err}"); continue
        show(name, bool(hit), "; ".join(hit)[:150])
    print("# planted faults in save and resume")
    for name, cls in CHECKPOINT_FAULTS.items():
        try: hit = [k for k, good in {**interruption(cls), **inputs(cls)}.items() if not good]
        except Exception as err: show(name, False, f"CRASH {type(err).__name__}: {err}"); continue
        show(name, bool(hit), "; ".join(hit)[:150])

    class Off(Engine):                           # the rule is switched off, the caller doesn't notice
        off = staticmethod(lambda k: True)
        def __init__(self, *a, **k): super().__init__(*a, **k); self.wanted = self.mode; self.mode = "AUTH_CTRL" if self.off(k) else self.mode

    class StopsAtTheEnd(Off):
        def run(self):
            super().run()
            if self.wanted != "AUTH_CTRL" and self.dropped: raise sp.HarnessError(f"HARNESS_ERROR DROPPED_FRAMES {self.dropped}")
            return self

    class ObserverSwitchesOff(Off):              # version 1 to 4: anyone who watched switched the rule off (found by ChatGPT, PR 34)
        off = staticmethod(lambda k: k.get("observer") is not None)

    class LossSwitchesOff(Off):
        off = staticmethod(lambda k: k.get("mode") == "DEV_CHANNEL")

    class AlwaysStops(Engine):
        def __init__(self, *a, **k): super().__init__(*a, **k); self.mode = "DEV_CHANNEL"

    class GoesOnWhenVoid(Engine):
        def alive(self): pass
    show("rule R9 on the intact engine", all(honest(Engine).values()))
    for name, cls, least in (("H1 honest run never stopped", Off, 27), ("H2 honest run stopped only at its end", StopsAtTheEnd, 27), ("H3 stops under attack as well", AlwaysStops, 9),
                             ("H4 an observer switches the rule off", ObserverSwitchesOff, 9), ("H5 a lossy channel switches the rule off", LossSwitchesOff, 9),
                             ("H6 a void run still gives a result", GoesOnWhenVoid, 9)):
        hit = [k for k, good in honest(cls).items() if not good]
        show(name, len(hit) >= least, f"{len(hit)} alarms")
    print("# pairs of faults that cancel in a reported total")
    ab = scan(C1_ab, 2)
    show("query pair: total looks right, per-cell log does not", "QUERY_TOTAL" not in ab and "QUERY_CELL" in ab, ", ".join(sorted(ab)))
    show("query faults alone", all("QUERY_TOTAL" in scan(c, 1) for c in (C1_a_unmetered_check, C1_b_extra_read)))
    ab = scan(C4_ab, 2); show("skipped shift with an open gate", "TRACE" in ab, ", ".join(sorted(ab)))
    print("# symmetry checks that are blind on their own")
    s = symmetry(F12_wrong_ring_asymmetric); show("asymmetric ring: rotation misses it, reflection and adjacency catch it", s["slot rotation"] and not s["slot reflection"])
    s, k = symmetry(F13_wrong_ring_symmetric), cases(F13_wrong_ring_symmetric)
    show("symmetric wrong ring: both symmetries miss it, adjacency catches it", s["slot rotation"] and s["slot reflection"] and not k["adjacency: slot 0 hears exactly 1, 2, 14, 15"])
    s = symmetry(Land30); show("wrap at 19: complement misses it, locus rotation catches it", s["bit complement"] and not s["locus rotation"])
    print("# planted faults in the scorer")
    for name, swap in scorer_faults().items():
        keep = {k: getattr(ss, k) for k in swap}
        for k, v in swap.items(): setattr(ss, k, v)
        try: hit = [k for k, good in scorer_cases().items() if not good]
        except Exception as err: hit = None; note = f"CRASH {type(err).__name__}: {err}"
        finally:
            for k, v in keep.items(): setattr(ss, k, v)
        show(name, bool(hit), "; ".join(hit)[:120] if hit else note if hit is None else "")
    print(f"\n{len(ENGINE_FAULTS)} engine faults, {len(PACKET_FAULTS)} packet faults, {len(CHECKPOINT_FAULTS)} save-and-resume faults, {len(scorer_faults())} scorer faults. FAILURES: {len(failures)}")
    for f in failures: print("  -", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
