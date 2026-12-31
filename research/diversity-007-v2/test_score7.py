"""Tests of score7.py on made-up rows whose answer is known, and on rows and scorers that were broken on purpose.
Usage: python3 test_score7.py"""
import copy, os, random, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
import score7

def made_up(n, effect, noise=19.0, seed=1, first=1000):
    """Rows that fit every rule of the plan; effect maps (borders, condition, arm) or (arm) to finds added to 280."""
    rng, rows = random.Random(seed), []
    for s in range(first, first + n):
        hard = rng.gauss(0, 25)  # what a map does to every arm
        for b, qs in score7.CELLS.items():
            for q in qs:
                twin = {}
                for a in score7.ARMS:
                    base = {'own-plain': 'all-one', 'own-fixed': 'all-fixed', 'own-learned': 'all-learned', 'own-near-16-2': 'all-near', 'all-near-8-3': 'own-near', 'own-told-16': 'all-told'}.get(a, a) if q == '100' else a
                    if b == 'single' and base == 'all-told': base = 'all-one'
                    if base not in twin: twin[base] = max(0, round(280 + hard + effect.get((b, q, base), effect.get(base, 0)) + rng.gauss(0, noise)))
                    sent = 1000; lost = {'0': 0, '30': 300, 'burst30': 310, '60': 600, '90': 900, '100': 1000}[q]; heard = 7 * 1000 if q == '0' else 7 * (1000 - lost)
                    learned = 0 if a == 'blind' else sent + (heard if a in score7.ALL else 0); work = score7.NUMBERS[a] * score7.STEPS + (96 if a.endswith('learned') else 2) * learned
                    walk = s * 10 + len(q) if a == 'blind' else twin[base] + 10**7  # the blind arm walks the same way whatever it finds
                    rows.append(dict(zip(score7.HEADER, map(str, (b, q, a, s, twin[base], 250.5, 1000, sent, lost, heard, learned, score7.NUMBERS[a], work, twin[base] + 10**6, walk)))))
    return rows
REAL = {'all-told': 13, ('single', '0', 'all-one'): 7, ('hidden', '100', 'all-one'): -20, 'blind': -25}
def answer(near, learned, n=400, noise=6.0, extra=None, scorer=score7):
    e = dict(REAL); e['all-near'], e['all-learned'] = near, learned; e.update(extra or {}); return scorer.score(made_up(n, e, noise), range(1000, 1000 + n))[4]

CASES = [  # what is true in the made-up data, and the only acceptable start of the answer
 ((9, 0), {}, 'YES, by a useful amount'), ((0, 9), {}, 'YES, by a useful amount'), ((2.5, 0), {}, 'YES, but by less'), ((0, 2.5), {}, 'YES, but by less'),
 ((5, 0), {}, 'YES, but whether'), ((0, 0), {}, 'NO useful advantage'), ((-3, -3), {}, 'NO: both tested shared packages underperform'), ((-3, 0), {}, 'NO useful advantage'),
 ((3, 3), {'noise': 40.0, 'extra': {'all-told': 60, ('single', '0', 'all-one'): 60}}, 'NOT SETTLED'), ((9, 9), {'extra': {'all-told': 0}}, 'NO VERDICT'), ((0, 0), {'extra': {('single', '0', 'all-one'): 0}}, 'NO VERDICT')]

def broken(rows):
    """Yields (name, rows) with one thing wrong each."""
    def edit(name, f):
        r = copy.deepcopy(rows); r = f(r) or r; return name, r
    def first(r, **want): return next(x for x in r if all(x[k] == v for k, v in want.items()))
    def put(r, want, **new): first(r, **want).update(new)
    yield edit('a row is missing', lambda r: r.pop(17) and None)
    yield edit('a row appears twice', lambda r: r.append(dict(r[5])))
    yield edit('a row twice, another missing', lambda r: r.__setitem__(6, dict(r[5])))
    yield edit('a seed from outside', lambda r: r[3].update(seed='999'))
    yield edit('a whole seed too many', lambda r: r.extend([dict(x, seed='5000') for x in r if x['seed'] == '1000']))
    yield edit('an unknown arm', lambda r: r[3].update(arm='all-seeing'))
    yield edit('more finds than cells', lambda r: r[3].update(finds='1001'))
    yield edit('negative finds', lambda r: r[3].update(finds='-3'))
    yield edit('finds with a fraction', lambda r: r[3].update(finds='280.5'))
    yield edit('finds as nan', lambda r: r[3].update(finds='nan'))
    yield edit('empty field', lambda r: r[3].update(finds=''))
    yield edit('leading zero', lambda r: r[3].update(seed='0' + r[3]['seed']))
    yield edit('expected as inf', lambda r: r[3].update(expected='inf'))
    yield edit('more expected than cells', lambda r: r[3].update(expected='1000.5'))
    yield edit('more lost than sent', lambda r: put(r, dict(condition='30'), lost='1001'))
    yield edit('something arrives at total loss', lambda r: put(r, dict(condition='100', arm='own-near'), heard='1'))
    yield edit('something lost at no loss', lambda r: put(r, dict(condition='0', arm='own-near'), lost='1'))
    yield edit('a report missing at no loss', lambda r: put(r, dict(condition='0', arm='own-near'), heard='6999'))
    yield edit('an own arm learned from others', lambda r: put(r, dict(condition='30', arm='own-near'), learned='1001'))
    yield edit('a shared arm learned too little', lambda r: put(r, dict(condition='30', arm='all-near'), learned='1000'))
    yield edit('too many stored numbers', lambda r: put(r, dict(arm='all-near'), numbers='1024'))
    yield edit('too much work', lambda r: put(r, dict(arm='all-near'), touched='1700001'))
    yield edit('own and shared differ without messages: all-learned', lambda r: put(r, dict(condition='100', arm='all-learned'), path='1'))
    yield edit('own and shared differ without messages: all-near', lambda r: put(r, dict(condition='100', arm='all-near'), path='1'))
    yield edit('own and shared differ without messages: all-near-8-3', lambda r: put(r, dict(condition='100', arm='all-near-8-3'), path='1'))
    yield edit('own and shared differ without messages: own-told-16', lambda r: put(r, dict(condition='100', arm='own-told-16'), path='1'))
    # Two faults found in the v2 review; each stays within the work bounds.
    def one_extra_work(r, **want):
        x = first(r, **want); x['touched'] = str(int(x['touched']) + 1)
    yield edit('matched arms differ by one operation without messages', lambda r: one_extra_work(r, borders='hidden', condition='100', arm='all-near'))
    yield edit('single-region control has one excess operation beyond fixed overhead', lambda r: one_extra_work(r, borders='single', condition='30', arm='all-told'))
    # found by ChatGPT's review of 30 December 2026 (skn-v1- pull request 25)
    yield edit('more heard than delivered to seven', lambda r: put(r, dict(condition='30', arm='all-near'), heard='4901', learned='5901', touched='1000000'))
    yield edit('no counted work claimed', lambda r: put(r, dict(condition='30', arm='all-near'), touched='0'))
    yield edit('one operation below the least possible', lambda r: put(r, dict(condition='30', arm='all-learned'), touched=str(528 * 1280 + 96 * 5900 - 1)))
    yield edit('nothing expected on a visited map', lambda r: put(r, dict(condition='30', arm='own-near'), expected='0'))
    yield edit('more expected than the best kind pays', lambda r: put(r, dict(condition='30', arm='own-near'), expected='550.1'))
    yield edit('same path but other finds without messages', lambda r: put(r, dict(borders='hidden', condition='100', arm='all-one'), finds='1'))
    yield edit('path beyond 64 bits', lambda r: put(r, dict(condition='30', arm='all-near'), path=str(2**64)))
    yield edit('walk beyond 64 bits', lambda r: put(r, dict(condition='30', arm='all-near'), walk=str(2**64)))
    yield edit('the blind arm did counted work', lambda r: put(r, dict(condition='30', arm='blind'), touched='1'))
    yield edit('the blind arm learned outcomes, everywhere alike', lambda r: [x.update(learned='1000') for x in r if x['arm'] == 'blind'] and None)
    yield edit('the blind arm walks elsewhere, all counts the same', lambda r: put(r, dict(borders='guess', condition='30', arm='blind'), walk='1'))
    yield edit('told borders matter where there are none', lambda r: put(r, dict(borders='single', condition='30', arm='all-told'), path='1'))
    yield edit('the blind arm depends on the borders', lambda r: put(r, dict(borders='blobs', condition='30', arm='blind'), unique='999'))

SCORER_FAULTS = [  # old text, new text; each must change one of the answers above or let a broken file through
 ("statistics.stdev(d) / math.sqrt(len(d))", "statistics.stdev(d) / len(d)"), ("Z * statistics.stdev", "10 * statistics.stdev"), ("m, m - h, m + h", "m, m, m"),
 ("d = [x[s] - y[s] for s in sorted(x)]", "d = [y[s] - x[s] for s in sorted(x)]"), ("d = [x[s] - y[s] for s in sorted(x)]", "d = [a - b for a, b in zip(sorted(x.values(), reverse=True), y.values())]"),
 ("if max(lows) > USEFUL", "if min(lows) > USEFUL"), ("if max(lows) > 0", "if min(lows) > 0"), ("max(highs) < USEFUL else", "min(highs) < USEFUL else"),
 ("if max(highs) < 0", "if min(highs) < 0"), ("if max(highs) < USEFUL: return 'NO", "if True: return 'NO"), ("if wrong: return 'INVALID", "if False: return 'INVALID"),
 ("results['K1'][3] != 'SUPPORTED' or ", ""), (" or results['K2'][3] != 'SUPPORTED'", ""), ("USEFUL, TOUCH_LIMIT, WALKERS, STEPS = 3.15, 5.0", "USEFUL, TOUCH_LIMIT, WALKERS, STEPS = 3.15, 1.0"),
 ("'hidden', '30', 'all-near', 'own-near', 'above', 0)", "'hidden', '0', 'all-near', 'own-near', 'above', 0)"), ("'hidden', '30', 'all-learned', 'own-near', 'above', 0)", "'guess', '30', 'all-learned', 'own-near', 'above', 0)"),
 ("            or heard > (WALKERS - 1) * (sent - lost)\n", ""), ("not .02 * unique - 1e-6 <= expected <=", "not expected <="), ("<= .55 * unique + 1e-6", "<= unique"), ("            or path >= 2**64 or", "            or"), (" or walk >= 2**64", ""),
 ("not minimum <= touched <= TOUCH_LIMIT", "touched > TOUCH_LIMIT"), ("96 if arm.endswith('learned') else 2", "2"), (" or (arm == 'blind' and touched != 0)", ""), ("0 if arm == 'blind' else sent +", "learned if arm == 'blind' else sent +"),
 ("part=range(10)", "part=(5,)"), ("part=range(10)", "part=range(9)"), ("if x and y and y[9] - x[9] != overhead:", "if False:"), ("(1, 2, 3, 4, 7, 8))", "(1, 2, 3, 4, 7))"), (", ('own-near-16-2', 'all-near')", ""), (", ('own-near', 'all-near-8-3')", ""), (", ('own-told-16', 'all-told')", ""),
 ("if set(cell) != wanted:", "if not set(cell) >= wanted:"), ("if seed in cell:", "if False:"), ("low > bound else 'REFUTED' if high < bound", "high > bound else 'REFUTED' if high < bound")]

class Noticed(Exception): pass
def run_all(scorer, loud=False, stop=False):
    """stop: a planted fault is noticed at the first check that fails, so the rest need not run."""
    failed = []
    def check(ok, what):
        if not ok: failed.append(what)
        if stop and failed: raise Noticed(what)
        if loud: print(('ok      ' if ok else 'FAILED  ') + what)
    rows = made_up(6, REAL); check(not scorer.gates(rows, range(1000, 1006))[1], 'a correct file passes every gate')
    for name, r in broken(rows):
        n, wrong, results, _, text = scorer.score(r, range(1000, 1006)); check(wrong and not results and text.startswith('INVALID'), 'refused: ' + name)
        if name == 'matched arms differ by one operation without messages':
            check(len(wrong) == 1 and wrong[0].startswith('without messages'), 'isolated matched-arm work gate')
        if name == 'single-region control has one excess operation beyond fixed overhead':
            check(len(wrong) == 1 and wrong[0].startswith('single-region control work'), 'isolated fixed-overhead gate')
    x = {s: s for s in range(10)}; y = {s: 0 for s in range(10)}; m, low, high = scorer.interval(x, y)
    check(abs(m - 4.5) < 1e-12 and abs(low - (4.5 - 3.15 * (55 / 6) ** .5 / 10 ** .5)) < 1e-9 and abs(high + low - 9) < 1e-9, 'interval of 0 to 9 worked out by hand: 4.5 -+ 3.016')
    flipped = dict(reversed(list(x.items()))); check(scorer.interval(flipped, x) == (0, 0, 0), 'pairs are matched by seed, not by order')
    ONLY = {('hidden', '0', 'all-near'): 30, ('guess', '30', 'all-learned'): 30}  # large effects in cells that the answer must not look at
    for (near, learned), more, want in CASES:
        got = answer(near, learned, scorer=scorer, **more); check(got.startswith(want), 'nearness %+g, learned %+g%s: %s' % (near, learned, ' ' + str(more) if more else '', got[:60]))
    got = answer(0, 0, extra=ONLY, scorer=scorer); check(got.startswith('NO useful'), 'effects in other cells do not change the answer')
    return failed

def commands():
    failed = []
    with tempfile.TemporaryDirectory() as d:
        rows = made_up(3, REAL); good, bad = os.path.join(d, 'good.csv'), os.path.join(d, 'bad.csv')
        line = lambda r: ','.join(r[h] for h in score7.HEADER)
        open(good, 'w').write('\n'.join([','.join(score7.HEADER)] + [line(r) for r in rows]) + '\n'); open(bad, 'w').write('\n'.join([','.join(score7.HEADER[:-1])] + [line(r) for r in rows]) + '\n')
        import contextlib, io
        for argv, code, text in [(['--development', '1000', '3', good], 0, 'DEVELOPMENT  ANSWER'), (['--development', '1000', '3', bad], 2, 'INVALID'), (['--development', '1000', '4', good], 2, 'INVALID'),
                                 (['--development', '1000', '3', good, good], 2, 'INVALID'), (['--registered', good], 2, 'INVALID'), (['--development', '73400000', '3', good], 4, 'refused'), ([good], 2, 'Usage'), ([], 2, 'Usage')]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out): got = score7.main(argv)
            ok = got == code and text in out.getvalue(); print(('ok      ' if ok else 'FAILED  ') + 'command %s gives %d' % (' '.join(os.path.basename(a) for a in argv) or '(empty)', code)); failed += [] if ok else [argv]
    return failed

def planted(fault):
    old, new = fault; source = open(score7.__file__).read(); assert source.count(old) == 1, (source.count(old), old)
    m = types.ModuleType('broken'); exec(compile(source.replace(old, new).replace("__name__ == '__main__'", 'False'), 'broken', 'exec'), m.__dict__)
    try: run_all(m, stop=True)
    except Exception as e: return True, str(e)
    return False, ''

if __name__ == '__main__':
    bad = run_all(score7, True) + commands()
    if bad: sys.exit('%d tests failed; faults are not planted, because a scorer that already fails notices everything' % len(bad))
    if planted(('import csv, glob', 'import csv,  glob'))[0]: sys.exit('an unbroken copy was noticed: the planted faults would prove nothing')
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: results = list(pool.map(planted, SCORER_FAULTS))
    for (old, new), (noticed, by) in zip(SCORER_FAULTS, results): print('%s %s  ->  %s   [%s]' % ('noticed' if noticed else 'MISSED ', old.strip()[:70], new.strip()[:70] or '(removed)', by[:60]))
    missed = sum(not n for n, _ in results)
    print('0 tests failed, an unbroken copy passes, %d of %d planted scorer faults noticed' % (len(results) - missed, len(results))); sys.exit(bool(missed))
