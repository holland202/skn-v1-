"""SKN-EPISTEMIC-001 Revision 2: inputs. No rule of any arm is in here. The first six streams are those of Revision 1, the seventh is new."""
import hashlib
from dataclasses import dataclass

import numpy as np

N, K, M, T = 20, 6, 16, 200
EPOCHS = tuple(range(20, 191, 10))
P_SHIFT, M_SHIFT, M_REP = 0.04, 6, 2


@dataclass(frozen=True)
class Tape:
    name: str
    phi0: tuple          # [locus][index]
    shifts: dict         # t -> ((locus, table), ...)
    u_glitch: tuple      # [t-1][slot], also the next two
    z_gauss: tuple
    u_unif: tuple
    victims: dict        # t -> two slots, ascending
    fallback: tuple      # [t-1][slot]
    init: tuple
    flips: tuple         # [t-1][slot]
    pick1: tuple         # [t-1][slot], new in Revision 2
    pick2: tuple

    def lines(self):
        """Canonical text. Floats in float.hex form, so nothing is rounded."""
        hexed = lambda row: " ".join(float(v).hex() for v in row)
        for l, row in enumerate(self.phi0): yield f"phi0 {l} {hexed(row)}"
        for t in sorted(self.shifts):
            for l, row in self.shifts[t]: yield f"shift {t} {l} {hexed(row)}"
        for name in ("u_glitch", "z_gauss", "u_unif", "pick1", "pick2"):
            for t, row in enumerate(getattr(self, name), 1): yield f"{name} {t} {hexed(row)}"
        for t in sorted(self.victims): yield f"victims {t} " + " ".join(map(str, self.victims[t]))
        for name in ("fallback", "flips"):
            for t, row in enumerate(getattr(self, name), 1): yield f"{name} {t} " + " ".join(map(str, row))
        yield "init " + " ".join(map(str, self.init))

    def digest(self):
        return hashlib.sha256("".join(line + "\n" for line in self.lines()).encode()).hexdigest()


def smallest(u, k):
    """k different indices: those of the k smallest numbers, then in ascending order."""
    return tuple(sorted(sorted(range(len(u)), key=lambda i: (u[i], i))[:k]))


def make_tape(seed):
    if type(seed) is not int or seed < 0: raise ValueError("SEED_INVALID")
    land, shift, obs, turn, init, agent, pick = (np.random.Generator(np.random.PCG64(c)) for c in np.random.SeedSequence(seed).spawn(7))
    size, idx = 1 << N, 1 << (K + 1)
    rows = lambda a: tuple(map(tuple, a.tolist()))
    whole = lambda a: tuple(tuple(int(v) for v in row) for row in np.floor(a).tolist())
    phi0 = rows(land.random((N, idx)))
    shifts = {}
    for t in range(2, T + 1):
        if shift.random() < P_SHIFT:
            loci = smallest(shift.random(N).tolist(), M_SHIFT)
            shifts[t] = tuple(zip(loci, rows(shift.random((M_SHIFT, idx)))))
    g, z, u = rows(obs.random((T, M))), rows(obs.standard_normal((T, M))), rows(obs.random((T, M)))
    victims = {t: smallest(turn.random(M).tolist(), M_REP) for t in EPOCHS}
    fallback = whole(turn.random((T, M)) * size)
    start = tuple(int(v) for v in np.floor(init.random(M) * size))
    flips = whole(agent.random((T, M)) * N)
    return Tape(str(seed), phi0, shifts, g, z, u, victims, fallback, start, flips, rows(pick.random((T, M))), rows(pick.random((T, M))))
