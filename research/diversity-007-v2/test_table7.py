"""Does score7.py ask the 26 questions that section 7 of REGISTRATION.md asks, and does its report say what it found?
The table below is copied by hand from the document and not from the scorer. Every made-up study gives each arm its own whole
number of finds in each combination, the same on every map, so each comparison has a known exact answer.
Usage: python3 test_table7.py            the tests, then faults planted in the scorer (about half a minute)"""
import contextlib, io, os, random, re, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
import score7, test_score7

H30 = ('hidden', '30')
TABLE = {  # name: where the first arm is, first arm, where the second is, second arm, prediction, bound
 'P1': (H30, 'all-near', H30, 'own-near', 'above', 0), 'P2': (H30, 'all-learned', H30, 'own-near', 'above', 0),
 'K1': (H30, 'all-told', H30, 'own-near', 'above', 5), 'K2': (('single', '0'), 'all-one', ('single', '0'), 'own-near', 'above', 0),
 'S1': (H30, 'own-near', ('hidden', '100'), 'own-near', 'above', 5), 'S2': (H30, 'own-near', H30, 'blind', 'above', 5),
 'S3': (H30, 'all-one', H30, 'own-near', 'below', 0), 'S4': (H30, 'all-fixed', H30, 'own-near', 'below', 0),
 'S5': (('guess', '30'), 'all-fixed', ('guess', '30'), 'own-near', 'above', 0), 'S6': (H30, 'all-learned', H30, 'all-fixed', 'above', 0),
 'S7': (H30, 'all-learned', H30, 'own-learned', 'above', 0),
 'S8': (('hidden', '0'), 'all-near', ('hidden', '0'), 'own-near', 'above', 0), 'S9': (('hidden', '0'), 'all-learned', ('hidden', '0'), 'own-near', 'above', 0),
 'S10': (('hidden', '60'), 'all-near', ('hidden', '60'), 'own-near', 'above', 0), 'S11': (('hidden', '60'), 'all-learned', ('hidden', '60'), 'own-near', 'above', 0),
 'S12': (('hidden', '90'), 'all-near', ('hidden', '90'), 'own-near', 'below', 5), 'S13': (('hidden', '90'), 'all-learned', ('hidden', '90'), 'own-near', 'below', 5),
 'S14': (('hidden', 'burst30'), 'all-near', ('hidden', 'burst30'), 'own-near', 'above', 0), 'S15': (('hidden', 'burst30'), 'all-learned', ('hidden', 'burst30'), 'own-near', 'above', 0),
 'S16': (('blobs', '30'), 'all-near', ('blobs', '30'), 'own-near', 'above', 0), 'S17': (('blobs', '30'), 'all-learned', ('blobs', '30'), 'own-near', 'above', 0),
 'S18': (H30, 'own-plain', H30, 'own-near', 'inside', 3), 'S19': (H30, 'own-plain', H30, 'own-plain-2', 'above', 2),
 'S20': (H30, 'all-near', H30, 'own-near-16-2', 'above', 0), 'S21': (H30, 'all-near-8-3', H30, 'own-near', 'above', 0), 'S22': (H30, 'all-told', H30, 'own-told-16', 'above', 5)}
MAPS = range(1, 4)
ONLY_LEARNED, TWO_VERDICTS = 'Only the learned package', 'P1 and S20 have different verdicts'

def want(mean, kind, bound):  # the interval has no width here
    if kind == 'above': return 'SUPPORTED' if mean > bound else 'REFUTED' if mean < bound else 'UNRESOLVED'
    if kind == 'below': return 'SUPPORTED' if mean < bound else 'REFUTED' if mean > bound else 'UNRESOLVED'
    return 'SUPPORTED' if -bound < mean < bound else 'REFUTED' if abs(mean) > bound else 'UNRESOLVED'

def studies():
    """Made-up studies: effects drawn at random, then three written by hand for the two sentences of the report."""
    for seed in range(8):
        rng = random.Random(seed); span = (40, 40, 8, 8, 6, 6, 4, 4)[seed]
        yield {(b, q, a): rng.randint(-span, span) for b, qs in score7.CELLS.items() for q in qs for a in score7.ARMS}
    base = {(b, q, a): 0 for b, qs in score7.CELLS.items() for q in qs for a in score7.ARMS}
    yield {**base, (*H30, 'all-learned'): 3}                                                   # only the learned package is ahead
    yield {**base, (*H30, 'all-learned'): 3, (*H30, 'all-near'): 3, (*H30, 'own-near-16-2'): 1}    # both are, and P1 and S20 agree
    yield {**base, (*H30, 'all-near'): 3, (*H30, 'own-near-16-2'): 6}                            # P1 and S20 disagree

def run_all(scorer):
    failed = []; check = lambda ok, what: None if ok else failed.append(what)
    check([c[0] for c in scorer.CONTRASTS] == list(TABLE), 'the 26 questions, in order')
    check(scorer.Z == 3.15 and scorer.USEFUL == 5, 'the two numbers of section 7')
    for number, effect in enumerate(studies()):
        rows = test_score7.made_up(len(MAPS), effect, noise=0, seed=number, first=MAPS[0]); text, code = scorer.report(rows, MAPS)
        check(code == 0, 'study %d: exit code 0' % number); lines = {l.split()[0]: l for l in text.splitlines() if re.match(r'[PKS]\d+ +(SUPPORTED|REFUTED|UNRESOLVED) ', l)}
        table = {(r['borders'], r['condition'], r['arm'], r['seed']): int(r['finds']) for r in rows}; got = {}
        for name, (here, a, there, b, kind, bound) in TABLE.items():
            means = {table[(*here, a, str(s))] - table[(*there, b, str(s))] for s in MAPS}; assert len(means) == 1; mean = means.pop(); got[name] = want(mean, kind, bound)
            line = lines.get(name, ''); numbers = re.findall(r'[+-]\d+\.\d\d', line)[:3]
            check(line.split()[1:2] == [got[name]] and numbers == ['%+.2f' % mean] * 3, 'study %d, %s: %s %+d, and not: %s' % (number, name, got[name], mean, line[:70]))
            check('%s minus %s' % (a, b) in line and {'above': 'above %g', 'below': 'below %g', 'inside': 'within %g of 0'}[kind] % bound in line, 'study %d, %s: the line names both arms and the prediction' % (number, name))
        check((TWO_VERDICTS in text) == (got['P1'] != got['S20']), 'study %d: says so when P1 and S20 differ, and only then' % number)
        check((ONLY_LEARNED in text) == (got['P2'] == 'SUPPORTED' and got['P1'] != 'SUPPORTED'), 'study %d: says so when a yes rests on the learned borders alone, and only then' % number)
        check('Primary comparisons test packages' in text and 'gate:' not in text, 'study %d: says what P1 and P2 compare' % number)
    rows = test_score7.made_up(len(MAPS), {}, noise=5); wide = [dict(r, seed=str(int(r['seed']) - 1000 + 1)) for r in rows]; text, code = scorer.report(wide, MAPS)
    for l in text.splitlines():
        if re.match(r'P[12] +(SUPPORTED|REFUTED|UNRESOLVED) ', l): m, low, high = map(float, re.findall(r'[+-]\d+\.\d\d', l)[:3]); check(low < m < high, 'the lower limit is printed first')
    broken = wide[:-1]; text, code = scorer.report(broken, MAPS); check(code == 2 and 'ANSWER: INVALID' in text and 'gate: ' in text and 'Primary comparisons' not in text, 'a broken file: exit code 2, the gate is named, no comparison')
    return failed

FAULTS = [  # (old text, new text) in score7.py; nobody had planted these before
 ("results['P1'][3] != results['S20'][3]", "results['P1'][3] == results['S20'][3]"), ("results['P2'][1] > 0 and results['P1'][1] <= 0", "results['P2'][1] > 0"),
 ("say('Only the learned package", "str('Only the learned package"), ("for w in wrong: say('gate: ' + w)", "pass"), ("return '\\n'.join(out) + '\\n', 2", "return '\\n'.join(out) + '\\n', 0"),
 ("m, low, high, o = results[name]", "m, high, low, o = results[name]"), ("if low > bound or high < -bound else", "if low > bound else"),
 ("'single', '0', 'all-one', 'own-near', 'above', 0)", "'single', '30', 'all-one', 'own-near', 'above', 0)"), ("'hidden', '30', 'all-told', 'own-near', 'above', USEFUL)", "'hidden', '30', 'all-told', 'own-near', 'above', 0)"),
 ("'hidden', '30', 'own-near', 'own-near', 'above', USEFUL, '100')", "'hidden', '30', 'own-near', 'own-plain', 'above', USEFUL, '100')"), ("'hidden', '30', 'own-near', 'blind', 'above', USEFUL)", "'hidden', '30', 'own-near', 'blind', 'above', 0)"),
 ("'hidden', '30', 'all-one', 'own-near', 'below', 0)", "'hidden', '30', 'all-one', 'own-plain', 'below', 0)"), ("'hidden', '30', 'all-fixed', 'own-near', 'below', 0)", "'hidden', '30', 'all-fixed', 'own-fixed', 'below', 0)"),
 ("'guess', '30', 'all-fixed', 'own-near', 'above', 0)", "'hidden', '30', 'all-fixed', 'own-near', 'above', 0)"), ("'hidden', '30', 'all-learned', 'all-fixed', 'above', 0)", "'guess', '30', 'all-learned', 'all-fixed', 'above', 0)"),
 ("'hidden', '30', 'all-learned', 'own-learned', 'above', 0)", "'hidden', '30', 'all-learned', 'own-fixed', 'above', 0)"), ("'hidden', '0', 'all-near', 'own-near', 'above', 0)", "'hidden', '0', 'all-near-8-3', 'own-near', 'above', 0)"),
 ("'hidden', '0', 'all-learned', 'own-near', 'above', 0)", "'hidden', '60', 'all-learned', 'own-near', 'above', 0)"), ("'hidden', '60', 'all-near', 'own-near', 'above', 0)", "'hidden', '60', 'all-near', 'own-near', 'above', USEFUL)"),
 ("'hidden', '60', 'all-learned', 'own-near', 'above', 0)", "'hidden', '60', 'all-learned', 'own-near', 'below', 0)"), ("'hidden', '90', 'all-near', 'own-near', 'below', USEFUL)", "'hidden', '90', 'all-near', 'own-near', 'below', 0)"),
 ("'hidden', '90', 'all-learned', 'own-near', 'below', USEFUL)", "'hidden', '100', 'all-learned', 'own-near', 'below', USEFUL)"), ("'hidden', 'burst30', 'all-near', 'own-near', 'above', 0)", "'hidden', '30', 'all-near', 'own-near', 'above', 0)"),
 ("'hidden', 'burst30', 'all-learned', 'own-near', 'above', 0)", "'hidden', 'burst30', 'all-learned', 'own-learned', 'above', 0)"), ("'blobs', '30', 'all-near', 'own-near', 'above', 0)", "'hidden', '30', 'all-near', 'own-near', 'above', 0)"),
 ("'blobs', '30', 'all-learned', 'own-near', 'above', 0)", "'guess', '30', 'all-learned', 'own-near', 'above', 0)"), ("'hidden', '30', 'own-plain', 'own-near', 'inside', 3)", "'hidden', '30', 'own-plain', 'own-near', 'inside', 5)"),
 ("'hidden', '30', 'own-plain', 'own-plain-2', 'above', 2)", "'hidden', '30', 'own-plain', 'own-plain-2', 'above', 0)"), ("'hidden', '30', 'all-near', 'own-near-16-2', 'above', 0)", "'hidden', '30', 'all-near', 'own-near', 'above', 0)"),
 ("'hidden', '30', 'all-near-8-3', 'own-near', 'above', 0)", "'hidden', '30', 'all-near-8-3', 'own-near-16-2', 'above', 0)"), ("'hidden', '30', 'all-told', 'own-told-16', 'above', USEFUL)", "'hidden', '30', 'all-told', 'own-told', 'above', USEFUL)")]

def planted(fault):
    old, new = fault; source = open(score7.__file__).read()
    if source.count(old) != 1: return new, 'NOT PLANTED: text found %d times' % source.count(old), False
    m = types.ModuleType('broken'); exec(compile(source.replace(old, new).replace("__name__ == '__main__'", 'False'), 'broken', 'exec'), m.__dict__)
    try: failed = run_all(m)
    except Exception as e: failed = [repr(e)]
    return new, failed[0] if failed else 'MISSED', bool(failed)

def document():
    """Every row of the table in REGISTRATION.md that names both arms has to agree with TABLE."""
    text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'REGISTRATION.md')).read(); seen, wrong = set(), []
    for l in text.splitlines():
        m = re.match(r'\| ([PKS]\d+) \|[^|]*\| `([\w-]+)` - `([\w-]+)`([^|]*)\| (above|below|within) (\d+)', l)
        if m:
            name, a, b, more, kind, bound = m.groups(); t = TABLE[name]; seen.add(name)
            if (a, b, kind.replace('within', 'inside'), int(bound)) != (t[1], t[3], t[4], t[5]): wrong.append(name)
    return seen, wrong

if __name__ == '__main__':
    bad = run_all(score7); seen, wrong = document(); print('scorer against the table: %s' % (bad[:3] if bad else 'all 26 questions in 11 made-up studies'))
    print('document against the table: %d rows that name both arms, %s' % (len(seen), 'wrong: %s' % wrong if wrong else 'all the same'))
    if bad or wrong or len(seen) != 15: sys.exit(1)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: results = list(pool.map(planted, FAULTS))
    for new, what, ok in results: print('%s %s   [%s]' % ('noticed' if ok else 'MISSED ', new[:74], what[:60]))
    print('%d of %d planted faults noticed' % (sum(r[2] for r in results), len(FAULTS))); sys.exit(not all(r[2] for r in results))
