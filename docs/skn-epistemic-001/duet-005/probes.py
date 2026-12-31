"""ChatGPT's targeted probes from skn-v1- PR 34 (FIND-01, 02, 04), rewritten for version 5 of the primary engine.  python probes.py ENGINE_FOLDER"""
import dataclasses, math, sys
sys.path.insert(0, sys.argv[1])
import skn_primary as sp, skn_tapes as st, test_engine as te
from fixtures import toy_tape
cfg = dataclasses.replace(st.REV1, horizon=80, epochs=tuple(range(20, 80, 10)))
tape = toy_tape("v2-strict-mode-probe", cfg)


class BadStep(sp.Engine):                        # the same internal bug as in the audit: every frame carries the previous step
    def offers(self, t, i, v, s):
        saved = sp.pack; sp.pack = lambda c, k: saved(dataclasses.replace(c, send_step=c.send_step - 1), k)
        try: return super().offers(t, i, v, s)
        finally: sp.pack = saved


same = lambda t, i, *frames: frames[0]
for mode, kw in (("no observer", {}), ("observer looks on", dict(observer=same)), ("DEV_CHANNEL that passes everything on", dict(mode="DEV_CHANNEL", channel=same)),
                 ("AUTH_CTRL, asked for by name", dict(mode="AUTH_CTRL", channel=same))):
    e = BadStep(tape, "A3", cfg, **kw)
    try: e.run(); print("FIND-01", mode, "| run ends, refused:", e.dropped)
    except sp.HarnessError as err:
        print("FIND-01", mode, "| stopped:", err, "| logged:", {k: v for k, v in e.failure.items() if k != "frame"})
        try: e.f_bar(); print("   a result is still given: WRONG")
        except sp.HarnessError as err: print("   asked for a result:", err)
try: sp.Engine(tape, "A3", cfg, channel=same); print("FIND-01 channel without a mode | accepted: WRONG")
except ValueError as err: print("FIND-01 channel without a mode | refused:", err)

e = sp.Engine(tape, "A3", cfg)
while e.t < 20: e.step()
state, full = e.state_dict(), sp.Engine(tape, "A3", cfg).run()
def ask(name, st_, cfg_=cfg):
    try: sp.Engine.resume(st_, tape, cfg_); print("FIND-04", name, "| accepted: WRONG")
    except ValueError as err: print("FIND-04", name, "| refused:", err)
ask("false trace hash", {**state, "trace_sha": "0" * 64}); ask("changed settings", state, dataclasses.replace(cfg, p_glitch=0))
ask("one endpoint sum raised by 1", {**state, "step_sums": [(float.fromhex(v) + (k == 10)).hex() for k, v in enumerate(state["step_sums"])]})
ask("byte count raised by one frame", {**state, "tx": state["tx"] + 46}); ask("one reading missing", {**state, "log": state["log"][1:]})
r = sp.Engine.resume(state, tape, cfg).run()
print("FIND-04 resumed run | full digest equal:", r.trace_digest() == full.trace_digest(), "| readings", r.queries(), "of", full.queries(), "| endpoint equal:", r.f_bar() == full.f_bar())


class ProductionPendingLeftOut(sp.Engine):
    def step(self): super().step(); self.step_sums[-1] -= math.fsum(self.land.value(a.x) for a in self.agents if a.pending)
t0 = st.make_tape(0)
print("FIND-02 endpoint moved by", ProductionPendingLeftOut(t0, "A3").run().f_bar() - sp.Engine(t0, "A3").run().f_bar(), "on development seed 0, arm A3 | which vectors see it: endpoint/check_endpoint.txt")
import json
tape = toy_tape("resume", te.SHORT); e = sp.Engine(tape, "A3", te.SHORT)
while e.t < 20: e.step()
state = json.loads(json.dumps(e.state_dict())); paths = te.leaves(state); taken = []
for path in paths:
    try: sp.Engine.resume(te.changed(state, path), tape, te.SHORT); taken.append(path)
    except ValueError: pass
print("FIND-04", len(paths), "values of a checkpoint edited one at a time, accepted:", len(taken))
