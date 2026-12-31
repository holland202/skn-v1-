"""SKN-EPISTEMIC-001 Revision 1: input tapes. Contains no policy and no arm.

Every random number an episode can use is drawn here, before any agent acts, so the six arms share identical inputs.
Draw order (pins T1 to T8 in RECONCILIATION.md) is fixed below. Only Generator.random() and Generator.standard_normal() are used.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, fields
from types import MappingProxyType

import numpy as np

STREAMS = ("rng_landscape", "rng_shifts", "rng_obs", "rng_turnover", "rng_init", "rng_agent")


@dataclass(frozen=True)
class Config:
    n_bits: int = 20
    k: int = 6
    m: int = 16
    horizon: int = 200
    burn_in: int = 20
    p_shift: float = 0.04
    m_shift: int = 6
    p_glitch: float = 0.12
    sigma_obs: float = 0.015
    theta_res: float = 2.5 * 2.0 ** 0.5 * 0.015
    tau_age: int = 15
    w_stag: int = 25
    m_rep: int = 2
    epochs: tuple = tuple(range(20, 191, 10))


REV1 = Config()


@dataclass
class Tape:
    seed: object
    phi0: list                 # [locus][index] -> value
    shifts: dict               # t -> (sorted loci, [table per locus])
    u_glitch: list             # [t-1][slot]
    z_gauss: list
    u_unif: list
    victims: dict              # t -> sorted slots
    fallback: list             # [t-1][slot] -> 20-bit state
    init_states: list          # [slot] -> 20-bit state
    flips: list                # [t-1][slot] -> bit 0..19
    master: int = 0

    def lines(self):
        """Canonical text form. Floats use float.hex, so the text is exact."""
        yield f"seed {self.seed}"
        yield f"master {self.master}"
        for l, row in enumerate(self.phi0):
            yield f"phi0 {l} " + " ".join(float(v).hex() for v in row)
        for t in sorted(self.shifts):
            loci, tables = self.shifts[t]
            for l, row in zip(loci, tables):
                yield f"shift {t} {l} " + " ".join(float(v).hex() for v in row)
        for name, rows in (("u_glitch", self.u_glitch), ("z_gauss", self.z_gauss), ("u_unif", self.u_unif)):
            for i, row in enumerate(rows):
                yield f"{name} {i + 1} " + " ".join(float(v).hex() for v in row)
        for t in sorted(self.victims):
            yield f"victims {t} " + " ".join(map(str, self.victims[t]))
        for name, rows in (("fallback", self.fallback), ("flips", self.flips)):
            for i, row in enumerate(rows):
                yield f"{name} {i + 1} " + " ".join(map(str, row))
        yield "init " + " ".join(map(str, self.init_states))

    def digest(self):
        """Worked out afresh at every call. Until version 5 it was kept after the first call, so a later change of the inputs went unseen (ChatGPT, skn-v1- PR 35)."""
        h = hashlib.sha256()
        for line in self.lines():
            h.update(line.encode() + b"\n")
        return h.hexdigest()

    def frozen(self):
        return FrozenTape(self)


def fixed(v):
    if isinstance(v, (list, tuple)): return tuple(fixed(q) for q in v)
    if isinstance(v, (dict, MappingProxyType)): return MappingProxyType({k: fixed(q) for k, q in v.items()})
    if v is None or isinstance(v, (int, float, str)): return v
    raise TypeError(f"TAPE_TYPE {type(v).__name__}")


class FrozenTape(Tape):
    """A copy of its own that can't be written to. The engine runs on this one, so whatever happens to the caller's tape later changes neither the run nor its identity."""
    def __init__(self, tape):
        for f in fields(Tape):
            object.__setattr__(self, f.name, fixed(getattr(tape, f.name)))
        object.__setattr__(self, "identity", super().digest())

    def __setattr__(self, *a): raise TypeError("TAPE_FROZEN")
    def __delattr__(self, *a): raise TypeError("TAPE_FROZEN")
    def digest(self): return self.identity
    def frozen(self): return self


def smallest(uniforms, k):
    """k distinct indices, uniform without replacement: the k smallest of i.i.d. uniforms, then sorted ascending."""
    order = sorted(range(len(uniforms)), key=lambda i: (uniforms[i], i))
    return sorted(order[:k])


def make_tape(seed: int, cfg: Config = REV1) -> Tape:
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("SEED_INVALID")
    children = np.random.SeedSequence(seed).spawn(6)
    rng = {name: np.random.Generator(np.random.PCG64(c)) for name, c in zip(STREAMS, children)}
    size = 1 << cfg.n_bits
    n_idx = 1 << (cfg.k + 1)
    phi0 = rng["rng_landscape"].random((cfg.n_bits, n_idx)).tolist()
    shifts = {}
    for t in range(2, cfg.horizon + 1):
        if rng["rng_shifts"].random() < cfg.p_shift:
            loci = smallest(rng["rng_shifts"].random(cfg.n_bits).tolist(), cfg.m_shift)
            shifts[t] = (loci, rng["rng_shifts"].random((cfg.m_shift, n_idx)).tolist())
    shape = (cfg.horizon, cfg.m)
    u_glitch = rng["rng_obs"].random(shape).tolist()
    z_gauss = rng["rng_obs"].standard_normal(shape).tolist()
    u_unif = rng["rng_obs"].random(shape).tolist()
    victims = {t: smallest(rng["rng_turnover"].random(cfg.m).tolist(), cfg.m_rep) for t in cfg.epochs}
    fallback = np.floor(rng["rng_turnover"].random(shape) * size).astype(int).tolist()
    init_states = np.floor(rng["rng_init"].random(cfg.m) * size).astype(int).tolist()
    flips = np.floor(rng["rng_agent"].random(shape) * cfg.n_bits).astype(int).tolist()
    return Tape(seed, phi0, shifts, u_glitch, z_gauss, u_unif, victims, fallback, init_states, flips, master=seed)
