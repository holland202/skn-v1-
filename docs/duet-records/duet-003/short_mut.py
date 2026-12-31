import subprocess, sys, tempfile, re
from pathlib import Path
EX = Path(sys.argv[1]); src = open('mutants.py').read(); ns = {}
exec(src[src.index('M = ['):src.index(']\ndef one') + 1], ns); S = (EX / 'handover_phase.py').read_text(); got = []
for name, a, b in [('unchanged', 'x', 'x')] + ns['M']:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'handover_phase.py').write_text(S.replace(a, b)); (d / 'test_short.py').write_text(open('short_test.py').read())
        for f in ('handover.py', 'search.py'): (d / f).write_text((EX / f).read_text())
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_short'], cwd=d, capture_output=True, text=True)
    got.append((name.split()[0], r.returncode))
print('short test: unchanged code exit', got[0][1], '; catches', [n for n, c in got if c])
