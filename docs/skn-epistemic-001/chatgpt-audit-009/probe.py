"""Run with PYTHONPATH pointing at rev2. Only invented rows and in-memory substitutes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json,zlib
import gate, final, replicate, release, report

try: gate.approval()
except ValueError as exc: print("Gate control:",exc)
else: raise AssertionError("Requires an unapproved checkout")

class Pool:
    def __init__(self,*args): pass
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def map(self,fn,items,**kw): return map(fn,items)

head=dict(signature='fixture',randomness='fixture')
wanted=list(enumerate([7,8,9]))
name='worlds_0000.sealed'
rows=[dict(world=j,seed=s,tape='a'*64) for j,s in wanted]
for r in rows:
    for env in final.envs(r['world']):
        for arm in final.e.ARMS:
            r[env+' '+arm]=['b'*64,0.25.hex(),0.5.hex()]
packed=final.seal(head,rows)
assert final.unseal(packed+b'extra',head,wanted)==rows
print('final accepts trailing packed bytes')
try: final.unseal(packed[:-3],head,wanted)
except ValueError: print('truncation refused')
else: raise AssertionError

with TemporaryDirectory() as d, patch.object(final,'panel',return_value=head), patch.object(final,'seeds',return_value=[7,8,9]), patch.object(final,'chunks',return_value=[(name,wanted)]), patch.object(replicate,'FIRST_WORLDS',1), patch.object(release,'ProcessPoolExecutor',Pool), patch.object(release,'tape',return_value='a'*64), patch.object(final,'job',side_effect=lambda pair:rows[pair[0]]):
    path=Path(d)/name
    path.write_bytes(packed)
    replica=Path(d)/'independent.sealed'
    replica.write_bytes(b'partial')
    try: replicate.main(['--signature','fixture','--stage',d])
    except SystemExit as exc: print('replicate with torn file:',exc)
    else: raise AssertionError
    replica.write_bytes(final.seal(replicate.head(head),rows[:1]))
    assert release.open_all('fixture',d)[1]==rows
    j=release.again('fixture',name,wanted)[0]
    for target in [j, next(i for i in (1,2) if i!=j)]:
        changed=json.loads(json.dumps(rows))
        changed[target]['FAULTY HA'][1]=0.75.hex()
        path.write_bytes(final.seal(head,changed))
        try: release.open_all('fixture',d)
        except ValueError: assert target==j; print('sampled alteration refused')
        else: assert target!=j; print('unsampled resealed alteration accepted')
    fake=Path(d)/'invented'
    changed[0]['tape']=None
    fake.write_bytes(zlib.decompress(final.seal(head,changed)))
    assert report.load(fake)[1]==changed
    print('report accepts self-consistent unissued file with null tape')

# No approval file. Emulate local history and byte reads only.
import hashlib
def local(*cmd):
    blob=hashlib.sha1(b'blob 1\0x').hexdigest()
    return {'remote':b'https://github.com/holland202/skn-v1-',
            'rev-parse':b'false','log':b'1'*40+b' 1\n',
            'ls-tree':''.join(f'100644 blob {blob}\t{k}\n' for k in (*gate.FILES,'APPROVAL.json')).encode(),
            'cat-file':b'x'}[cmd[0]]
with patch.object(gate,'git',side_effect=local),patch.object(Path,'read_bytes',return_value=b'x'):
    assert gate.lock()[1]==1
    print('lock alone trusts local history and pre-plan commit time')
with TemporaryDirectory() as d, patch.object(final,'panel',return_value=head), patch.object(final,'chunks',return_value=[('first',wanted[:1]),('last',wanted[1:])]), patch.object(final,'ProcessPoolExecutor',Pool), patch.object(final,'job',side_effect=RuntimeError('work started')):
    (Path(d)/'last').write_bytes(b'broken')
    try: final.main(['--stage',d,'--signature','fixture'])
    except RuntimeError as exc:
        assert str(exc)=='work started'
        print('resume starts new work before checking damaged later file')
    else: raise AssertionError
