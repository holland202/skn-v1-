"""Does run7.sh refuse the real run until everything is in place, and run it once it is?
Works in throwaway copies in which the registered range is replaced by 64 development seeds, so no registered seed is drawn.
Usage: python3 test_run7.py      (about half a minute)"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); FIRST, COUNT = 72500000, 64

def put(path, text): open(path, 'w').write(text)
def sh(folder, *argv):
    p = subprocess.run(argv, cwd=folder, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def git(folder, *argv):
    code, text = sh(folder, 'git', '-c', 'user.name=test', '-c', 'user.email=test@example.invalid', *argv); assert code == 0, text; return text.strip()
def swap(path, pattern, new, times):
    text = open(path).read(); text, n = re.subn(pattern, new, text); assert n == times, (path, pattern, n); open(path, 'w').write(text)
def pin(folder):
    names = [l.split()[1] for l in open(os.path.join(folder, 'SHA256SUMS'))]
    open(os.path.join(folder, 'SHA256SUMS'), 'w').write(''.join('%s  %s\n' % (hashlib.sha256(open(os.path.join(folder, n), 'rb').read()).hexdigest(), n) for n in names))
def line(folder, day='2000-01-01'): return 'SKN-DIVERSITY-007 %s approved by Chad Holland on %s\n' % (hashlib.sha256(open(os.path.join(folder, 'SHA256SUMS'), 'rb').read()).hexdigest(), day)

def copy(root):
    """A repository whose 'registered' seeds are development seeds, approved, committed and on main."""
    f = os.path.join(root, 'study'); shutil.copytree(HERE, f, ignore=shutil.ignore_patterns('rehearsal', 'registered', '__pycache__', 'APPROVAL'))
    swap(os.path.join(f, 'search7.cpp'), r'REGISTERED_FIRST = \d+, REGISTERED_COUNT = \d+', 'REGISTERED_FIRST = %d, REGISTERED_COUNT = %d' % (FIRST, COUNT), 1)
    swap(os.path.join(f, 'score7.py'), r'(?m)^REGISTERED = range\(\d+, \d+\)', 'REGISTERED = range(%d, %d)' % (FIRST, FIRST + COUNT), 1)
    swap(os.path.join(f, 'run7.sh'), r'first=\d+; count=\d+; flag=--registered', 'first=%d; count=%d; flag=--registered' % (FIRST, COUNT), 1)
    if not os.path.exists(f + '/second7.py'): put(f + '/second7.py', '# stands for the second scorer, which is not written yet\n'); put(f + '/SHA256SUMS', open(f + '/SHA256SUMS').read() + '%s  second7.py\n' % ('0' * 64))
    pin(f); open(os.path.join(f, 'APPROVAL'), 'w').write(line(f)); git(root, 'init', '-q'); commit(root); return f
def commit(root, main=True):
    git(root, 'add', '-A'); git(root, 'commit', '-q', '--allow-empty', '-m', 'x')
    if main: git(root, 'update-ref', 'refs/remotes/origin/main', 'HEAD')

def unpin(f): put(f + '/SHA256SUMS', ''.join(l for l in open(f + '/SHA256SUMS').readlines() if 'second7.py' not in l)); put(f + '/APPROVAL', line(f))
CASES = {  # name: (what is done to a correct copy, what the refusal has to say)
 'no approval': (lambda r, f: (os.remove(f + '/APPROVAL'), commit(r)), 'no file APPROVAL'),
 'an empty approval': (lambda r, f: (put(f + '/APPROVAL', ''), commit(r)), 'not one line'),
 'approval of another plan': (lambda r, f: (put(f + '/APPROVAL', line(f).replace(line(f).split()[1], '0' * 64)), commit(r)), 'not one line'),
 'approval by somebody else': (lambda r, f: (put(f + '/APPROVAL', line(f).replace('Chad Holland', 'Claude Duet')), commit(r)), 'not one line'),
 'approval without a day': (lambda r, f: (put(f + '/APPROVAL', line(f, 'some day')), commit(r)), 'not one line'),
 'approval with a second line': (lambda r, f: (put(f + '/APPROVAL', line(f) + 'not before the review\n'), commit(r)), 'not one line'),
 'approval not committed': (lambda r, f: (os.remove(f + '/APPROVAL'), commit(r), put(f + '/APPROVAL', line(f))), 'not a clean checkout'),
 'approval hidden from git': (lambda r, f: (os.remove(f + '/APPROVAL'), put(f + '/.gitignore', 'APPROVAL\n'), commit(r), put(f + '/APPROVAL', line(f))), 'not a clean checkout'),
 'plan changed after the approval': (lambda r, f: (put(f + '/REGISTRATION.md', open(f + '/REGISTRATION.md').read() + 'x'), commit(r)), 'not the one in SHA256SUMS'),
 'plan changed and pinned again': (lambda r, f: (put(f + '/REGISTRATION.md', open(f + '/REGISTRATION.md').read() + 'x'), pin(f), commit(r)), 'not one line'),
 'no second scorer in the plan': (lambda r, f: (unpin(f), commit(r)), 'no second scorer'),
 'a stray file': (lambda r, f: put(f + '/stray', 'x'), 'not a clean checkout'),
 'not on main': (lambda r, f: commit(r, main=False), 'is not on main'),
 'another commit named': (lambda r, f: (commit(r), None), 'not a clean checkout', 'HEAD~1'),
 'no commit named': (lambda r, f: None, 'name the commit', None),
 'a commit that does not exist': (lambda r, f: None, 'no commit', 'f' * 40),
}
def refused(name):
    change, text, *named = CASES[name]
    with tempfile.TemporaryDirectory() as r:
        f = copy(r); change(r, f); argv = ['sh', 'run7.sh', 'registered'] + ([] if named == [None] else named or [git(r, 'rev-parse', 'HEAD')]); code, out = sh(f, *argv)
        ok = code == 4 and 'refused: ' in out and text in out and not os.path.exists(f + '/registered') and 'hand checks' not in out
        return ('ok      ' if ok else 'FAILED  ') + 'refused: ' + name + ('' if ok else ' -> %d %s' % (code, out[-200:])), ok
def allowed():
    with tempfile.TemporaryDirectory() as r:
        f = copy(r); head = git(r, 'rev-parse', 'HEAD'); code, out = sh(f, 'sh', 'run7.sh', 'registered', head); rows = open(f + '/registered/rows.sha256').read().strip() if os.path.exists(f + '/registered/rows.sha256') else ''
        ok = code == 0 and 'SKN-DIVERSITY-007, %d seeds, %d rows' % (COUNT, COUNT * 195) in out and 'DEVELOPMENT' not in out and len(rows) == 64 and rows in out and head in open(f + '/registered/machine.txt').read() and sh(f + '/registered', 'sha256sum', '-c', 'SHA256SUMS')[0] == 0
        again, text = sh(f, 'sh', 'run7.sh', 'registered', head); stop = again == 4 and not text.startswith('SKN')
        shutil.rmtree(f + '/registered'); code2, _ = sh(f, 'sh', 'run7.sh', 'registered', head); same = code2 == 0 and open(f + '/registered/rows.sha256').read().strip() == rows
        return [(('ok      ' if x else 'FAILED  ') + t, x) for x, t in ((ok, 'an approved plan runs, all 195 rows of 64 maps, and is scored'), (stop, 'a second run on top of the first is refused'), (same, 'a repeat from a clean checkout gives the same rows'))]
if __name__ == '__main__':
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool: a = pool.submit(allowed); results = list(pool.map(refused, CASES)) + a.result()
    print('\n'.join(t for t, _ in results)); print('%d of %d tests passed' % (sum(ok for _, ok in results), len(results))); sys.exit(not all(ok for _, ok in results))
