"""ChatGPT prospective regression tests: published known rows only, no simulator."""
import csv, copy, pathlib
import score7

def check(ok, name):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok: raise AssertionError(name)

def edit(b, q, a, **changes):
    out = copy.deepcopy(rows)
    r = next(r for r in out if (r['borders'],r['condition'],r['arm'],r['seed']) == (b,q,a,'72600000'))
    r.update({k: str(v) for k,v in changes.items()})
    return out

with open(pathlib.Path(__file__).with_name('known_rows.csv'), newline='') as f:
    rows = list(csv.DictReader(f))
seeds = [72600000, 72600001]
check(len(rows) == 312 and not score7.gates(rows,seeds)[1], '312 known rows pass')
r = next(r for r in rows if (r['borders'], r['condition'], r['arm'], r['seed']) == ('hidden','30','all-near','72600000'))
check(bool(score7.gates(edit('hidden','30','all-near', heard=1000000, learned=1000000+int(r['sent'])), seeds)[1]), 'impossible heard rejected')
check(bool(score7.gates(edit('hidden','30','all-near',touched=0),seeds)[1]), 'zero claimed counter work rejected')
check(bool(score7.gates(edit('hidden','30','own-near',expected=0),seeds)[1]), 'zero expected finds on visited map rejected')
r = next(r for r in rows if (r['borders'],r['condition'],r['arm'],r['seed']) == ('hidden','100','all-one','72600000'))
check(bool(score7.gates(edit('hidden','100','all-one',finds=int(r['finds'])+1),seeds)[1]), 'twin counts inconsistent despite same hash rejected')
check(bool(score7.gates(edit('hidden','30','all-near',path=2**64),seeds)[1]), 'path overflow rejected')
check(bool(score7.gates(edit('hidden','30','blind',touched=1),seeds)[1]), 'blind cannot claim learner counter operations')
s1 = next(c for c in score7.CONTRASTS if c[0] == 'S1')
check(s1[2:] == (('hidden','30','own-near'),('hidden','100','own-near'),'above',score7.USEFUL), 'same layout and strength in S1')
# Existing path hash includes hits. Its cross-border equality is not valid.
# This remaining gap should NOT be reported as fixed by stricter row totals.
check(not score7.gates(edit('hidden','30','blind',path=0),seeds)[1], 'known limitation: blind path-only corruption remains undetected')
print('8 positive checks plus 1 known-gap assertion; no missions run')
