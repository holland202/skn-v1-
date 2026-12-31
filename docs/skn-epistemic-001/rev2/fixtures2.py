"""Constructed worlds for the tests, from Python's own generator with a text label. Never a study seed."""
import random

from tapes2 import EPOCHS, K, M, M_REP, M_SHIFT, N, P_SHIFT, T, Tape


def toy(label):
    r = random.Random("skn-epistemic-001 revision 2 " + label)
    table = lambda: tuple(r.random() for _ in range(1 << (K + 1)))
    grid = lambda f: tuple(tuple(f() for _ in range(M)) for _ in range(T))
    shifts = {t: tuple((l, table()) for l in sorted(r.sample(range(N), M_SHIFT))) for t in range(2, T + 1) if r.random() < P_SHIFT}
    return Tape("toy " + label, tuple(table() for _ in range(N)), shifts, grid(r.random), grid(lambda: r.gauss(0, 1)), grid(r.random),
                {t: tuple(sorted(r.sample(range(M), M_REP))) for t in EPOCHS}, grid(lambda: r.randrange(1 << N)), tuple(r.randrange(1 << N) for _ in range(M)),
                grid(lambda: r.randrange(N)), grid(r.random), grid(r.random))


def coarse(label):
    """A world full of ties: table values are multiples of 1/4, no Gaussian noise, wrong readings are multiples of 1/8."""
    t, r = toy(label), random.Random("coarse " + label)
    quarter = lambda: tuple(r.randrange(5) / 4 for _ in range(1 << (K + 1)))
    return Tape("coarse " + label, tuple(quarter() for _ in range(N)), {s: tuple((l, quarter()) for l, _ in rows) for s, rows in t.shifts.items()}, t.u_glitch, tuple((0.0,) * M for _ in range(T)),
                tuple(tuple(r.randrange(9) / 8 for _ in range(M)) for _ in range(T)), t.victims, t.fallback, t.init, t.flips, t.pick1, t.pick2)


def border(level):
    """All true values are 0 or all are 1, with noise: every second reading has to be cut to the range from 0 to 1."""
    t = toy("border"); flat = tuple((float(level),) * (1 << (K + 1)) for _ in range(N))
    return Tape(f"border {level}", flat, {}, t.u_glitch, t.z_gauss, t.u_unif, t.victims, t.fallback, t.init, t.flips, t.pick1, t.pick2)


def edge(delta, later=0.0):
    """Every true value and every reading is 0, but each newcomer reads `delta` on arrival and `later` one step on: a check stands exactly on, above or below its limit."""
    t = toy("edge"); zero = tuple((0.0,) * (1 << (K + 1)) for _ in range(N)); g = [[1.0] * M for _ in range(T)]; u = [[0.0] * M for _ in range(T)]
    for s, slots in t.victims.items():
        for i in slots: g[s - 1][i], u[s - 1][i], g[s][i], u[s][i] = 0.0, delta, 0.0, later
    return Tape(f"edge {delta!r} {later!r}", zero, {}, tuple(map(tuple, g)), tuple((0.0,) * M for _ in range(T)), tuple(map(tuple, u)), t.victims, t.fallback, t.init, t.flips, t.pick1, t.pick2)
