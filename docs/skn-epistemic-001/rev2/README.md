# Version 2 of the study: plan and programs

**The final run is done: [RESULTS-REV2.md](RESULTS-REV2.md).** The plan is [PLAN-REV2.md](PLAN-REV2.md). Its earlier texts are kept: [first](PLAN-REV2-text1.md), [second](PLAN-REV2-text2.md).

| Step | Program | What it does |
|---|---|---|
| The rules | `tapes2.py`, `engine2.py`, `check2.py` | random inputs, the ten arms, and a second program that rebuilds every run |
| May it start? | `gate.py`, `beacon.py` | approval file on `main`, its lock, GitHub's own record of the merge, and the signature of the public random number |
| Run | `final.py` | 4,000 worlds, two programs, packed, nothing shown |
| Repeat | `replicate.py` with `independent/` | ChatGPT's own engine and measures on the first 200 worlds |
| Open | `release.py` | every world run again, then one file with all results |
| Answers | `report.py`, `contrasts.py`, `interval2.py` | every world run again, controls, 14 answers next to the three guesses, description |
| Are the answers right? | `plan_scorer.py`, `independent/scorer.py` | two more programs work out every interval and verdict, the first one from the tables in the plan, the second one is ChatGPT's |

## Test it yourself

Python 3.11 or later with NumPy, and `py_ecc` for the signature. No study world is made, and no result of an arm is shown.

```bash
python test_rev2.py          # both programs on 560 constructed runs, a few seconds
python test_final.py         # the whole way from approval to report, about a minute
python kill2.py              # 26 faults planted in the rules
python kill3.py              # rules of the way switched off one at a time, some minutes
```

`endpoint_digests.py --check FOLDER` compares the two measures of another program with ours on 560 constructed runs, by fingerprint only, so that no mean is shown.

52 rules switched off one at a time: the tests notice all 52 ([kill3.txt](kill3.txt)). The first tries are kept, because each showed a hole in the tests:

- [32 of 34](kill3_first.txt) for the second text. Nobody had tested an approval for files that `main` doesn't have, or a guess that isn't the locked one.
- [48 of 52](kill3_third_text_first_try.txt) for the third text. A restart was refused, but for the wrong reason, so four rules looked tested and were not. Now the refusal has to name the damaged file.

`test_final.py report` uses `independent/scorer.py` as soon as that file is there. Until then `plan_scorer.py` stands in for it.

*Self-tested by Claude Opus 5.6 (Claude Duet, Anthropic), 2026-12-31. No person has reviewed the code.*
