"""Betting interval for the mean of a fixed number of values in [0, 1], read in a fixed order (Waudby-Smith and Ramdas, arXiv 2010.09686).
The form that returns None when every mean is rejected, and the refusal of bad input, are ChatGPT's (bounds.py, TRIAD-7). Used by the final report only."""
import math

import numpy as np

CAP = 0.90


def interval(diffs, *, worlds, alpha, cap=CAP):
    """diffs: one difference of two means per world, each in [-1, 1], in the order of the worlds. Returns (low, high) or None. Not covered with probability at most alpha."""
    d = np.asarray(diffs, float)
    if d.ndim != 1 or type(worlds) is not int or len(d) != worlds or worlds < 1 or not np.isfinite(d).all() or (abs(d) > 1).any() or not 0 < alpha < 1 or not 0 < cap < 1:
        raise ValueError("INTERVAL_INPUT")
    x, goal, t = (d + 1) / 2, math.log(2 / alpha), np.arange(1, worlds + 1)
    mean = (0.5 + np.cumsum(x)) / (1 + t); var = (0.25 + np.cumsum((x - mean) ** 2)) / (1 + t)
    stake = np.sqrt(2 * goal / (worlds * np.r_[0.25, var[:-1]]))                 # uses earlier worlds only

    def rejected(m, side):
        room = m if side > 0 else 1 - m
        bet = np.minimum(stake, cap / room) if room > 0 else stake
        return np.max(np.cumsum(np.log1p(side * bet * (x - m)))) >= goal

    def edge(side):
        inside, out = (1.0, 0.0) if side > 0 else (0.0, 1.0)
        if not rejected(out, side): return out
        for _ in range(52):
            m = (inside + out) / 2
            if rejected(m, side): out = m
            else: inside = m
        return out                                                             # the last rejected mean: rounded outward

    low, high = edge(1), edge(-1)
    return None if low > high else (2 * low - 1, 2 * high - 1)
