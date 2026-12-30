"""Plants one fault at a time in search7.cpp and asks which check notices it: the hand tests, the second implementation, or the gates of score7.py.
Usage: python3 mutants7.py        development seeds only; about two minutes on four cores"""
import csv, io, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import reference7, score7
HERE = os.path.dirname(os.path.abspath(__file__)); SOURCE = open(os.path.join(HERE, 'search7.cpp')).read(); HAND = open(os.path.join(HERE, 'hand7.cpp')).read()
FAULTS = [  # name, old text, new text
 ('what a layout got wrong survives a mission', ['int best = 0; long touched = 0;', 'if (a.layout == Learned) error.assign(SHIFTS, 0);', 'touched += 2 * SHIFTS;'],
  ['static inline vector<double> left = vector<double>(SHIFTS, 0); int best = 0; long touched = 0;', 'if (a.layout == Learned) error = left;', 'touched += 2 * SHIFTS; left = error;']),
 ('own find lost when the report is lost', 'if (fresh[j]) { b.memory.learn', 'if (fresh[j] && delivered[j]) { b.memory.learn'),
 ('own arms learn from others', 'if (arm.shared) { b.memory.learn', 'if (true) { b.memory.learn'),
 ('shared arms do not learn from others', 'if (arm.shared) { b.memory.learn', 'if (false) { b.memory.learn'),
 ('others weigh full in the nearness arm', 'b.memory.learn(z, hit[i], arm.others)', 'b.memory.learn(z, hit[i], 1)'),
 ('reports are never lost', 'if (drop) row.lost++; else', 'if (drop) row.lost++;'),
 ('loss threshold off by a factor', 'loss / 100.', 'loss / 90.'),
 ('bursts use the ordinary link', 'loss == BURST ? w.outage[t][i]', 'loss == BURST ? w.draw[t][i].link < .3'),
 ('bursts are single ticks', 'u >= .125 :', 'u >= .7 :'),
 ('a cell can pay twice', 'bool first = !emptied[z];', 'bool first = !emptied[z] || t % 40 == 0;'),
 ('rates never change', 't >= change[region[z]]', 't >= TICKS + change[region[z]]'),
 ('rates change one tick late', 't >= change[region[z]]', 't > change[region[z]]'),
 ('hidden borders are not moved', 'if (borders != Hidden) ox', 'if (true) ox'),
 ('vertical cut ignored', '+ 2 * ((y - oy + SIDE) % SIDE >= Y)', '+ 0 * ((y - oy + SIDE) % SIDE >= Y)'),
 ('blobs do not wrap', 'int dx = wrapped(x, middle[q] % SIDE, SIDE)', 'int dx = std::abs(x - middle[q] % SIDE)'),
 ('told arm is told only half the borders', 'case Told: return world->region[z]', 'case Told: return world->region[z] / 2'),
 ('told arm is told the default borders', 'case Told: return world->region[z]', 'case Told: return shifted_zone(0, z)'),
 ('learner picks the worst layout', 'if (error[c] < error[best]) best = c;', 'if (error[c] > error[best]) best = c;'),
 ('learner scores after adding', 'touched += 2 * SHIFTS;\n        }', 'touched += 2 * SHIFTS; double keep = tried[slot(best, z)]; (void)keep; best = (best + 1) % SHIFTS;\n        }'),
 ('errors never fade', 'v *= ERROR_FADE', 'v *= 1'),
 ('memory never fades', 'for (auto& v : tried) v *= FADE;', ''),
 ('fading per walker order', 'Draw& d = w.draw[t][i]; b.memory.fade();', 'Draw& d = w.draw[t][i]; if (i) b.memory.fade();'),
 ('nearness does not wrap', 'int dx = wrapped(here % 8, b % 8, 8)', 'int dx = std::abs(here % 8 - b % 8)'),
 ('nearness reach halved', '/ a.reach) *', '/ (a.reach / 2)) *'),
 ('smoothing at one half', 'arm->strength / 4', 'arm->strength / 2'),
 ('novelty forgotten', 'NOVELTY * !b.known[z]', 'NOVELTY * !b.own[z]'),
 ('straight bonus gone', 'STRAIGHT * (j == b.way)', '0 * (j == b.way)'),
 ('ties always go right', 'move[i] = ties[int(d.tie * ties.size())];', 'move[i] = ties[0];'),
 ('exploring switched off', 'd.explore < EXPLORE', 'd.explore < 0'),
 ('walkers may turn back into own cells', 'w.kind[z] >= 0 && !b.own[z]) open', 'w.kind[z] >= 0) open'),
 ('visit reports not remembered', 'b.known[z] = 1; row.heard++;', 'row.heard++;'),
 ('later walkers see earlier moves', 'fresh[i] = !b.known[z]; b.own[z] = b.known[z] = 1;', 'fresh[i] = !b.known[z]; b.own[z] = b.known[z] = 1; if (i + 1 < WALKERS) team[i + 1].known[z] = 1;'),
 ('two arms swapped', '{"all-learned", true, Learned, 16, 0, 1},\n    {"all-near", true, Near, 16, 2, .5}', '{"all-near", true, Learned, 16, 0, 1},\n    {"all-learned", true, Near, 16, 2, .5}'),
 ('own arm quietly shares', '{"own-near", false, Near, 8, 3, 0}', '{"own-near", true, Near, 8, 3, 1}'),
 ('wrong strength', '{"own-near", false, Near, 8, 3, 0}', '{"own-near", false, Near, 2, 3, 0}'),
 ('finds counted from the chance', 'row.finds += hit[i];', 'row.finds += p > .3;'),
 ('last tick missing', 't < TICKS; t++) {\n        array', 't < TICKS - 1; t++) {\n        array'),
 ('seed off by one', 'World w(s, Borders(b));', 'World w(s + 1, Borders(b));'),
 ('the track of positions sees the finds', 'row.walk = (row.walk ^ U(z + 1))', 'row.walk = (row.walk ^ U(2 * (z + 1) + hit[i]))'),
 ('the track of positions leaves out a searcher', 'row.walk = (row.walk ^ U(z + 1))', 'if (i != 7) row.walk = (row.walk ^ U(z + 1))'),
 ('the track of positions stands still', 'row.walk = (row.walk ^ U(z + 1)) * 1099511628211ULL;', 'row.walk = 7;'),
 ('the blind arm is said to learn', 'row.learned += arm.layout != Blind;', 'row.learned++;'),
 ('matched arm: wrong reach', '{"own-near-16-2", false, Near, 16, 2, 0}', '{"own-near-16-2", false, Near, 16, 3, 0}'),
 ('matched arm: others weigh full', '{"all-near-8-3", true, Near, 8, 3, .5}', '{"all-near-8-3", true, Near, 8, 3, 1}'),
 ('matched arm: does not listen', '{"all-near-8-3", true, Near, 8, 3, .5}', '{"all-near-8-3", false, Near, 8, 3, .5}'),
 ('matched arm: wrong strength', '{"own-told-16", false, Told, 16, 0, 0}', '{"own-told-16", false, Told, 8, 0, 0}'),
 ('one seed too many', 's < first + count; s += parts) for (int b', 's <= first + count; s += parts) for (int b'),
]
def build(folder, source, name, hand=False):
    open(os.path.join(folder, 'search7.cpp'), 'w').write(source); open(os.path.join(folder, 'hand7.cpp'), 'w').write(HAND); out = os.path.join(folder, name)
    p = subprocess.run(['g++', '-O2', '-std=c++17', os.path.join(folder, 'hand7.cpp' if hand else 'search7.cpp'), '-o', out], capture_output=True, text=True)
    return out if p.returncode == 0 else None
SEEDS = [72600000, 72600001]
PICK = lambda r: (r['borders'], r['condition']) in {('hidden', '30'), ('hidden', 'burst30'), ('blobs', '30')} and r['arm'] in ('blind', 'own-near', 'all-learned', 'all-near', 'own-plain', 'all-told', 'own-near-16-2', 'all-near-8-3', 'own-told-16')
def one(fault):
    name, old, new = fault
    source = SOURCE
    for a, b in zip([old] if isinstance(old, str) else old, [new] if isinstance(new, str) else new):
        if source.count(a) != 1: return name, 'NOT PLANTED: text found %d times' % source.count(a), None
        source = source.replace(a, b)
    with tempfile.TemporaryDirectory() as d:
        sim, hand = build(d, source, 'sim'), build(d, source, 'hand', True)
        if not sim or not hand: return name, 'NOT PLANTED: does not compile', None
        by = []
        if subprocess.run([hand], capture_output=True).returncode: by.append('hand')
        p = subprocess.run([sim, str(SEEDS[0]), '2', '0', '1'], capture_output=True, text=True)
        rows = list(csv.DictReader(io.StringIO(p.stdout)))
        if p.returncode: by.append('runner')
        else:
            if score7.gates(rows, SEEDS)[1]: by.append('gates')
            if p.stdout != KNOWN: by.append('known rows')
            n, bad = reference7.compare(rows, {SEEDS[0]}, PICK, SECOND)
            if bad or not n: by.append('second version')
    return name, ', '.join(by) or 'MISSED', by
if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        KNOWN = subprocess.run([build(d, SOURCE, 'sim'), str(SEEDS[0]), '2', '0', '1'], capture_output=True, text=True).stdout
    SECOND = {}; reference7.compare(csv.DictReader(io.StringIO(KNOWN)), {SEEDS[0]}, PICK, SECOND)  # played once; the second version does not depend on the fault
    clean = one(('no fault', 'int neighbour(int z, int way) {', 'int neighbour(int z, int way) { '))
    print('no fault planted: %s' % ('nothing noticed, as it should be' if clean[2] == [] else clean[1])); ok = clean[2] == []
    with ProcessPoolExecutor(4) as pool: results = list(pool.map(one, FAULTS))
    for name, text, by in results: print('%-42s %s' % (name, text)); ok &= bool(by)
    good = [r for r in results if r[2]]
    print('%d of %d faults noticed; without the known rows and the second version: %d' % (len(good), len(FAULTS), sum(bool({'hand', 'gates', 'runner'} & set(r[2])) for r in good)))
    sys.exit(not ok)
