"""Scorer of SKN-DIVERSITY-007. Python 3.9 or later, standard library only.
Usage: python3 score7.py --registered FILE.csv[.gz] ...            the 8,192 registered seeds
       python3 score7.py --development FIRST COUNT FILE.csv ...     development rows; every line is marked as such"""
import csv, glob, gzip, math, re, statistics, sys

REGISTERED = range(73400000, 73408192)
CELLS = {'hidden': ('0', '30', 'burst30', '60', '90', '100'), 'guess': ('30', '100'), 'single': ('0', '30', '100'), 'blobs': ('30', '100')}
OWN = ('own-plain', 'own-plain-2', 'own-near', 'own-fixed', 'own-learned', 'own-told', 'own-near-16-2', 'own-told-16')
ALL = ('all-one', 'all-fixed', 'all-learned', 'all-near', 'all-told', 'all-near-8-3')
ARMS = ('blind',) + OWN + ALL
NUMBERS = {'blind': 0, 'own-plain': 8, 'own-plain-2': 8, 'own-near': 512, 'own-fixed': 32, 'own-learned': 528, 'own-told': 32, 'own-near-16-2': 512,
           'all-one': 8, 'all-fixed': 32, 'all-learned': 528, 'all-near': 512, 'all-told': 32, 'all-near-8-3': 512, 'own-told-16': 32}
HEADER = 'borders,condition,arm,seed,finds,expected,unique,sent,lost,heard,learned,numbers,touched,path,walk'.split(',')
WHOLE = [h for h in HEADER if h not in ('borders', 'condition', 'arm', 'expected')]
Z, USEFUL, TOUCH_LIMIT, WALKERS, STEPS = 3.15, 5.0, 1_700_000, 8, 8 * 160

# name, what it asks, (borders, condition, arm), minus (borders, condition, arm), prediction, its bound
def c(name, text, borders, condition, a, b, kind, bound, other=None): return name, text, (borders, condition, a), (borders, other or condition, b), kind, bound
CONTRASTS = [
 c('P1', 'shared nearness memory against the best single one, each with its own best settings', 'hidden', '30', 'all-near', 'own-near', 'above', 0),
 c('P2', 'shared memory with learned borders against the best single one, each with its own best settings', 'hidden', '30', 'all-learned', 'own-near', 'above', 0),
 c('K1', 'control: a shared memory that is told the true borders wins by a useful amount', 'hidden', '30', 'all-told', 'own-near', 'above', USEFUL),
 c('K2', 'control: with one region for the whole map, one shared map wins', 'single', '0', 'all-one', 'own-near', 'above', 0),
 c('S1', 'the same single memory with and without messages about where', 'hidden', '30', 'own-near', 'own-near', 'above', USEFUL, '100'),
 c('S2', 'remembering outcomes at all, against remembering places only', 'hidden', '30', 'own-near', 'blind', 'above', USEFUL),
 c('S3', 'one shared map for everything loses to the single memory', 'hidden', '30', 'all-one', 'own-near', 'below', 0),
 c('S4', 'fixed borders in the wrong place lose to the single memory', 'hidden', '30', 'all-fixed', 'own-near', 'below', 0),
 c('S5', 'fixed borders near the right place beat the single memory', 'guess', '30', 'all-fixed', 'own-near', 'above', 0),
 c('S6', 'learned borders beat fixed ones when the place is unknown', 'hidden', '30', 'all-learned', 'all-fixed', 'above', 0),
 c('S7', 'same layout on both sides: sharing with learned borders beats learning them alone', 'hidden', '30', 'all-learned', 'own-learned', 'above', 0),
 c('S8', 'no loss: nearness', 'hidden', '0', 'all-near', 'own-near', 'above', 0),
 c('S9', 'no loss: learned borders', 'hidden', '0', 'all-learned', 'own-near', 'above', 0),
 c('S10', '60% loss: nearness', 'hidden', '60', 'all-near', 'own-near', 'above', 0),
 c('S11', '60% loss: learned borders', 'hidden', '60', 'all-learned', 'own-near', 'above', 0),
 c('S12', '90% loss: nearness gives nothing useful', 'hidden', '90', 'all-near', 'own-near', 'below', USEFUL),
 c('S13', '90% loss: learned borders give nothing useful', 'hidden', '90', 'all-learned', 'own-near', 'below', USEFUL),
 c('S14', '30% loss in bursts: nearness', 'hidden', 'burst30', 'all-near', 'own-near', 'above', 0),
 c('S15', '30% loss in bursts: learned borders', 'hidden', 'burst30', 'all-learned', 'own-near', 'above', 0),
 c('S16', 'borders no layout can draw: nearness', 'blobs', '30', 'all-near', 'own-near', 'above', 0),
 c('S17', 'borders no layout can draw: learned borders', 'blobs', '30', 'all-learned', 'own-near', 'above', 0),
 c('S18', 'the plain single memory is as good as the best one', 'hidden', '30', 'own-plain', 'own-near', 'inside', 3),
 c('S19', 'the setting of the earlier studies costs the single memory', 'hidden', '30', 'own-plain', 'own-plain-2', 'above', 2),
 c('S20', 'outcomes of others and nothing else, at the settings of the shared memory', 'hidden', '30', 'all-near', 'own-near-16-2', 'above', 0),
 c('S21', 'outcomes of others and nothing else, at the settings of the single memory', 'hidden', '30', 'all-near-8-3', 'own-near', 'above', 0),
 c('S22', 'outcomes of others and nothing else, when both sides know the true borders', 'hidden', '30', 'all-told', 'own-told-16', 'above', USEFUL),
]

def read(paths):
    for path in paths:
        with (gzip.open(path, 'rt', newline='') if path.endswith('.gz') else open(path, newline='')) as f:
            reader = csv.DictReader(f, strict=True)
            if reader.fieldnames != HEADER: raise ValueError('%s: the header is not the registered one' % path)
            for r in reader:
                if None in r or None in r.values(): raise ValueError('%s line %d: wrong number of fields' % (path, reader.line_num))
                yield r

def gates(rows, seeds):
    """Reads the rows once. Returns (number of rows, list of what is wrong, table, use). Anything wrong makes the run INVALID.
    table[borders, condition, arm][seed] = (finds, unique, sent, lost, heard, path, expected, learned, walk, touched); use[arm] = sums of missions, outcomes learned, numbers touched."""
    wrong, seeds, count = [], list(seeds), 0
    table = {(b, q, a): {} for b in CELLS for q in CELLS[b] for a in ARMS}; use = {a: [0, 0, 0] for a in ARMS}
    def bad(text, r=None):
        if len(wrong) < 20: wrong.append(text + ('' if r is None else ': %s' % ','.join(str(r.get(k)) for k in HEADER[:4])))
    if not seeds: bad('no seeds asked for')
    for r in rows:
        count += 1
        if any(not re.fullmatch(r'0|[1-9][0-9]*', str(r[k])) for k in WHOLE) or not re.fullmatch(r'[0-9]+(\.[0-9]+)?', str(r['expected'])): bad('not a plain number', r); continue
        condition, arm = r['condition'], r['arm']; cell = table.get((r['borders'], condition, arm))
        if cell is None: bad('row is not in the plan', r); continue
        seed, finds, unique, sent, lost, heard, learned, numbers, touched, path, walk = (int(r[k]) for k in WHOLE)
        if seed in cell: bad('row appears twice', r)
        expected = float(r['expected'])
        cell[seed] = finds, unique, sent, lost, heard, path, expected, learned, walk, touched
        for i, v in enumerate((1, learned, touched)): use[arm][i] += v
        # Expected discoveries sum probabilities for unique first visits (0.02..0.55).
        # Tolerance covers decimal serialization; it cannot hide a whole visit.
        if (not finds <= unique <= sent <= STEPS or lost > sent
            or heard > (WALKERS - 1) * (sent - lost)
            or not .02 * unique - 1e-6 <= expected <= .55 * unique + 1e-6
            or path >= 2**64 or walk >= 2**64): bad('counts do not fit together', r)
        if learned != (0 if arm == 'blind' else sent + (heard if arm in ALL else 0)): bad('learned from a wrong number of outcomes', r)
        # Counted memory operations as section 5 defines them, not hardware reads and writes.
        # Every walker fades its complete table at every tick. Each nonblind
        # update adds at least the fixed operation count in Memory::learn.
        per_update = 0 if arm == 'blind' else 96 if arm.endswith('learned') else 2
        minimum = NUMBERS[arm] * STEPS + per_update * learned
        if numbers != NUMBERS[arm] or not minimum <= touched <= TOUCH_LIMIT or (arm == 'blind' and touched != 0):
            bad('outside the budget or below the mandatory counter work', r)
        if condition == '100' and (lost != sent or heard): bad('something arrived at total loss', r)
        if condition == '0' and (lost or sent + heard != WALKERS * unique): bad('something is missing at no loss', r)
    wanted = set(seeds)
    for key, cell in table.items():
        if set(cell) != wanted: bad('%s: %d seeds missing, %d not asked for' % (' '.join(key), len(wanted - set(cell)), len(set(cell) - wanted)))
    def same(a, b, what, part=range(10)):  # part: which entries of the row must agree
        for s in seeds:
            x, y = table[a].get(s), table[b].get(s)
            if x and y and any(x[k] != y[k] for k in part): bad('%s, seed %d' % (what, s)); return
    for b in CELLS:
        for a, t in (('own-plain', 'all-one'), ('own-fixed', 'all-fixed'), ('own-learned', 'all-learned'), ('own-near-16-2', 'all-near'), ('own-near', 'all-near-8-3'), ('own-told-16', 'all-told')):
            same((b, '100', a), (b, '100', t), 'without messages %s and %s should be one searcher, %s' % (a, t, b))
        if b != 'hidden' and '30' in CELLS[b]: same(('hidden', '30', 'blind'), (b, '30', 'blind'), 'the blind arm moved differently under other borders', (1, 2, 3, 4, 7, 8))
    # In a one-region world both arms make the same decisions; all-told
    # allocates 24 extra counters per walker, each faded at each tick.
    overhead = (NUMBERS['all-told'] - NUMBERS['all-one']) * STEPS
    for q in CELLS['single']:
        a, b = ('single', q, 'all-one'), ('single', q, 'all-told')
        same(a, b, 'told borders changed something in a world without borders', range(9))
        for s in seeds:
            x, y = table[a].get(s), table[b].get(s)
            if x and y and y[9] - x[9] != overhead:
                bad('single-region control work differs from fixed counter overhead, seed %d' % s)
                break
    return count, wrong, table, use

def interval(x, y):
    """Mean of x - y over the seeds and its interval of Z standard errors."""
    if set(x) != set(y) or len(x) < 2: raise ValueError('the two sides do not have the same seeds')
    d = [x[s] - y[s] for s in sorted(x)]; m = statistics.fmean(d); h = Z * statistics.stdev(d) / math.sqrt(len(d)); return m, m - h, m + h

def outcome(low, high, kind, bound):
    if kind == 'above': return 'SUPPORTED' if low > bound else 'REFUTED' if high < bound else 'UNRESOLVED'
    if kind == 'below': return 'SUPPORTED' if high < bound else 'REFUTED' if low > bound else 'UNRESOLVED'
    return 'SUPPORTED' if -bound < low and high < bound else 'REFUTED' if low > bound or high < -bound else 'UNRESOLVED'

def verdict(results, wrong):
    if wrong: return 'INVALID: a gate failed, so there is no result'
    if results['K1'][3] != 'SUPPORTED' or results['K2'][3] != 'SUPPORTED': return 'NO VERDICT: a control failed, so the expected positive-control effect was not established'
    lows, highs = [results[p][1] for p in ('P1', 'P2')], [results[p][2] for p in ('P1', 'P2')]
    if max(lows) > USEFUL: return 'YES, by a useful amount: a shared memory beats the best single one tried here by more than %g finds, with hidden borders and 30%% loss' % USEFUL
    if max(lows) > 0: return 'YES, but by less than the useful amount of %g finds' % USEFUL if max(highs) < USEFUL else 'YES, but whether it reaches the useful amount of %g finds is not settled' % USEFUL
    if max(highs) < 0: return 'NO: both tested shared packages underperform'
    if max(highs) < USEFUL: return 'NO useful advantage: neither shared memory is shown to be better, and %g finds or more is ruled out for both' % USEFUL
    return 'NOT SETTLED: the intervals hold both nothing and a useful amount'

def score(rows, seeds):
    count, wrong, table, use = gates(rows, seeds); results = {}; finds = {key: {s: row[0] for s, row in cell.items()} for key, cell in table.items()}
    if not wrong:
        for name, _, a, b, kind, bound in CONTRASTS:
            m, low, high = interval(finds[a], finds[b]); results[name] = m, low, high, outcome(low, high, kind, bound)
    return count, wrong, results, (finds, use), verdict(results, wrong)

def report(rows, seeds, label=''):
    count, wrong, results, (finds, use), text = score(rows, seeds); out = []
    say = lambda s='': out.append((label + s).rstrip())
    say('SKN-DIVERSITY-007, %d seeds, %d rows, intervals of %.2f standard errors' % (len(seeds), count, Z)); say()
    say('ANSWER: ' + text); say()
    if not wrong:
        say('Primary comparisons test packages at their chosen settings; matched outcome-sharing contrasts S7, S20, S21 and S22 are reported separately.')
        if results['P1'][3] != results['S20'][3]:
            say('P1 and S20 have different verdicts; this does not establish that settings alone caused the difference.')
        if 'all-learned' in ALL and results['P2'][1] > 0 and results['P1'][1] <= 0:
            say('Only the learned package has a strictly positive lower bound; its development workload was 28% higher than own-near.')
        say()
    if wrong:
        for w in wrong: say('gate: ' + w)
        return '\n'.join(out) + '\n', 2
    say('%-4s %-11s %-7s %8s  %-18s %s' % ('', 'outcome', 'where', 'finds', 'interval', 'question'))
    for name, question, a, b, kind, bound in CONTRASTS:
        m, low, high, o = results[name]
        rule = {'above': 'above %g', 'below': 'below %g', 'inside': 'within %g of 0'}[kind] % bound
        say('%-4s %-11s %-7s %+8.2f  [%+.2f, %+.2f]%s %s: %s minus %s, predicted %s' % (name, o, a[0], m, low, high, ' ' * max(0, 16 - len('[%+.2f, %+.2f]' % (low, high))), question, a[2], b[2] + (' at %s%% loss' % b[1] if a[1] != b[1] else ''), rule))
    say(); say('Mean finds'); say('%-16s' % '' + ''.join('%14s' % a for a in ARMS))
    for b in CELLS:
        for q in CELLS[b]: say('%-16s' % (b + ' ' + q) + ''.join('%14.2f' % statistics.fmean(finds[b, q, a].values()) for a in ARMS))
    say(); say('Budget used per mission: mean outcomes learned / mean counted memory operations, thousands / stored numbers per walker')
    for a in ARMS: say('%-14s %8.0f %8.0f %6d' % (a, use[a][1] / use[a][0], use[a][2] / use[a][0] / 1000, NUMBERS[a]))
    return '\n'.join(out) + '\n', 0

def main(argv):
    if len(argv) >= 2 and argv[0] == '--registered': seeds, files, label = REGISTERED, argv[1:], ''
    elif len(argv) >= 4 and argv[0] == '--development':
        first, n = int(argv[1]), int(argv[2]); seeds, files, label = range(first, first + n), argv[3:], 'DEVELOPMENT  '
        if set(seeds) & set(REGISTERED): print('refused: registered seeds are not development'); return 4
    else: print(__doc__); return 2
    try: text, code = report(read(files), seeds, label)
    except (ValueError, OSError, csv.Error) as e: print(label + 'INVALID: ' + str(e)); return 2
    print(text, end=''); return code
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
