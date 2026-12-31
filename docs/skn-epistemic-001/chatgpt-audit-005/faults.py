"""Independent development probes. Use PYTHONPATH pointing to duet-005/primary-engine."""
from test_engine import Engine, SHORT, scan, toy_tape
import math
class SwapRows(Engine):
    def step(self):
        super().step()
        if self.t==self.cfg.horizon:
            self.step_sums[21:]=self.step_sums[21:][::-1]
class MissingLast(Engine):
    def f_bar(self):
        return math.fsum(self.step_sums[self.cfg.burn_in:-1])/((self.cfg.horizon-self.cfg.burn_in-1)*self.cfg.m)
class DiagnosticLoss(Engine):
    def record(self,*args):
        super().record(*args)
        self.events[-1]['offers']=[]
def fresh():
    return toy_tape('triad5 independent',SHORT)
base=Engine(fresh(),'A3',SHORT).run()
for cls in (Engine,SwapRows,MissingLast,DiagnosticLoss):
    e=cls(fresh(),'A3',SHORT).run()
    print(cls.__name__, sorted(scan(cls,1)), 'row errors',sum(x!=y for x,y in zip(e.step_sums,base.step_sums)), 'event errors',sum(x!=y for x,y in zip(e.events,base.events)), 'delta',e.f_bar()-base.f_bar())
t=fresh()
e=Engine(t,'A3',SHORT)
for i in range(20): e.step()
s=e.state_dict()
assert Engine.resume(s,t,SHORT).run().trace_digest()==base.trace_digest()
for row in t.flips[20:]:
    for i in range(len(row)): row[i]=(row[i]+1)%20
print('cached digest matches',t.digest()==s['tape'])
try:
    r=Engine.resume(s,t,SHORT).run()
    print('edited suffix accepted','trace equal',r.trace_digest()==base.trace_digest(),'delta',r.f_bar()-base.f_bar())
except ValueError as exc: print('rejected',exc)
t._digest=''
print('fresh digest matches',t.digest()==s['tape'])
try: Engine.resume(s,t,SHORT); print('fresh check missed edit')
except ValueError as exc: print('fresh check rejected',exc)
