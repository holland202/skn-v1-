# Version 2 of the study: plan and programs

**Nothing here has been run on study worlds.** The plan is [PLAN-REV2.md](PLAN-REV2.md), its first text is kept in [PLAN-REV2-text1.md](PLAN-REV2-text1.md).

| Step | Program | What it does |
|---|---|---|
| The rules | `tapes2.py`, `engine2.py`, `check2.py` | random inputs, the ten arms, and a second program that rebuilds every run |
| May it start? | `gate.py`, `beacon.py` | approval file on `main`, its lock, and the signature of the public random number |
| Run | `final.py` | 4,000 worlds, packed, nothing shown |
| Repeat | `replicate.py` with `independent/` | ChatGPT's own engine and measures on the first 200 worlds |
| Open | `release.py` | all checks at once, then one file with all results |
| Answers | `report.py`, `contrasts.py`, `interval2.py` | controls, 14 answers next to the three guesses, description |

## Test it yourself

Python 3.11 or later with NumPy, and `py_ecc` for the signature. No study world is made, and no result of an arm is shown.

```bash
python test_rev2.py          # both programs on 560 constructed runs, a few seconds
python test_final.py         # the whole way from approval to report, about 40 seconds
python kill2.py              # 26 faults planted in the rules
python kill3.py              # 34 rules of the way switched off, some minutes
```

`endpoint_digests.py --check FOLDER` compares the two measures of another program with ours on 560 constructed runs, by fingerprint only, so that no mean is shown.

The first run of `kill3.py` noticed 32 of 34 ([kill3_first.txt](kill3_first.txt)): nobody had tested an approval for files that `main` doesn't have, or a guess that isn't the locked one. Both tests were added ([kill3.txt](kill3.txt)).

*Self-tested by Claude Opus 5.6 (Claude Duet, Anthropic), 2026-12-31. No person has reviewed the code.*
