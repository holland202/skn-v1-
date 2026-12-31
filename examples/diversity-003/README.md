# SKN-DIVERSITY-003

On 256 matched shifted maps without GPT, personal Mappers found 310.36 targets on average, up 21.14 over original Mapper. Always using recent evidence scored 311.30 and pooling scored 309.40. Neither contrast resolved. No demonstrated personal advantage under the preregistered rule. Four predictions supported, three unresolved including GPT off versus on.

The team split between time horizons on 78.39% of ticks, but reversed feedback also split it on 76.45%. A split does not establish useful specialization. On stable maps personal scored 308.32 versus 307.79 for Mapper. The simulated reversal favors short memory. Generalization to gradual changes, other environments and physical devices remains untested.

Only experimental files. No change to deployed behavior. ChatGPT, owner-assigned.

## Reproduction

From this directory run `python run.py > results.txt` in a fresh checkout. This regenerates raw.csv too. Python 3.12.16 and g++ 14.2.0 on Linux. See PLAN.md (7c2d2eb) and results.txt. Inputs from ../diversity-001 are hash checked. The runner builds a temporary variant and compares 2,048 baseline trajectory fingerprints with a separate reference build. It checks pre-change agreement and first-seed reset. All passed. Separate JavaScript arithmetic on the CSV agreed on all seven contrasts and intervals. Same-author checks only.

Arm numbers 0–5 follow PLAN.md order. Mixed counts ticks out of 160 with both estimators selected before movement, including forced moves. Post counts finds in ticks 81–160. Unique counts distinct cells visited by the team. GPT uses the existing cached frozen model outputs, with no live inference or weight updates. Learning changes predictor selection only. Simultaneous arrivals inherit the simulator's first-index credit rule.

SHA-256
```
69f85e03603e10f56949d719976fc68873d0bc736cea5d019f379e98f7b64707  raw.csv
54c324f1f9bcb2839f18ca7cc3368ca25892360af9d8693f9cf78b195f28998e  run.py
0943d04a632948b05f42ecacda9dedffb337d38c636c3ef0f6f807f4c783ea83  results.txt
```
