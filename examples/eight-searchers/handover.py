"""Candidate SWARM-KNOWLEDGE-003 handover. No study runner or map seeds."""
from random import Random

SIZE = 1600


def distance(a, b):
    dx = abs(a % 40 - b % 40)
    dy = abs(a // 40 - b // 40)
    return min(dx, 40 - dx) + min(dy, 40 - dy)


def handover(masks, walker, position, arm, budget=100, *, seed):
    """Read one frozen end-of-step-80 snapshot, before either replacement."""
    if (len(masks) != 8 or type(walker) is not int or walker not in (0, 1)
            or type(position) is not int or position not in range(SIZE)):
        raise ValueError("expected eight masks and a newcomer at a valid cell")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    if (type(budget) is not int or not 0 <= budget <= 3 * SIZE or
            any(type(m) is not int or m < 0 or m.bit_length() > 3 * SIZE for m in masks)):
        raise ValueError("invalid budget or mask")
    if arm == "NONE":
        return 0
    if arm == "VETERAN":
        return masks[walker]
    pool = 0
    for mask in masks[2:]:
        pool |= mask
    if arm == "FULL":
        return pool
    if arm == "VISITED":
        pool &= (1 << SIZE) - 1
    facts = []
    while pool:
        bit = pool & -pool
        facts.append(bit.bit_length() - 1)
        pool -= bit
    rng = Random(seed)
    if arm == "RANDOM":
        rng.shuffle(facts)
    elif arm in ("NEAR", "MISPLACED", "ROTATED", "VISITED"):
        facts.sort(key=lambda f: (distance(position, f % SIZE), f))
    else:
        raise ValueError(arm)
    dx, dy = divmod(rng.randrange(1, SIZE), 40) if arm == "MISPLACED" else (0, 0)
    turns = rng.randrange(1, 4) if arm == "ROTATED" else 0
    result = 0
    for fact in facts[:budget]:
        kind, cell = divmod(fact, SIZE)
        shifted = (cell % 40 + dx) % 40 + 40 * ((cell // 40 + dy) % 40)
        if turns:
            x0, y0 = position % 40, position // 40
            x, y = cell % 40 - x0, cell // 40 - y0
            for _ in range(turns):
                x, y = -y, x
            shifted = (x0 + x) % 40 + 40 * ((y0 + y) % 40)
        result |= 1 << (kind * SIZE + shifted)
    return result


def unpack(mask, walker):
    """Replace all three routing sets, including when the packet is empty."""
    if (type(walker) is not int or walker not in range(8) or
            type(mask) is not int or mask < 0 or mask.bit_length() > 3 * SIZE):
        raise ValueError("invalid walker or mask")
    visited, blocked, gap = set(), set(), set()
    while mask > 0:
        bit = mask & -mask
        mask -= bit
        kind, cell = divmod(bit.bit_length() - 1, SIZE)
        target = visited if kind == 0 else blocked if kind == 1 + walker % 2 else gap
        target.add(cell)
    return visited, blocked, gap
