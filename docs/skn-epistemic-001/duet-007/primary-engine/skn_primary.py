"""SKN-EPISTEMIC-001 Revision 1: primary engine for arms A0 to A5 (Claude Duet).

Written by Claude Opus 5.6 from Gemini's Revision 1 (skn-v1- 5013839, item 07) and the pins in RECONCILIATION.md.
Direction and responsibility: Chad Edward Holland. SELF-TESTED only. Development use only: there is no confirmation mode here.

Agents see the landscape only through Sensor.query, once per slot and step. Oracle values are computed by Audit, which no policy can reach.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
import struct
from dataclasses import dataclass, replace

from skn_tapes import REV1, Config, Tape

ARMS = ("A0", "A1", "A2", "A3", "A4", "A5")
OFFSETS = (-2, -1, 1, 2)
WIRE = struct.Struct(">IfHHBB")
FRAME_BYTES = WIRE.size + 32
MAC_PREFIX = b"SKN-EPISTEMIC-001|v2|"


def swarm_key(master: int) -> bytes:
    return hashlib.sha256(b"SKN-EPISTEMIC-001|K_SWARM|" + master.to_bytes(16, "big")).digest()


class Landscape:
    """Cyclic NK mean. Bit l of x is locus l; index bit j is locus (l + j) mod N."""

    def __init__(self, tape: Tape, cfg: Config):
        self.cfg, self.tape = cfg, tape
        self.tables = [list(row) for row in tape.phi0]
        self._cache = {}

    def shift(self, t):
        if t in self.tape.shifts:
            for l, row in zip(*self.tape.shifts[t]):
                self.tables[l] = list(row)
            self._cache = {}

    def index(self, l, x):
        return ((x | (x << self.cfg.n_bits)) >> l) & ((1 << (self.cfg.k + 1)) - 1)

    def value(self, x):
        if x not in self._cache:
            self._cache[x] = math.fsum(self.tables[l][self.index(l, x)] for l in range(self.cfg.n_bits)) / self.cfg.n_bits
        return self._cache[x]


class Sensor:
    """The only path from the landscape to an agent. Counts every reading per (step, slot)."""

    def __init__(self, land: Landscape, tape: Tape, cfg: Config):
        self._land, self.tape, self.cfg = land, tape, cfg
        self.calls = {}
        self.log = []

    def query(self, t, slot, x):
        self.calls[(t, slot)] = self.calls.get((t, slot), 0) + 1
        if self.tape.u_glitch[t - 1][slot] < self.cfg.p_glitch:
            r = self.tape.u_unif[t - 1][slot]
        else:
            r = self._land.value(x) + self.cfg.sigma_obs * self.tape.z_gauss[t - 1][slot]
        r = min(max(r, 0.0), 1.0)
        self.log.append((t, slot, x, r))
        return r


@dataclass(frozen=True)
class Agent:
    inst: int
    x: int
    f_hat: object = None
    t_meas: object = None
    orig: object = None
    stag: int = 0
    pending: bool = False


@dataclass(frozen=True)
class Claim:
    x: int
    f_hat: float
    t_meas: int
    send_step: int
    orig: int
    sender: int


def pack(claim: Claim, key: bytes) -> bytes:
    body = WIRE.pack(claim.x, claim.f_hat, claim.t_meas, claim.send_step, claim.orig, claim.sender)
    return body + hmac.new(key, MAC_PREFIX + body, hashlib.sha256).digest()


def unpack(frame: bytes, key: bytes):
    """Authenticate first, then parse. Returns (claim, None) or (None, reason)."""
    if len(frame) != FRAME_BYTES:
        return None, "FRAME_LENGTH"
    body, tag = frame[:WIRE.size], frame[WIRE.size:]
    if not hmac.compare_digest(hmac.new(key, MAC_PREFIX + body, hashlib.sha256).digest(), tag):
        return None, "HMAC_INVALID"
    return Claim(*WIRE.unpack(body)), None


MODES = ("HONEST", "DEV_CHANNEL", "AUTH_CTRL")   # nothing between the agents | frames may get lost or change order | attacks


class HarnessError(RuntimeError):
    """The engine broke one of its own rules in an honest run. The run is void, not a result."""



class Engine:
    Land, Sense = Landscape, Sensor          # replaced only by the fault tests

    def __init__(self, tape: Tape, arm: str, cfg: Config = REV1, mode="HONEST", channel=None, observer=None):
        if arm not in ARMS:
            raise ValueError("ARM_UNKNOWN")
        if mode not in MODES:
            raise ValueError("MODE_UNKNOWN")
        if channel is not None and mode == "HONEST":
            raise ValueError("CHANNEL_NOT_ALLOWED_IN_HONEST_MODE")
        tape = tape.frozen()                     # the run's own copy, which nobody can change
        self.tape, self.arm, self.cfg = tape, arm, cfg
        self.land = self.Land(tape, cfg)
        self.sensor = self.Sense(self.land, tape, cfg)
        self.key = swarm_key(tape.master)
        self.mode = mode                         # rule R9: a refused frame voids the run in every mode but AUTH_CTRL
        self.channel = channel                   # changes the traffic: (t, receiver, frames) -> frames that arrive. Never in HONEST mode
        self.observer = observer                 # only looks: (t, receiver, frames sent, frames arrived). Its answer is not used
        self.failure = None                      # why the run is void
        self.t = 0
        self.agents = []
        self.next_inst = cfg.m
        self.tx_bytes = self.rx_bytes = 0
        self.dropped = {}
        self.trace = []                          # canonical text, one line per slot and step, plus one per replacement
        self.events = []                         # replacement records for the audit
        self.step_sums = []                      # end-of-step sum of true values, one per step

    # ---- topology and offers -------------------------------------------------------------------------------------
    def neighbors(self, i):
        return sorted((i + o) % self.cfg.m for o in OFFSETS)

    def senders(self, i, victims, snap):
        return [j for j in self.neighbors(i) if j not in victims and not snap[j].pending]

    def offers(self, t, i, victims, snap):
        frames = []
        for j in self.senders(i, victims, snap):
            a = snap[j]
            frames.append(pack(Claim(a.x, a.f_hat, a.t_meas, t, a.orig, j), self.key))
        self.tx_bytes += FRAME_BYTES * len(frames)
        arrived = self.deliver(t, i, frames)
        if self.observer is not None:
            self.observer(t, i, tuple(frames), tuple(arrived))
        return self.receive(t, i, arrived)

    def deliver(self, t, i, frames):
        return list(frames) if self.channel is None else list(self.channel(t, i, list(frames)))

    def receive(self, t, i, frames):
        accepted, seen = [], set()
        for frame in frames:
            self.rx_bytes += len(frame)
            claim, why = unpack(frame, self.key)
            if why is None:
                why = self.refuse_payload(t, i, claim, seen)
            if why is not None:
                self.dropped[why] = self.dropped.get(why, 0) + 1
                if self.mode != "AUTH_CTRL":     # rule R9: logged first, then the whole run is void
                    self.failure = dict(reason=why, t=t, receiver=i, arm=self.arm, mode=self.mode, frame=bytes(frame).hex())
                    raise HarnessError(f"HARNESS_ERROR {why} t={t} receiver={i}")
                continue
            seen.add(claim.sender)
            accepted.append(claim)
        return sorted(accepted, key=lambda c: c.sender)

    def refuse_payload(self, t, i, c, seen):
        if c.send_step != t:
            return "REPLAY_STEP_MISMATCH"
        if c.sender not in self.neighbors(i):
            return "INVALID_NEIGHBOR_SENDER"
        if c.sender in seen:
            return "REPLAY_DUPLICATE_SENDER"
        if c.x >> self.cfg.n_bits:
            return "STATE_BITS_INVALID"
        if not (math.isfinite(c.f_hat) and 0.0 <= c.f_hat <= 1.0):
            return "VALUE_INVALID"
        if not 1 <= c.t_meas < t:
            return "MEASUREMENT_STEP_INVALID"
        if c.orig > 254:
            return "MEASURER_INVALID"
        return None

    # ---- policies ------------------------------------------------------------------------------------------------
    def select(self, offers):
        best = None
        for c in offers:                         # ascending sender, strict comparison: smallest sender wins a tie
            if best is None or c.f_hat > best.f_hat:
                best = c
        return best

    def fresh(self, t, c):
        return t - c.t_meas <= self.cfg.tau_age

    def residual_ok(self, reading, c):
        return abs(reading - c.f_hat) <= self.cfg.theta_res

    def blank(self, t, i, inst):
        x = self.tape.fallback[t - 1][i]
        return Agent(inst, x, self.sensor.query(t, i, x), t, inst)

    def climb(self, t, i, a):
        x = a.x ^ (1 << self.tape.flips[t - 1][i])
        r = self.sensor.query(t, i, x)
        if r > a.f_hat:
            return replace(a, x=x, f_hat=r, t_meas=t, orig=a.inst, stag=0)
        return replace(a, stag=a.stag + 1)

    def replace_agent(self, t, i, victims, snap, inst):
        """Returns (new agent, decision, chosen claim or None, number of accepted offers, accepted offers)."""
        if self.arm == "A0":
            return self.blank(t, i, inst), "BLANK", None, []
        offers = self.offers(t, i, victims, snap)
        pool = [c for c in offers if self.fresh(t, c)] if self.arm in ("A2", "A4") else offers
        best = self.select(pool)
        if best is None:
            return self.blank(t, i, inst), "EMPTY_POOL", None, offers
        if self.arm in ("A1", "A2"):
            return self.climb(t, i, Agent(inst, best.x, best.f_hat, best.t_meas, best.orig)), "ADOPT", best, offers
        reading = self.sensor.query(t, i, best.x)
        if self.arm == "A5" or self.residual_ok(reading, best):
            return Agent(inst, best.x, reading, t, inst), "MEASURE" if self.arm == "A5" else "ALLOW", best, offers
        return Agent(inst, self.tape.fallback[t - 1][i], pending=True), "REFUSE_RESIDUAL", best, offers

    def survivor(self, t, i, a):
        if a.pending or a.stag >= self.cfg.w_stag:
            return Agent(a.inst, a.x, self.sensor.query(t, i, a.x), t, a.inst)
        return self.climb(t, i, a)

    # ---- one step ------------------------------------------------------------------------------------------------
    def alive(self):
        if self.failure is not None:
            raise HarnessError(f"HARNESS_ERROR VOID_RUN {self.failure['reason']} t={self.failure['t']}")

    def step(self):
        self.alive()
        t = self.t = self.t + 1
        cfg = self.cfg
        if t == 1:
            self.agents = [Agent(i, x, self.sensor.query(1, i, x), 1, i) for i, x in enumerate(self.tape.init_states)]
        else:
            self.land.shift(t)
            snap = tuple(self.agents)
            victims = self.tape.victims.get(t, [])
            staged = {}
            for n, i in enumerate(victims):
                inst = self.next_inst + n
                staged[i], decision, best, offers = self.replace_agent(t, i, set(victims), snap, inst)
                self.record(t, i, inst, decision, best, offers)
            self.next_inst += len(victims)
            for i in range(cfg.m):
                if i not in staged:
                    staged[i] = self.survivor(t, i, snap[i])
            self.agents = [staged[i] for i in range(cfg.m)]
        for i, a in enumerate(self.agents):
            self.trace.append(state_line(t, i, a))
        self.step_sums.append(math.fsum(self.endpoint_values().values()))

    def endpoint_values(self):
        """True value of every slot at the end of a step, pending newcomers included (rule R6). The endpoint is computed from this and nothing else."""
        return {i: self.land.value(a.x) for i, a in enumerate(self.agents)}

    def record(self, t, i, inst, decision, best, offers):
        self.events.append(dict(t=t, slot=i, inst=inst, decision=decision, best=best, offers=offers,
                                f_true=[self.land.value(c.x) for c in offers], best_true=None if best is None else self.land.value(best.x)))
        sender = "-" if best is None else best.sender
        self.trace.append(f"R {t} {i} {decision} {sender} {len(offers)}")

    def run(self):
        while self.t < self.cfg.horizon:
            self.step()
        if self.mode != "AUTH_CTRL" and self.dropped:
            raise HarnessError(f"HARNESS_ERROR DROPPED_FRAMES {self.dropped}")
        return self

    # ---- results -------------------------------------------------------------------------------------------------
    def f_bar(self):
        self.alive()
        if self.t != self.cfg.horizon or len(self.step_sums) != self.cfg.horizon:
            raise ValueError("RUN_NOT_FINISHED")
        rows = self.step_sums[self.cfg.burn_in:]
        return math.fsum(rows) / (len(rows) * self.cfg.m)

    def queries(self):
        return sum(self.sensor.calls.values())

    def trace_digest(self):
        return hashlib.sha256(("\n".join(self.trace) + "\n").encode()).hexdigest()

    # ---- checkpoint, version 3 ------------------------------------------------------------------------------------
    # Versions 1 and 2 put a saved state back into a new engine and tested parts of it. ChatGPT found three gaps in version 1 (skn-v1- PR 32),
    # and version 2 still took an edited endpoint sum. Now a resumed run is replayed from step 1, and every saved field has to come out again.
    def state_dict(self):
        """The whole run so far: what it reports, what it knows and what it was run with."""
        self.alive()
        if self.mode != "HONEST":
            raise ValueError("CHECKPOINT_ONLY_FOR_HONEST_RUNS")
        return dict(version=3, mode=self.mode, arm=self.arm, tape=self.tape.digest(), config=config_dict(self.cfg), t=self.t, next_inst=self.next_inst,
                    tx=self.tx_bytes, rx=self.rx_bytes, dropped=dict(self.dropped), step_sums=[v.hex() for v in self.step_sums],
                    trace=list(self.trace), trace_sha=self.trace_digest(),
                    calls=[[t, i, n] for (t, i), n in self.sensor.calls.items()], log=[[t, i, x, r.hex()] for t, i, x, r in self.sensor.log],
                    events=[event_out(ev) for ev in self.events],
                    agents=[dict(inst=a.inst, x=a.x, f_hat=None if a.f_hat is None else a.f_hat.hex(), t_meas=a.t_meas, orig=a.orig,
                                 stag=a.stag, pending=a.pending) for a in self.agents])

    @staticmethod
    def differences(saved, again):
        text = lambda v: json.dumps(v, sort_keys=True)
        return sorted(k for k in set(saved) | set(again) if k not in saved or k not in again or text(saved[k]) != text(again[k]))

    @classmethod
    def resume(cls, saved, tape, cfg=REV1, observer=None):
        """Runs the same episode again up to the saved step, compares every field and goes on from there. An observer sees the whole run."""
        if saved.get("version") != 3 or saved.get("mode") != "HONEST":
            raise ValueError("CHECKPOINT_VERSION")
        tape = tape.frozen()                     # checked and used: the same copy
        if saved.get("tape") != tape.digest() or saved.get("config") != config_dict(cfg) or saved.get("arm") not in ARMS:
            raise ValueError("CHECKPOINT_MISMATCH")
        if type(saved.get("t")) is not int or not 1 <= saved["t"] <= cfg.horizon:
            raise ValueError("CHECKPOINT_STEP")
        e = cls(tape, saved.get("arm"), cfg, observer=observer)
        while e.t < saved["t"]:
            e.step()
        wrong = cls.differences(saved, e.state_dict())
        if wrong:
            raise ValueError("CHECKPOINT_DIFFERS " + " ".join(wrong))
        return e


def config_dict(cfg):
    return {k: v.hex() if isinstance(v, float) else list(v) if isinstance(v, tuple) else v for k, v in vars(cfg).items()}


def event_out(ev):
    c = lambda q: None if q is None else [q.x, q.f_hat.hex(), q.t_meas, q.send_step, q.orig, q.sender]
    return dict(ev, best=c(ev["best"]), offers=[c(q) for q in ev["offers"]], f_true=[v.hex() for v in ev["f_true"]],
                best_true=None if ev["best_true"] is None else ev["best_true"].hex())


def state_line(t, i, a):
    f = "-" if a.f_hat is None else float(a.f_hat).hex()
    return f"S {t} {i} {a.inst} {a.x} {f} {'-' if a.t_meas is None else a.t_meas} {'-' if a.orig is None else a.orig} {a.stag} {int(a.pending)}"


# ---- durable log: one JSON object per line, each with its own checksum ------------------------------------------------
def write_ledger(path, rows):
    with open(path, "w") as fh:
        for row in rows:
            body = json.dumps(row, sort_keys=True, separators=(",", ":"))
            fh.write(hashlib.sha256(body.encode()).hexdigest() + " " + body + "\n")


def save_checkpoint(path, engine):
    """Replace the checkpoint in one move: a reader sees the old file or the new one, never a half-written one."""
    tmp = f"{path}.new"
    write_ledger(tmp, [engine.state_dict()])
    with open(tmp, "rb") as fh:
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    folder = os.open(os.path.dirname(os.path.abspath(path)), os.O_RDONLY)
    try:
        os.fsync(folder)
    finally:
        os.close(folder)


def read_ledger(path):
    raw = open(path, "rb").read()
    if raw and not raw.endswith(b"\n"):
        raise ValueError("LEDGER_CORRUPT_TAIL")
    out = []
    for n, line in enumerate(raw.splitlines()):
        digest, _, body = line.partition(b" ")
        if hashlib.sha256(body).hexdigest().encode() != digest:
            raise ValueError(f"LEDGER_CORRUPT_LINE {n + 1}")
        out.append(json.loads(body))
    return out
