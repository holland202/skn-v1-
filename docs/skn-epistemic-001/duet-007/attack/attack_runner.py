"""Faults against run_dev.one and the ledger. usage: PYTHONPATH=<engine folder> python attack_runner.py
Each fault changes the run or its record in one place. Printed: what the row says about itself, and what really differs from the sound row.
A line "audit_ok True" with a list of changed columns is a wrong result that calls itself checked. Constructed inputs only, no study seed.
"""
import copy, dataclasses, hashlib, json, os, sys, tempfile
from unittest.mock import patch
import run_dev as rd, skn_audit, skn_primary as sp, skn_tapes
from fixtures import toy_tape

Base = sp.Engine
REV1 = rd.REV1


class Later(Base):
    """The stored records are right while the run is being checked and change afterwards."""
    looked = False

    def state_dict(self):
        out = super().state_dict()
        if self.t == self.cfg.horizon and not self.looked:
            self.looked = True
            self.spoil()
        return out


class SecondMean(Base):
    """ChatGPT's fault: right on the first look, 0.010 too high from the second look on."""
    def f_bar(self):
        self.looks = getattr(self, "looks", 0) + 1
        return super().f_bar() + 0.01 * (self.looks > 1)


class EventsDecision(Later):
    def spoil(self): self.events = [dict(ev, decision="ALLOW" if ev["decision"] == "REFUSE_RESIDUAL" else ev["decision"]) for ev in self.events]


class EventsTruth(Later):
    def spoil(self): self.events = [dict(ev, best_true=None if ev["best_true"] is None else ev["best_true"] + 0.1) for ev in self.events]


class EventsClaim(Later):
    def spoil(self): self.events = [dict(ev, best=None if ev["best"] is None else dataclasses.replace(ev["best"], f_hat=ev["best_true"])) for ev in self.events]


class EventsOffersAge(Later):
    def spoil(self): self.events = [dict(ev, offers=[dataclasses.replace(c, t_meas=1) for c in ev["offers"]]) for ev in self.events]


class EventsDropped(Later):
    def spoil(self): self.events = self.events[::2]


class EventsOrigin(Later):
    def spoil(self): self.events = [dict(ev, best=None if ev["best"] is None else dataclasses.replace(ev["best"], orig=0)) for ev in self.events]


class Bytes(Base):
    """tx_bytes is right while the run is counted and checked, and wrong from the second look after that."""
    @property
    def tx_bytes(self):
        if self.t == self.cfg.horizon and getattr(self, "stored", False):
            self.n = getattr(self, "n", 0) + 1
            return self._tx if self.n < 2 else self._tx + 46
        return self._tx
    @tx_bytes.setter
    def tx_bytes(self, v): self._tx = v
    def state_dict(self):
        out = super().state_dict(); self.stored = self.t == self.cfg.horizon
        return out


class StepSums(Later):
    def spoil(self): self.step_sums = self.step_sums[::-1]


class SettingsText(Base):
    """config_dict leaves the burn-in out; engine and checker both call it."""


def short_config(cfg):
    return {k: v for k, v in GOOD_CONFIG(cfg).items() if k != "burn_in"}


GOOD_CONFIG = sp.config_dict


def row(engine=Base, cfg=REV1, label="attack7", arm="A3", config=GOOD_CONFIG):
    with patch.object(rd, "make_tape", lambda seed, c: toy_tape(label, REV1)), patch.object(sp, "Engine", engine), patch.object(rd, "REV1", cfg), patch.object(sp, "config_dict", config):
        try:
            return rd.one((0, arm, None))
        except Exception as err:                 # a loud stop is a catch: no row comes out
            return dict(audit_ok=False, crashed=f"{type(err).__name__} {err}")


def text(v): return json.dumps(v, sort_keys=True)


def report(name, good, bad):
    if "crashed" in bad:
        print(f"caught      {name:<34} stopped with {bad['crashed']}"); return False
    changed = sorted(k for k in set(good) | set(bad) if text(good.get(k)) != text(bad.get(k)) and k != "audit_ok")
    through = bool(bad.get("audit_ok")) and bool(changed)
    print(f"{'GOT THROUGH' if through else 'no change  ' if not changed else 'caught     '} {name:<34} audit_ok {bad.get('audit_ok')}  changed: {' '.join(changed) or '-'}")
    return through


class Serial:
    """The pool, one job after another, on constructed inputs."""
    def __call__(self, *a, **k): return self
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def map(self, f, jobs, chunksize=1): return [f(j) for j in jobs]


def ledger(name, fault, engine=Base):
    """A fault on the way into the file. Six arms on one constructed tape, through main(). Does the program end with an error?"""
    path = os.path.join(tempfile.mkdtemp(), "x.jsonl"); real, kept = sp.write_ledger, []
    def write(p, rows): kept.extend(copy.deepcopy(rows)); fault(real, p, rows)
    with patch.object(rd, "Pool", Serial()), patch.object(rd, "make_tape", lambda seed, c: toy_tape("attack7", REV1)), patch.object(sp, "Engine", engine), \
            patch.object(sp, "write_ledger", write), patch.object(sys, "argv", ["run_dev.py", "--seeds", "0", "--out", path]), patch.object(sys, "stdout", open(os.devnull, "w")):
        code = rd.main()
    clean = b"".join(hashlib.sha256(b).hexdigest().encode() + b" " + b + b"\n" for b in (json.dumps(r, sort_keys=True, separators=(",", ":")).encode() for r in kept))
    changed = open(path, "rb").read() != clean
    print(f"{'GOT THROUGH' if changed and code == 0 else 'caught     ' if changed else 'no change  '} {name:<34} exit {code}")
    if name == "sound writer" and (changed or code): sys.exit("the sound program fails")
    return changed and code == 0


def main():
    good = row()
    assert good["audit_ok"] is True
    n = []
    for cls in (SecondMean, EventsDecision, EventsTruth, EventsClaim, EventsOffersAge, EventsDropped, EventsOrigin, Bytes, StepSums):
        n.append(report(cls.__name__, good, row(cls)))
    n.append(report("burn-in 19 in the settings", good, row(cfg=dataclasses.replace(REV1, burn_in=19))))
    n.append(report("glitch rate 0.10 in the settings", good, row(cfg=dataclasses.replace(REV1, p_glitch=0.10))))
    n.append(report("limit 0.03 in the settings", good, row(cfg=dataclasses.replace(REV1, theta_res=0.03))))
    bad = row(config=short_config)
    print(f"{'GOT THROUGH' if bad['audit_ok'] else 'caught     '} {'config_dict without the burn-in':<34} audit_ok {bad['audit_ok']}  (the record of the settings is incomplete)")
    n.append(bad["audit_ok"])
    if hasattr(rd, "make_row"):                  # version 7: faults in the program that makes the row
        made = rd.make_row
        for name, change in (("row maker adds 0.010", lambda r: dict(r, f_bar=r["f_bar"] + 0.01)), ("row maker swaps two quadrants", lambda r: dict(r, quadrants=[r["quadrants"][k] for k in (0, 2, 1, 3)])),
                             ("row maker loses a column", lambda r: {k: v for k, v in r.items() if k != "chosen"}), ("row maker adds a column", lambda r: dict(r, note="fine"))):
            with patch.object(rd, "make_row", lambda *a: change(made(*a))): n.append(report(name, good, row()))
    again = lambda change: lambda real, p, r: real(p, change(copy.deepcopy(r)))
    ledger("sound writer", again(lambda r: r))
    n.append(ledger("writer adds 0.010 to every mean", again(lambda r: [dict(x, f_bar=x["f_bar"] + 0.01) for x in r])))
    n.append(ledger("writer changes one mean by 1e-15", again(lambda r: [dict(x, f_bar=x["f_bar"] + 1e-15 * (k == 3)) for k, x in enumerate(r)])))
    n.append(ledger("writer leaves the last row out", again(lambda r: r[:-1])))
    n.append(ledger("writer swaps two rows", again(lambda r: [r[1], r[0]] + r[2:])))
    n.append(ledger("writer writes a row twice", again(lambda r: r + r[-1:])))
    n.append(ledger("writer rounds to six digits", again(lambda r: [json.loads(json.dumps(x), parse_float=lambda s: round(float(s), 6)) for x in r])))
    n.append(ledger("writer gives A3 the name A5", again(lambda r: [dict(x, arm={"A3": "A5", "A5": "A3"}.get(x["arm"], x["arm"])) for x in r])))
    print(f"{sum(map(bool, n))} of {len(n)} faults got through")
    return sum(map(bool, n))


if __name__ == "__main__":
    sys.exit(min(1, main()))
