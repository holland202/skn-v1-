"""Trace auditor: rebuilds every state line from the tape and the previous state, without importing the engine.

It shares no code with skn_primary.py and uses a bit-list landscape. The same author wrote both, so agreement is a self-test, not
independent validation. It can also audit another engine's trace and names the first step and slot that differ.
"""
from __future__ import annotations

import math
import struct


def to_f32(v):
    return struct.unpack(">f", struct.pack(">f", v))[0]


class World:
    def __init__(self, tape, cfg):
        self.tape, self.cfg = tape, cfg
        self.phi = {l: list(row) for l, row in enumerate(tape.phi0)}

    def advance(self, t):
        if t in tape_shift_steps(self.tape):
            loci, rows = self.tape.shifts[t]
            for l, row in zip(loci, rows):
                self.phi[l] = list(row)

    def truth(self, x):
        n, k = self.cfg.n_bits, self.cfg.k
        bits = [(x // 2 ** b) % 2 for b in range(n)]
        parts = []
        for l in range(n):
            u = 0
            for j in range(k, -1, -1):
                u = 2 * u + bits[(l + j) % n]
            parts.append(self.phi[l][u])
        return math.fsum(parts) / n

    def read(self, t, slot, x):
        if self.tape.u_glitch[t - 1][slot] < self.cfg.p_glitch:
            raw = self.tape.u_unif[t - 1][slot]
        else:
            raw = self.truth(x) + self.cfg.sigma_obs * self.tape.z_gauss[t - 1][slot]
        return 0.0 if raw < 0 else 1.0 if raw > 1 else raw


def tape_shift_steps(tape):
    return tape.shifts.keys()


def ring(i, m):
    return {(i + 1) % m, (i + 2) % m, (i + m - 1) % m, (i + m - 2) % m}


def fmt(t, i, s):
    inst, x, f, tm, orig, stag, pend = s
    return f"S {t} {i} {inst} {x} {'-' if f is None else float(f).hex()} {'-' if tm is None else tm} {'-' if orig is None else orig} {stag} {int(pend)}"


def expected_trace(tape, arm, cfg):
    """Lossless channel only."""
    w, m, out, frames, reads = World(tape, cfg), cfg.m, [], 0, {}

    def read(t, i, x):
        reads[(t, i)] = reads.get((t, i), 0) + 1
        return w.read(t, i, x)

    state = {}
    for i in range(m):
        x = tape.init_states[i]
        state[i] = (i, x, read(1, i, x), 1, i, 0, False)
        out.append(fmt(1, i, state[i]))
    fresh_id, means = m, [math.fsum(w.truth(state[i][1]) for i in range(m))]
    for t in range(2, cfg.horizon + 1):
        w.advance(t)
        gone, new = list(tape.victims.get(t, [])), {}
        for i in sorted(gone):
            me, spare, note = fresh_id, tape.fallback[t - 1][i], None
            fresh_id += 1
            offers = [] if arm == "A0" else [(j, state[j][1], to_f32(state[j][2]), state[j][3], state[j][4])
                                            for j in sorted(ring(i, m) - set(gone)) if not state[j][6]]
            frames += len(offers)
            usable = [o for o in offers if t - o[3] <= cfg.tau_age] if arm in ("A2", "A4") else offers
            if not usable:
                new[i] = (me, spare, read(t, i, spare), t, me, 0, False)
                note = "BLANK -" if arm == "A0" else "EMPTY_POOL -"
            else:
                top = max(o[2] for o in usable)
                j, x, claim, tm, orig = min(o for o in usable if o[2] == top)
                if arm in ("A1", "A2"):
                    trial = x ^ 2 ** tape.flips[t - 1][i]
                    got = read(t, i, trial)
                    new[i] = (me, trial, got, t, me, 0, False) if got > claim else (me, x, claim, tm, orig, 1, False)
                    note = f"ADOPT {j}"
                else:
                    got = read(t, i, x)
                    if arm == "A5":
                        new[i], note = (me, x, got, t, me, 0, False), f"MEASURE {j}"
                    elif not abs(got - claim) > cfg.theta_res:
                        new[i], note = (me, x, got, t, me, 0, False), f"ALLOW {j}"
                    else:
                        new[i], note = (me, spare, None, None, None, 0, True), f"REFUSE_RESIDUAL {j}"
            out.append(f"R {t} {i} {note} {len(offers)}")
        for i in range(m):
            if i in new:
                continue
            inst, x, f, tm, orig, stag, pend = state[i]
            if pend or stag == cfg.w_stag:
                new[i] = (inst, x, read(t, i, x), t, inst, 0, False)
            else:
                trial = x ^ 2 ** tape.flips[t - 1][i]
                got = read(t, i, trial)
                new[i] = (inst, trial, got, t, inst, 0, False) if got > f else (inst, x, f, tm, orig, stag + 1, False)
        state = new
        out.extend(fmt(t, i, state[i]) for i in range(m))
        means.append(math.fsum(w.truth(state[i][1]) for i in range(m)))
    body = means[cfg.burn_in:]
    return out, dict(frames=frames, bytes=46 * frames, queries=sum(reads.values()), max_reads=max(reads.values()),
                     f_bar=math.fsum(body) / (len(body) * m))


def first_difference(trace, tape, arm, cfg):
    want, meta = expected_trace(tape, arm, cfg)
    for n, (a, b) in enumerate(zip(trace, want)):
        if a != b:
            return dict(line=n + 1, got=a, expected=b)
    if len(trace) != len(want):
        return dict(line=min(len(trace), len(want)) + 1, got=f"{len(trace)} lines", expected=f"{len(want)} lines")
    return None
