"""Independent, stdlib-only SKN-EPISTEMIC-001 Rev 1 development oracle.

Reads external immutable tape text; no RNG, confirmation mode, or primary code.
Proposed pins B1–B2, T1–T7, R1–R6 and errata are not governance amendments.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import hmac
import json
import math
import struct

M, T, N, K = 16, 200, 20, 6
ARMS = tuple(range(6))
MAX_STATE = 2**N - 1
THETA = 2.5 * math.sqrt(2.0) * 0.015
WIRE = struct.Struct(">IfHHBB")
PREFIX = b"SKN-EPISTEMIC-001|v2|"


@dataclass(frozen=True)
class Tape:
    seed: int
    master: int
    phi: dict
    shifts: dict
    glitch: dict
    noise: dict
    uniform: dict
    victims: dict
    fallback: dict
    flips: dict
    initial: tuple


def parse_tape(raw):
    groups = {}
    widths = {"seed": (0, 1), "master": (0, 1), "phi0": (1, 128),
              "shift": (2, 128), "u_glitch": (1, 16), "z_gauss": (1, 16),
              "u_unif": (1, 16), "victims": (1, 2), "fallback": (1, 16),
              "flips": (1, 16), "init": (0, 16)}
    float_names = {"phi0", "shift", "u_glitch", "z_gauss", "u_unif"}
    for line in raw.decode("ascii").splitlines():
        name, *tokens = line.split()
        key_len, width = widths[name]
        if len(tokens) != key_len + width:
            raise ValueError("bad tape row")
        key = tuple(map(int, tokens[:key_len]))
        if key_len == 1:
            key = key[0]
        values = tuple((float.fromhex if name in float_names else int)(v) for v in tokens[key_len:])
        bucket = groups.setdefault(name, {})
        if key in bucket:
            raise ValueError("duplicate tape row")
        bucket[key] = values
    seed, master = (groups[k][()][0] for k in ("seed", "master"))
    if not (0 <= seed < 20 and master == seed):
        raise ValueError("DEV_ONLY invalid master or seed")
    if set(groups["phi0"]) != set(range(N)):
        raise ValueError("missing landscape loci")
    for name in ("u_glitch", "z_gauss", "u_unif", "fallback", "flips"):
        if set(groups[name]) != set(range(1, T + 1)):
            raise ValueError("missing tape steps")
    if set(groups["victims"]) != set(range(20, 191, 10)):
        raise ValueError("wrong turnover schedule")
    shifts = {}
    for (step, locus), row in groups.get("shift", {}).items():
        if not 2 <= step <= T or not 0 <= locus < N:
            raise ValueError("shift coordinates")
        shifts.setdefault(step, {})[locus] = row
    if any(len(rows) != 6 for rows in shifts.values()):
        raise ValueError("wrong shift size")
    if any(tuple(sorted(set(row))) != row or row[0] < 0 or row[-1] >= M
           for row in groups["victims"].values()):
        raise ValueError("invalid victim slots")
    for name in ("phi0", "shift", "u_glitch", "u_unif"):
        if any(not 0 <= x < 1 for row in groups.get(name, {}).values() for x in row):
            raise ValueError("uniform outside range")
    if any(not math.isfinite(x) for row in groups["z_gauss"].values() for x in row):
        raise ValueError("nonfinite noise")
    initial = groups["init"][()]
    if any(not 0 <= x <= MAX_STATE for row in [initial, *groups["fallback"].values()] for x in row):
        raise ValueError("invalid state")
    if any(not 0 <= b < N for row in groups["flips"].values() for b in row):
        raise ValueError("invalid flip")
    return Tape(seed, master, groups["phi0"], shifts, groups["u_glitch"],
                groups["z_gauss"], groups["u_unif"], groups["victims"],
                groups["fallback"], groups["flips"], initial)


def neighbors(slot):
    return frozenset((slot + offset) % M for offset in (-2, -1, 1, 2))


def fitness(phi, x):
    # Rotating the 20-bit state makes its low 7 bits exactly the locus input.
    return math.fsum(phi[l][((x >> l) | (x << (N - l))) & 127]
                     for l in range(N)) / N


@dataclass(frozen=True)
class Agent:
    instance: int
    x: int
    value: float | None
    measured: int | None
    measurer: int | None
    stagnation: int = 0
    pending: bool = False


@dataclass(frozen=True)
class Packet:
    x: int
    value: float
    measured: int
    measurer: int
    sender: int


def key_for(master):
    return hashlib.sha256(b"SKN-EPISTEMIC-001|K_SWARM|" + master.to_bytes(16, "big")).digest()


def encode(agent, step, sender, key):
    payload = WIRE.pack(agent.x, agent.value, agent.measured, step, agent.measurer, sender)
    return payload + hmac.digest(key, PREFIX + payload, "sha256")


def decode(frame, step, receiver, key, seen):
    # No payload field is trusted until its MAC is verified.
    if len(frame) != 46:
        return None, "FRAME_LENGTH"
    payload, tag = frame[:14], frame[14:]
    if not hmac.compare_digest(tag, hmac.digest(key, PREFIX + payload, "sha256")):
        return None, "HMAC_INVALID"
    x, value, measured, sent, measurer, sender = WIRE.unpack(payload)
    if sent != step:
        return None, "REPLAY_STEP_MISMATCH"
    if sender not in neighbors(receiver):
        return None, "INVALID_NEIGHBOR_SENDER"
    if sender in seen:
        return None, "REPLAY_DUPLICATE_SENDER"
    if x > MAX_STATE:
        return None, "STATE_BITS_INVALID"
    if not math.isfinite(value) or not 0 <= value <= 1:
        return None, "VALUE_INVALID"
    if not 1 <= measured < step :
        return None, "MEASUREMENT_STEP_INVALID"
    if measurer > 254:
        return None, "MEASURER_INVALID"
    seen.add(sender)
    return Packet(x, value, measured, measurer, sender), "VALID"


def select(packets):
    return min(packets, key=lambda p: (-p.value, p.sender), default=None)


def fmt(v):
    return "-" if v is None else v.hex() if isinstance(v, float) else str(v)


def run(tape, arm):
    if arm not in ARMS:
        raise ValueError("invalid arm")
    phi = tape.phi.copy()
    key = key_for(tape.master)
    queries = set()
    tx = rx = 0
    frames = hashlib.sha256()
    lines = []
    means = []
    quadrants = [0] * 4
    refuses = checks = 0
    rejected_truth = []
    next_instance = M

    def measure(t, i, x):
        if (t, i) in queries:
            raise AssertionError("double query")
        queries.add((t, i))
        if tape.glitch[t][i] < 0.12:
            reading = tape.uniform[t][i]
        else:
            reading = fitness(phi, x) + 0.015 * tape.noise[t][i]
        return min(1.0, max(0.0, reading))

    def fresh(instance, x, t, i):
        return Agent(instance, x, measure(t, i, x), t, instance)

    def update(agent, t, i):
        if agent.pending or agent.stagnation == 25:
            return fresh(agent.instance, agent.x, t, i)
        proposal = agent.x ^ (1 << tape.flips[t][i])
        value = measure(t, i, proposal)
        if value > agent.value:
            return Agent(agent.instance, proposal, value, t, agent.instance)
        return replace(agent, stagnation=agent.stagnation + 1)

    agents = tuple(fresh(i, x, 1, i) for i, x in enumerate(tape.initial))
    for t in range(1, T + 1):
        if t > 1:
            phi.update(tape.shifts.get(t, {}))
            old = agents
            victims = tape.victims.get(t, ())
            current = list(old)
            for i in victims:  # sorted in the tape, snapshot never mutated
                instance = next_instance
                next_instance += 1
                if instance > 254:
                    raise AssertionError("instance overflow")
                packets = []
                seen = set()
                if arm != 0:
                    for sender in sorted(neighbors(i).difference(victims)):
                        if old[sender].pending:
                            continue
                        frame = encode(old[sender], t, sender, key)
                        tx += len(frame)
                        rx += len(frame)
                        frames.update(struct.pack(">HBB", t, sender, i) + frame)
                        packet, status = decode(frame, t, i, key, seen)
                        if status != "VALID":
                            raise AssertionError(f"intact frame rejected: {status}")
                        packets.append(packet)
                        if arm == 3:
                            is_old = t - packet.measured > 15
                            inaccurate = abs(packet.value - fitness(phi, packet.x)) > .04
                            quadrants[int(is_old) + 2 * int(inaccurate)] += 1
                # Accepted count refers to schema/MAC acceptance, before age filter.
                eligible = [p for p in packets if arm not in (2, 4) or t - p.measured <= 15]
                chosen = select(eligible)
                sender = None if chosen is None else chosen.sender
                x = tape.fallback[t][i]
                if chosen is None:
                    current[i] = fresh(instance, x, t, i)
                    decision = "BLANK" if arm == 0 else "EMPTY_POOL"
                elif arm in (1, 2):
                    current[i] = update(Agent(instance, chosen.x, chosen.value,
                                              chosen.measured, chosen.measurer), t, i)
                    decision = "ADOPT"
                else:
                    measured = fresh(instance, chosen.x, t, i)
                    if arm == 5:
                        current[i], decision = measured, "MEASURE"
                    else:
                        checks += 1
                        if abs(measured.value - chosen.value) <= THETA:
                            current[i], decision = measured, "ALLOW"
                        else:
                            refuses += 1
                            rejected_truth.append(fitness(phi, chosen.x))
                            current[i] = Agent(instance, x, None, None, None, pending=True)
                            decision = "REFUSE_RESIDUAL"
                lines.append(f"R {t} {i} {decision} {fmt(sender)} {len(packets)}\n")
            for i in range(M):
                if i not in victims:
                    current[i] = update(old[i], t, i)
            agents = tuple(current)
        for i, a in enumerate(agents):
            lines.append("S " + " ".join(map(fmt, (t, i, a.instance, a.x, a.value,
                         a.measured, a.measurer, a.stagnation, int(a.pending)))) + "\n")
        if t >= 21:
            means.append(math.fsum(fitness(phi, a.x) for a in agents) / M)
    if queries != {(t, i) for t in range(1, T + 1) for i in range(M)}:
        raise AssertionError("missing queries")
    trace = "".join(lines).encode("ascii")
    assert len(lines) == 3236 and len(means) == 180 and next_instance == 52
    summary = dict(seed=tape.seed, arm=arm, mean_fitness=math.fsum(means) / len(means),
                   queries=len(queries), tx_bytes=tx, rx_bytes=rx, checks=checks,
                   refuses=refuses, quadrants=quadrants, rejected_truth_sum=math.fsum(rejected_truth),
                   trace_sha256=hashlib.sha256(trace).hexdigest(), frame_sha256=frames.hexdigest())
    return trace, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tapes", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(range(20)))
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds) or any(not 0 <= s < 20 for s in args.seeds):
        parser.error("DEV_ONLY seeds 0..19, no duplicate")
    expected = {name: digest for digest, name in (line.split() for line in args.manifest.read_text().splitlines())}
    args.output.mkdir(parents=True, exist_ok=True)
    summaries = []
    for seed in args.seeds:
        name = f"dev-seed-{seed:02}"
        raw = gzip.decompress((args.tapes / (name + ".txt.gz")).read_bytes())
        if hashlib.sha256(raw).hexdigest() != expected[name]:
            raise ValueError(f"tape digest mismatch {name}")
        tape = parse_tape(raw)
        if tape.seed != seed:
            raise ValueError("tape ID mismatch")
        for arm in ARMS:
            trace, summary = run(tape, arm)
            (args.output / f"{name}-A{arm}.txt").write_bytes(trace)
            summaries.append(summary)
    (args.output / "summaries.json").write_text(json.dumps(summaries, indent=2) + "\n")
    with (args.output / "TRACE_SHA256.txt").open("w") as handle:
        for row in summaries:
            handle.write(f"{row['trace_sha256']}  dev-seed-{row['seed']:02}-A{row['arm']}.txt\n")
    print(f"{len(summaries)} DEV_ONLY episodes complete")


if __name__ == "__main__":
    main()
