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
 for label,raw in [('intact',b),('tab',b[:64]+b'\t'+b[65:]),('comma',b[:64]+b','+b[65:]),('newline',b[:64]+b'\n'+b[65:]),('tail',b[:-1])]:
  p.write_bytes(raw)
  print(label,au.check_file(p,[(0,'A3',h)]),end=' ')
  try: print('reader',sp.read_ledger(p)==[r])
  except Exception as err: print('reader rejected',type(err).__name__)
 p.write_bytes(b)
 print('wrong expected identity same digest',au.check_file(p,[(1,'A0',h)]))
 print('empty plan and empty ledger',end=' ')
 p.write_bytes(b'')
 rd.guard([])
 print(au.check_file(p,[]))
 with patch.object(rd,'make_tape',lambda seed,cfg:toy_tape('seven',cfg)):
  for rate in [-1.,1.1]:
   print('glitch',rate,rd.checked((0,'A3',rate))[0]['audit_ok'])
