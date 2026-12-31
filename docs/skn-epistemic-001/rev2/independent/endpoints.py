"""Revision 2 section 7. Read only public trace fields and the input tape."""
import hashlib
import math

if __package__:
    from .reference import trace
else:
    from reference import trace


def results(tape, world, arm):
    digest = hashlib.sha256()
    landscape = list(tape.phi0)
    arrivals = {}
    first, team = [], []
    for line in trace(tape, world, arm):
        digest.update(line.encode("utf-8"))
        kind, step, slot, *fields = line.split()
        t = int(step)
        if kind == "R":
            arrivals[slot] = t
        if kind != "S":
            continue
        if slot == "0" and world in ("CHANGING", "BOTH"):
            for locus, row in tape.shifts.get(t, ()):
                landscape[locus] = row
        if t < 20:
            continue
        x = int(fields[1])
        # Rotate the 20-bit word so each successive locus starts at bit 0.
        entries = []
        for row in landscape:
            entries.append(row[x & 127])
            x = (x >> 1) | ((x & 1) << 19)
        value = math.fsum(entries) / 20
        if t >= 21:
            team.append(value)
        if slot in arrivals and t - arrivals[slot] < 10:
            first.append(value)
    if (len(first), len(team)) != (360, 2880):
        raise ValueError("Incomplete endpoint windows")
    return digest.hexdigest(), math.fsum(first) / 360, math.fsum(team) / 2880
