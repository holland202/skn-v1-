"""Draft mission runner. No registered manifest or default study seeds."""
from dataclasses import dataclass
from random import Random
from handover import distance, handover, unpack
from handover_phase import State, packet_seed, replace_newcomers, silent_tick

BUDGETS = (25, 50, 100, 200, 400)
ARMS = (("NONE", 0), ("FULL", 0), ("VETERAN", 0)) + tuple(
    (arm, b) for arm in ("NEAR", "RANDOM", "ROTATED", "MISPLACED", "VISITED") for b in BUDGETS)
KNOWN_USED = frozenset(n for start in (0, 1000, 10000, 11000) for n in range(start, start+256))


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class World:
    requirements: tuple
    start: tuple
    targets: frozenset
    draws: tuple


def make_world(seed):
    """Same RNG order and distributions as search.py. Not called in fixture tests."""
    require(type(seed) is int and 0 <= seed < 70000, "bad world seed")
    r = Random(seed)
    cells = list(range(1600))
    req = [-1]*800 + [0]*400 + [1]*400
    r.shuffle(req)
    start = r.sample([z for z in cells if req[z] < 0], 8)
    if seed < 10000:
        targets = set(r.sample(cells, 80))
    else:
        centers = r.sample(cells, 8)
        targets = set()
        while len(targets) < 80:
            z = r.choice(centers)
            x = (z % 40 + round(r.gauss(0, 2))) % 40
            y = (z // 40 + round(r.gauss(0, 2))) % 40
            targets.add(x + 40*y)
    rng = Random(70000 + seed)
    return World(tuple(req), tuple(start), frozenset(targets),
                 tuple(rng.random() for _ in range(1280)))


def validate_manifest(seeds, used, per_stratum=256):
    require(all(type(s) is int and 0 <= s < 70000 for s in seeds), "bad map seed")
    require(all(type(s) is int for s in used), "used seeds must be integers")
    require(len(seeds) == len(set(seeds)) == 2*per_stratum, "missing/repeated map")
    require(sum(s < 10000 for s in seeds) == per_stratum, "unbalanced strata")
    require(not set(seeds) & (set(used) | KNOWN_USED), "past map seed reused")


def ring_tick(state, req, draws):
    state, attempts, fresh = silent_tick(state, req, draws)
    old = state.masks
    masks = tuple(old[i] | old[(i-1)%8] | old[(i+1)%8] for i in range(8))
    return State(state.positions, masks, state.visited), attempts, fresh


def run_fixture(world, seeds, arms=ARMS, capture=False):
    """Run documented full paired mission on explicit input. No seed generator here."""
    require(len(world.requirements)==1600 and len(world.start)==8 and
            len(set(world.start))==8 and len(world.draws)==1280, "bad fixture dimensions")
    require(all(type(x) is int and x in (-1,0,1) for x in world.requirements), "bad terrain")
    require(all(type(z) is int and 0<=z<1600 and world.requirements[z]==-1 for z in world.start), "bad start")
    require(len(world.targets)==80 and all(type(z) is int and 0<=z<1600 for z in world.targets), "bad targets")
    require(all(type(u) is float and 0<=u<1 for u in world.draws), "bad movement draws")
    require(len(arms)==len(set(arms)), "duplicate arms")
    state = State(world.start, (0,)*8, frozenset())
    prefix = []
    pre_blocked = pre_accepted = 0
    for t in range(80):
        state, attempts, fresh = ring_tick(state, world.requirements, world.draws[8*t:8*t+8])
        require(len(attempts)==8, "prefix attempts")
        pre_blocked += sum(world.requirements[z] not in (-1,i%2) for i,z in enumerate(attempts))
        pre_accepted += sum(world.requirements[z] in (-1,i%2) for i,z in enumerate(attempts))
        require(all(unpack(m,i)[0] <= state.visited for i,m in enumerate(state.masks)), "pre claims")
        if capture:
            prefix.append((state, attempts, fresh))
    snapshot = state
    full = handover(snapshot.masks,0,snapshot.positions[0],"FULL",0,seed=seeds[0])
    for i in (0,1):
        require(not snapshot.masks[i] & ~full and (full & ~snapshot.masks[i]).bit_count()<=9,
                "ring gate")
    results, histories, survivor_reference = {}, {}, None
    for arm,b in arms:
        state = replace_newcomers(snapshot, arm,b,seeds)
        require(state.positions==snapshot.positions and state.visited==snapshot.visited and
                state.masks[2:]==snapshot.masks[2:], "handoff invariant")
        for i in (0,1):
            require(state.masks[i]==handover(snapshot.masks,i,snapshot.positions[i],arm,b,seed=seeds[i]),
                    "packet mismatch")
        survivor, history, counts = [], [], []
        blocked, accepted = pre_blocked, pre_accepted
        packet0 = state.masks[:2]
        packet_metrics = []
        kindmask = (1<<1600)-1
        for i,p in enumerate(packet0):
            near = handover(snapshot.masks,i,snapshot.positions[i],"NEAR",b,seed=seeds[i])
            kind_rows=[]
            for kind in range(3):
                k = (p>>(1600*kind)) & kindmask
                shell=[0]*41
                while k:
                    bit=k & -k
                    shell[distance(snapshot.positions[i],bit.bit_length()-1)]+=1
                    k-=bit
                kind_rows.append(dict(count=sum(shell), distance=tuple(shell),
                                      true=(p & full & (kindmask<<(1600*kind))).bit_count(),
                                      near=(p & near & (kindmask<<(1600*kind))).bit_count()))
            packet_metrics.append(tuple(kind_rows))
        for t in range(80,160):
            prev = state
            state, attempts, fresh = silent_tick(prev, world.requirements, world.draws[8*t:8*t+8])
            require(len(attempts)==8, "post attempts")
            ledger = set(prev.visited)
            expected_fresh = []
            for i,z in enumerate(attempts):
                bad = world.requirements[z] not in (-1,i%2)
                blocked += bad
                accepted += not bad
                bit = 1 << (z + (1600*(1+i%2) if bad else 0))
                require(state.masks[i]==prev.masks[i]|bit, "post-handoff communication or missing fact")
                require(state.positions[i]==(prev.positions[i] if bad else z), "position gate")
                if not bad:
                    if z not in ledger:
                        expected_fresh.append((i,z))
                    ledger.add(z)
            require(state.visited==ledger and fresh==tuple(expected_fresh), "physical ledger gate")
            counts.append(sum(i<2 for i,z in fresh))
            survivor.append((attempts[2:],state.positions[2:],state.masks[2:]))
            if capture:
                history.append((state,attempts,fresh))
        if survivor_reference is None:
            survivor_reference = survivor
        require(survivor==survivor_reference, "survivor divergence")
        require(accepted+blocked==1280 and 0<=blocked<=1280 and len(state.visited)<=accepted, "attempt gate")
        after = state.visited-snapshot.visited
        pre_targets = len(world.targets & snapshot.visited)
        post_targets = len(world.targets & after)
        require(pre_targets+post_targets==len(world.targets & state.visited), "target partition")
        results[(arm,b)] = dict(cells=len(after), targets=post_targets,
                                pre_targets=pre_targets, final_targets=pre_targets+post_targets,
                                accepted=accepted, blocked=blocked, newcomer=tuple(counts),
                                packets=tuple(m.bit_count() for m in packet0),
                                packet_metrics=tuple(packet_metrics))
        if capture:
            histories[(arm,b)] = tuple(history)
    return results, tuple(prefix), histories


def run_registered(seeds, used, study, folder, *, per_stratum=256):
    """Future registered entry point; caller must publish frozen manifest first.

    Writes one file per map into folder. Started again, it goes on with the maps that are missing.
    """
    import handover_store as store
    validate_manifest(seeds,used,per_stratum)
    require(KNOWN_USED <= set(used), "the published list of used seeds must hold every known one")
    for s in seeds:
        if not store.exists(folder, s):
            arms = run_fixture(make_world(s), tuple(packet_seed(study,s,i) for i in (0,1)))[0]
            store.save(folder, s, study, arms)
    return store.load(folder, seeds, study)
