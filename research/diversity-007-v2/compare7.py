"""Do score7.py and a second scorer, written by somebody else from the text of REGISTRATION.md, give the same answers?
Usage: python3 compare7.py SECOND.py                                   68 made-up studies, every broken file of test_score7.py and 8 more
       python3 compare7.py SECOND.py --development FIRST COUNT FILE...   rows of used maps
       python3 compare7.py SECOND.py --registered FILE...               the rows of the real run
       python3 compare7.py --self-test                                does this comparison notice a wrong second scorer?
SECOND.py is called as  python3 SECOND.py FIRST COUNT FILE...  and prints 'ANSWER CODE', then one line for each of the 26 comparisons:
name, mean, lower limit, upper limit, outcome, as in  P1 +3.425000 +2.480000 +4.350000 SUPPORTED.  For INVALID it prints the first line only."""
import math, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import score7, test_score7
CODES = (('INVALID', 'INVALID'), ('NO VERDICT', 'NO_VERDICT'), ('YES, by a useful', 'YES_USEFUL'), ('YES, but by less', 'YES_SMALL'), ('YES, but whether', 'YES_OPEN'),
         ('NO: both', 'NO_BOTH_BELOW'), ('NO useful', 'NO_USEFUL'), ('NOT SETTLED', 'NOT_SETTLED'))

def first(seeds, files):
    """The answer of score7.py in the same form."""
    try: _, _, results, _, text = score7.score(score7.read(files), seeds)
    except ValueError: return 'INVALID', {}
    code = next(c for start, c in CODES if text.startswith(start)); return code, {} if code == 'INVALID' else results
def second(program, seeds, files):
    p = subprocess.run([sys.executable, program, str(seeds[0]), str(len(seeds)), *files], capture_output=True, text=True); lines = [l.split() for l in p.stdout.splitlines() if l.strip()]
    if not lines or lines[0][:1] != ['ANSWER'] or len(lines[0]) != 2: return 'NO ANSWER LINE: ' + (p.stdout + p.stderr)[-200:], {}
    try: table = {l[0]: (float(l[1]), float(l[2]), float(l[3]), l[4]) for l in lines[1:]}
    except (ValueError, IndexError): return 'A LINE THAT CANNOT BE READ: ' + str(lines[1:3]), {}
    return lines[0][1], table if len(table) == len(lines) - 1 else {}
def differences(a, b):
    (code, one), (other, two) = a, b
    if code != other: return ['answer: %s, and the second scorer says %s' % (code, other)]
    if set(one) != set(two): return ['comparisons named: %s' % sorted(set(one) ^ set(two))]
    return ['%s: %s, and the second scorer says %s' % (k, one[k], two[k]) for k in one if one[k][3] != two[k][3] or any(not math.isclose(x, y, abs_tol=2e-6) for x, y in zip(one[k][:3], two[k][:3]))]

def write(folder, name, rows):
    path = os.path.join(folder, name); open(path, 'w').write('\n'.join([','.join(score7.HEADER)] + [','.join(r[h] for h in score7.HEADER) for r in rows]) + '\n'); return path
def made_up(folder):
    """(name, seeds, files): studies of every answer, and files that have to be refused."""
    for k in range(60):
        rng = random.Random(k); n = rng.choice((6, 12, 25)); wide = rng.choice((2, 8, 20)); effect = {(b, q, a): rng.randint(-wide, wide) for b, qs in score7.CELLS.items() for q in qs for a in score7.ARMS}
        if k % 4: effect[('hidden', '30', 'all-told')] = effect[('hidden', '30', 'own-near')] + 14; effect[('single', '0', 'all-one')] = effect[('single', '0', 'own-near')] + 12  # controls that hold, mostly
        if k % 4 == 3: effect[('hidden', '30', 'all-near')] = effect[('hidden', '30', 'own-near')] + (k // 4) % 15 - 5; effect[('hidden', '30', 'all-learned')] = effect[('hidden', '30', 'own-near')] + (k // 8) % 5 - 4
        yield 'study %d' % k, range(1000, 1000 + n), [write(folder, 'study%d.csv' % k, test_score7.made_up(n, effect, noise=rng.choice((0, 1, 3, 8)), seed=k))]
    for k, (name, rows) in enumerate(test_score7.broken(test_score7.made_up(4, test_score7.REAL))): yield 'broken: ' + name, range(1000, 1004), [write(folder, 'broken%d.csv' % k, rows)]
    for k in range(8):  # one tested package stays below 5 and the other may not, so nothing is settled
        few = {**test_score7.REAL, **dict(zip(('all-near', 'all-learned'), (4, -3) if k % 2 else (-3, 4)))}; yield 'half settled %d' % k, range(1000, 1012), [write(folder, 'half%d.csv' % k, test_score7.made_up(12, few, noise=3, seed=100 + k))]
    for k, (name, want, new) in enumerate(ALONE):
        rows = test_score7.made_up(4, test_score7.REAL); next(r for r in rows if all(r[h] == v for h, v in want.items())).update(new); yield 'one rule alone: ' + name, range(1000, 1004), [write(folder, 'alone%d.csv' % k, rows)]
    good = open(write(folder, 'good.csv', test_score7.made_up(4, test_score7.REAL))).read()
    for name, text in (('another header', good.replace('finds', 'found', 1)), ('a field too many', good.rstrip('\n') + ',1\n')):
        path = os.path.join(folder, name.replace(' ', '') + '.csv'); open(path, 'w').write(text); yield 'one rule alone: ' + name, range(1000, 1004), [path]
ALONE = [  # files that break one rule of section 8 and no other, so a scorer without that rule accepts them
 ('more sent than steps', dict(condition='90', arm='blind'), dict(sent='1281')), ('numbers', dict(condition='90', arm='own-near'), dict(numbers='513', touched='1000000')),
 ('an own arm learned too little', dict(condition='90', arm='own-near'), dict(learned='999')), ('not everything lost at total loss', dict(condition='100', arm='own-plain-2'), dict(lost='999')),
 ('lost at no loss', dict(borders='hidden', condition='0', arm='own-near'), dict(unique='999', lost='1', heard='6992')), ('a plus sign', dict(condition='90', arm='own-near'), dict(finds='+280'))]
MINE = {}
def run(program, cases, loud=True):
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool: theirs = list(pool.map(lambda c: second(program, c[1], c[2]), cases))
    bad, codes = 0, {}
    for (name, seeds, files), other in zip(cases, theirs):
        mine = MINE[name] if name in MINE else MINE.setdefault(name, first(seeds, files)); codes[mine[0]] = codes.get(mine[0], 0) + 1; d = differences(mine, other); bad += bool(d)
        if d and loud: print('DIFFERENT  %s: %s' % (name, d[0]))
    if loud: print('%d of %d files the same. Answers of score7.py: %s' % (len(cases) - bad, len(cases), ', '.join('%s %d' % x for x in sorted(codes.items()))))
    return bad, codes

COPY = '''import sys; sys.path.insert(0, %r)
import score7, compare7
code, table = compare7.first(range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])), sys.argv[3:])
%s
print('ANSWER', code)
for k, v in table.items(): print(k, *('%%+.6f' %% x for x in v[:3]), v[3])
'''
WRONG = [('the sign of one comparison', "if table: m, l, h, o = table['S4']; table['S4'] = (-m, -h, -l, o)"), ('a little less than 3.15', "table = {k: (m, m - (m - l) * 3.1 / 3.15, m + (h - m) * 3.1 / 3.15, o) for k, (m, l, h, o) in table.items()}"),
         ('one comparison left out', "table.pop('S22', 0)"), ('a broken file accepted', "code = 'NO_USEFUL' if code == 'INVALID' else code"), ('small and open mixed up', "code = {'YES_OPEN': 'YES_SMALL'}.get(code, code)"),
         ('controls not looked at', "code = {'NO_VERDICT': 'NO_USEFUL'}.get(code, code)"), ('unresolved called refuted', "table = {k: (*v[:3], v[3].replace('UNRESOLVED', 'REFUTED')) for k, v in table.items()}"),
         ('worse and no use mixed up', "code = {'NO_BOTH_BELOW': 'NO_USEFUL'}.get(code, code)"), ('not settled called no', "code = {'NOT_SETTLED': 'NO_USEFUL'}.get(code, code)"), ('one of two limits is enough for no', "code = 'NO_USEFUL' if code == 'NOT_SETTLED' and min(table['P1'][2], table['P2'][2]) < 5 else code"), ('useful called small', "code = {'YES_USEFUL': 'YES_SMALL'}.get(code, code)")]
if __name__ == '__main__':
    argv = sys.argv[1:]
    if not argv: print(__doc__); sys.exit(2)
    with tempfile.TemporaryDirectory() as d:
        if argv == ['--self-test']:
            cases = list(made_up(d)); here = os.path.dirname(os.path.abspath(__file__)); missed = []
            for name, line in [('', '')] + WRONG:
                path = os.path.join(d, 'second.py'); open(path, 'w').write(COPY % (here, line)); bad, codes = run(path, cases, loud=not name)
                if bool(bad) != bool(name): missed.append(name or 'the right one was refused')
                if name: print('%s %s (%d files)' % ('noticed' if bad else 'MISSED ', name, bad))
            if len(codes) != len(CODES): missed.append('not every answer occurs: ' + str(sorted(codes)))
            print('%d of %d wrong second scorers noticed' % (len(WRONG) - len([m for m in missed if m in dict(WRONG)]), len(WRONG))); sys.exit(bool(missed))
        if len(argv) == 1: cases = list(made_up(d))
        elif argv[1] == '--registered' and len(argv) > 2: cases = [('the real run', score7.REGISTERED, argv[2:])]
        elif argv[1] == '--development' and len(argv) > 4: cases = [('development rows', range(int(argv[2]), int(argv[2]) + int(argv[3])), argv[4:])]
        else: print(__doc__); sys.exit(2)
        sys.exit(bool(run(argv[0], cases)[0]))
