"""Development only. Run with duet-006/primary-engine on PYTHONPATH."""
import run_dev as rd, skn_primary as sp
from fixtures import toy_tape
from unittest.mock import patch
from copy import deepcopy
Base=sp.Engine
class SecondRead(Base):
    def f_bar(self):
        result=super().f_bar()
        self.reads=getattr(self,'reads',0)+1
        return result if self.reads==1 else result+0.01
class WrongDigest(Base):
    def trace_digest(self): return '0'*64
class WrongConfig(Base):
    def state_dict(self):
        s=deepcopy(super().state_dict())
        s['config']['burn_in']=19
        return s
class WrongEndpoint(Base):
    def f_bar(self): return super().f_bar()+0.01
def run(cls):
    with patch.object(rd,'make_tape',lambda seed,cfg:toy_tape('audit6',cfg)),patch.object(sp,'Engine',cls):
        return rd.one((0,'A3',None))
base=run(Base)
assert base['audit_ok']
for cls in (Base,WrongEndpoint,SecondRead,WrongDigest,WrongConfig):
    row=run(cls)
    print(cls.__name__, 'audit_ok',row['audit_ok'],'mean delta',row['f_bar']-base['f_bar'],'trace matches',row['trace']==base['trace'])
t=toy_tape('audit6',rd.REV1)
e=Base(t,'A3').run()
s=e.state_dict()
record=rd.skn_audit.expected_trace(t,'A3',rd.REV1)[1]['record']
for key,value in [('mode','AUTH_CTRL'),('version',-1),('config',{}),('extra',1),('tx',-1)]:
    edited=dict(s,**{key:value})
    print(key,'wrong_fields',rd.skn_audit.wrong_fields(edited,record))
