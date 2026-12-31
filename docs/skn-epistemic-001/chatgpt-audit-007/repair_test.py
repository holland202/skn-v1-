import run_dev as rd, skn_audit as au, skn_primary as sp
from fixtures import toy_tape
from unittest.mock import patch
import tempfile,pathlib
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'data'
 with patch.object(rd,'make_tape',lambda seed,cfg:toy_tape('seven',cfg)):
  r,h=rd.checked((0,'A3',None))
 assert r['audit_ok']
 sp.write_ledger(p,[r])
 b=p.read_bytes()
 assert not au.check_file(p,[(0,'A3',h)])
 assert au.check_file(p,[(1,'A0',h)])
 for i in range(256):
  p.write_bytes(b[:64]+bytes([i])+b[65:])
  assert bool(au.check_file(p,[(0,'A3',h)]))==(i!=32)
 assert au.check_file(p,[])
 try:rd.guard([])
 except SystemExit:pass
 else:raise AssertionError()
 for a in [-1.,1.1,float('nan'),float('inf')]:
  try:rd.settings(a)
  except ValueError:pass
  else:raise AssertionError()
 for a in [0.,1.,None]:rd.settings(a)
 print('PASS all 256 separator bytes, identity, empty plan, invalid and valid settings')
