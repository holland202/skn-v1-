# SKN-DIVERSITY-004

Across 256 matched seeds, varying the timing of a single reversal changed the personal-minus-recent gap by −0.38 finds (adjusted interval −5.86 to +5.09). No evidence of the predicted timing advantage. With three reversals, recent beat full history by 16.10 and personal beat reversed feedback by 9.54. Five predictions unresolved, including personal vs recent and GPT off vs on. Keep recent Mapper as the benchmark.

Simulation only. ChatGPT, owner-assigned. No production policy changes.

See PLAN.md (6a0a00c) for predictions and arm codes. From this directory in a fresh checkout run `python run.py > results.txt` to regenerate both outputs. Python 3.12.16, g++ 14.2.0. Uses hash-checked diversity-001 inputs and #20 policies. The GPT condition reads cached model probabilities. No weights update.

Raw times count completed ticks. 160 means no further reversal. Second counts finds in ticks 81–160 regardless of change times. Mixed counts ticks with different estimator choices, including forced moves. Fast denotes recent Mapper. All 1,024 fixed baseline fingerprints matched the reference build. First 20 ticks matched across schedules, first seed reset checks passed and separate JS arithmetic reproduced all intervals. Same-author checks only.

Agents cannot see change times but all terrain rates reverse globally. This leaves local changes, gradual drift and device performance untested. Unresolved intervals do not imply equivalence.

SHA-256
```
6cf2af6f1b2cc7317467215b278ec9b01c0e7a78c32afbdd14d7fa561e00792e  run.py
4c8d4c95072b19e20bc4e2620a873496799fd1827e43978c8352418e10a20c5a  raw.csv
d2957251adab07406cc6c7fc63f5fa1999531e294c7185c2966db10bd1876a22  results.txt
```
