"""Candidate mode-T phase primitives; no world generator or study runner."""
from dataclasses import dataclass
from hashlib import sha256

from handover import SIZE, handover, unpack


@dataclass(frozen=True)
class State:
    positions: tuple
    masks: tuple
    visited: frozenset  # Physical first-visit ledger, never a packet claim.


def packet_seed(study, world_seed, walker):
    # Explicit domain separation, unambiguous encoding for integer study seeds.
    if (type(study) is not str or not study or type(world_seed) is not int
            or world_seed < 0 or type(walker) is not int or walker not in (0, 1)):
        raise ValueError("invalid world seed or newcomer")
    data = f"{study!r}|{world_seed}|{walker}".encode("utf-8")
    return int.from_bytes(sha256(data).digest(), "big")


def replace_newcomers(state, arm, budget, seeds):
    """Both packets must be derived from the same immutable source state."""
    packets = tuple(handover(state.masks, i, state.positions[i], arm, budget,
                             seed=seeds[i]) for i in (0, 1))
    return State(state.positions, packets + state.masks[2:], state.visited)


def neighbors(z):
    x, y = z % 40, z // 40
    return tuple((x + a) % 40 + 40 * ((y + b) % 40)
                 for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)))


def choose(position, packet, walker, draw):
    """Mode T ranking and frontier routing, copied from search.py semantics."""
    know, blocked, gap = unpack(packet, walker)
    options = neighbors(position)
    ranks = [-1 if z in blocked else 0 if z in know else 2 if z in gap else 1
             for z in options]
    best = max(ranks)
    ties = [z for z, rank in zip(options, ranks) if rank == best]
    z = ties[int(draw * len(ties))]
    if best == 0:
        queue = [(v, v) for v in ties]
        seen = {position, *ties}
        index = queue.index((z, z))
        queue = queue[index:] + queue[:index]
        for v, step in queue:
            if v not in know:
                z = step
                break
            for w in neighbors(v):
                if w not in seen and w not in blocked:
                    seen.add(w)
                    queue.append((w, step))
    return z


def silent_tick(state, requirements, draws):
    """Post-handoff tick. No sharing, even of newly observed facts."""
    if len(requirements) != SIZE or len(draws) != 8 or not all(0 <= u < 1 for u in draws):
        raise ValueError("invalid explicit fixture or movement draws")
    pos, masks = list(state.positions), list(state.masks)
    visited = set(state.visited)
    attempts, fresh = [], []
    for i, u in enumerate(draws):
        z = choose(pos[i], masks[i], i, u)
        attempts.append(z)
        bad = requirements[z] not in (-1, i % 2)
        if not bad:
            pos[i] = z
            if z not in visited:
                fresh.append((i, z))
            visited.add(z)
        masks[i] |= 1 << (z + (SIZE * (1 + i % 2) if bad else 0))
    return State(tuple(pos), tuple(masks), frozenset(visited)), tuple(attempts), tuple(fresh)


def shortfall(veteran, arm):
    """Paired total first-visit deficit (both newcomers), exactly 80 ticks."""
    for seq in (veteran, arm):
        if len(seq) != 80 or any(type(n) is not int or not 0 <= n <= 2 for n in seq):
            raise ValueError("need 80 integer tick counts between zero and two")
    return sum(veteran) - sum(arm)


def double_half_gap_contrast(veteran, near, none):
    """Twice P5's contrast; negative favors closing half the deficit."""
    return 2 * shortfall(veteran, near) - shortfall(veteran, none)
