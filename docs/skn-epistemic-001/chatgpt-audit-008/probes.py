"""Invented records only. No engine invocation, pulse or seed generation."""
import tempfile, json, sys, io, contextlib
from pathlib import Path
from unittest.mock import patch
import final,report
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    def write(k, rows):
        (root/f'worlds_{k:04d}.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
    write(0,[dict(world=0,seed=8)])
    try:report.load(root,2,1)
    except SystemExit:print('missing chunk refused')
    write(1,[dict(world=1,seed=8)])
    rows,_=report.load(root,2,1)
    print('duplicate seeds and no tape accepted',len(rows)==2)
    write(0,rows)
    write(1,[])
    print('empty last chunk accepted',len(report.load(root,2,1)[0])==2)
    a,b=rows
    a['RATE00 HV']=['bad','0x1p-2','0x0p0']
    b['RATE00 RV']=['bad','0x1p-3','0x0p0']
    print('cross-world pairing',len(report.difference(rows,'RATE00','HV','RV','FIRST'))==1)
    # Isolate validation with all execution paths replaced. Sentinel stops at pulse.
    (root/'LOCK.json').write_text(json.dumps({'files':{'extra':''}}))
    (root/'extra').write_bytes(b'')
    (root/'LOCK.json').write_text(json.dumps({'files':{'extra':final.sha(root/'extra')}}))
    with patch.object(final,'HERE',root),patch.object(sys,'argv',['final','--pulse','unused','--out','unused']),patch.object(final,'pulse',side_effect=RuntimeError('sentinel')),patch.object(final,'seeds',side_effect=AssertionError):
        for status in ('**Status: PROPOSED**','**Status: PROPOSED**\n**Status: APPROVED by Chad Holland on 0000-99-99**'):
            (root/'PLAN-REV2.md').write_text(status)
            try:final.main()
            except SystemExit:print('plan stopped before pulse')
            except RuntimeError as e:print('incomplete lock and contradictory status reached pulse',str(e)=='sentinel')
    buf=io.StringIO()
    with patch.object(report,'load',return_value=(rows,'synthetic')),patch.object(report,'primary',return_value={}),patch.object(report,'controls',return_value=[('dummy',None,False)]),patch.object(sys,'argv',['report','--in','unused']),contextlib.redirect_stdout(buf):
        try:report.main()
        except TypeError:failure=True
        else:failure=False
    print('empty control interval crashes',failure,'primary header already emitted','PRIMARY' in buf.getvalue())
