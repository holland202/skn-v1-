"""SKN-EPISTEMIC-001 Revision 2: main engine. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. SELF-TESTED.

Agents see the landscape only through read(), once per slot and step. True values are used by score() alone, after the run.
"""
import hashlib
import math
import struct
from collections import namedtuple

from tapes2 import EPOCHS, K, M, N, T

SIGMA, THETA, W_STAG, BURN_IN = 0.015, 2.5 * 2.0 ** 0.5 * 0.015, 25, 20
ENVS = {"FAULTY": (0.03, False), "CHANGING": (0.0, True), "BOTH": (0.12, True),                       # wrong readings per reading, does the world change
        "RATE00": (0.0, False), "RATE01": (0.01, False), "RATE06": (0.06, False), "RATE12": (0.12, False)}
ARMS = ("B", "HA", "HV", "HC", "HT", "RA", "RV", "RC", "RT", "SV")
Agent = namedtuple("Agent", "inst x f t_meas stag look", defaults=(0, None))      # look: (place, claim) still to be visited on the next step
Offer = namedtuple("Offer", "sender x claim t_meas")
f32 = lambda v: struct.unpack(">f", struct.pack(">f", v))[0]
MASK = (1 << (K + 1)) - 1


class Run:
    def __init__(self, tape, env, arm):
        if arm not in ARMS: raise ValueError("ARM_UNKNOWN")
        self.tape, self.arm = tape, arm
        self.p_glitch, self.moving = ENVS[env]
        self.tables, self.cache = [list(r) for r in tape.phi0], {}
        self.trace, self.places, self.reads = [], [], 0

    # ---- the world
    def shift(self, t):
        if self.moving and t in self.tape.shifts:
            for l, row in self.tape.shifts[t]: self.tables[l] = list(row)
            self.cache = {}

    def value(self, x):
        v = self.cache.get(x)
        if v is None:
            y = x | x << N
            v = self.cache[x] = math.fsum(self.tables[l][y >> l & MASK] for l in range(N)) / N
        return v

    def read(self, t, i, x):
        self.reads += 1
        if self.tape.u_glitch[t - 1][i] < self.p_glitch: r = self.tape.u_unif[t - 1][i]
        else: r = self.value(x) + SIGMA * self.tape.z_gauss[t - 1][i]
        return min(max(r, 0.0), 1.0)

    # ---- the rules
    def climb(self, t, i, a):
        x = a.x ^ 1 << self.tape.flips[t - 1][i]
        r = self.read(t, i, x)
        return Agent(a.inst, x, r, t) if r > a.f else a._replace(stag=a.stag + 1)

    def two_choices(self, t, i, offers):
        """First and second choice. offers are in ascending order of the sender."""
        if self.arm[0] == "R":
            rest = list(offers)
            first = rest.pop(int(self.tape.pick1[t - 1][i] * len(rest)))
            return first, rest[int(self.tape.pick2[t - 1][i] * len(rest))]
        order = sorted(offers, key=lambda o: (-o.claim, o.sender))
        return (order[1], order[0]) if self.arm[0] == "S" else (order[0], order[1])

    def newcomer(self, t, i, inst, snap, victims):
        if self.arm == "B":
            x = self.tape.fallback[t - 1][i]
            self.trace.append(f"R {t} {i} BLANK - -")
            return Agent(inst, x, self.read(t, i, x), t)
        offers = [Offer(j, snap[j].x, f32(snap[j].f), snap[j].t_meas) for j in sorted((i + d) % M for d in (-2, -1, 1, 2)) if j not in victims]
        one, two = self.two_choices(t, i, offers)
        use = self.arm[1]
        if use == "A":
            say, a = "ADOPT", self.climb(t, i, Agent(inst, one.x, one.claim, one.t_meas))
        else:
            r = self.read(t, i, one.x)
            a = Agent(inst, one.x, r, t)
            if use == "V": say = "VISIT"
            elif use == "T": say, a = "TWO", a._replace(look=(two.x, two.claim))
            elif abs(r - one.claim) <= THETA: say = "MATCH"
            else: say, a = "MISMATCH", a._replace(look=(two.x, two.claim))
        self.trace.append(f"R {t} {i} {say} {one.sender} {two.sender}")
        return a

    def second_look(self, t, i, a):
        x, claim = a.look
        r = self.read(t, i, x)
        if self.arm[1] == "C" and abs(r - claim) <= THETA: say, go = "CONFIRMED", True
        elif r > a.f: say, go = "BETTER", True
        else: say, go = "STAYED", False
        self.trace.append(f"L {t} {i} {say}")
        return Agent(a.inst, x, r, t) if go else a._replace(look=None)

    def survivor(self, t, i, a):
        if a.look is not None: return self.second_look(t, i, a)
        if a.stag == W_STAG: return Agent(a.inst, a.x, self.read(t, i, a.x), t)
        return self.climb(t, i, a)

    def run(self, measure=True):
        """measure=False: no true value is worked out, for counting how often each rule applies without seeing a result."""
        agents, fresh = [Agent(i, x, self.read(1, i, x), 1) for i, x in enumerate(self.tape.init)], M
        self.finish(1, agents, measure)
        for t in range(2, T + 1):
            self.shift(t)
            snap, victims = tuple(agents), self.tape.victims.get(t, ())
            new = {i: self.newcomer(t, i, fresh + n, snap, victims) for n, i in enumerate(victims)}
            fresh += len(victims)
            agents = [new[i] if i in new else self.survivor(t, i, snap[i]) for i in range(M)]
            self.finish(t, agents, measure)
        if self.reads != T * M: raise RuntimeError("READS")
        return self

    def finish(self, t, agents, measure):
        for i, a in enumerate(agents):
            look = "-" if a.look is None else f"{a.look[0]}:{a.look[1].hex()}"
            self.trace.append(f"S {t} {i} {a.inst} {a.x} {float(a.f).hex()} {a.t_meas} {a.stag} {look}")
        if measure: self.places.append([self.value(a.x) for a in agents])

    # ---- results
    def digest(self):
        return hashlib.sha256("".join(line + "\n" for line in self.trace).encode()).hexdigest()

    def newcomer_mean(self):
        """Main endpoint: true value of the newcomers' places during their first ten steps, arrival included. 18 x 2 x 10 values."""
        v = [self.places[s - 1][i] for t in EPOCHS for i in self.tape.victims[t] for s in range(t, t + 10)]
        return math.fsum(v) / len(v)

    def team_mean(self):
        v = [w for row in self.places[BURN_IN:] for w in row]
        return math.fsum(v) / len(v)
