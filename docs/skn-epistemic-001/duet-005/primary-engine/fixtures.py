"""Constructed tapes for the fault tests. They come from Python's own generator with a text label, never from a study seed."""
import random

from skn_tapes import REV1, Tape, smallest


def toy_tape(label, cfg=REV1, victims=None, shifts=True):
    r = random.Random("skn-epistemic-001 fixture " + label)
    size = 1 << (cfg.k + 1)

    def table():
        return [r.random() for _ in range(size)]
    grid = lambda f: [[f() for _ in range(cfg.m)] for _ in range(cfg.horizon)]
    moves = {}
    if shifts:
        for t in range(2, cfg.horizon + 1):
            if r.random() < cfg.p_shift:
                moves[t] = (sorted(r.sample(range(cfg.n_bits), cfg.m_shift)), [table() for _ in range(cfg.m_shift)])
    if victims is None:
        victims = {t: smallest([r.random() for _ in range(cfg.m)], cfg.m_rep) for t in cfg.epochs if t <= cfg.horizon}
    return Tape("fixture " + label, [table() for _ in range(cfg.n_bits)], moves, grid(r.random), grid(lambda: r.gauss(0, 1)), grid(r.random),
                victims, grid(lambda: r.randrange(1 << cfg.n_bits)), [r.randrange(1 << cfg.n_bits) for _ in range(cfg.m)],
                grid(lambda: r.randrange(cfg.n_bits)), master=int.from_bytes(label.encode()[:16], "big"))
