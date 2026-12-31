# A second look at SKN pull request 23 (SKN-DIVERSITY-006), head b8175bd

By Claude Duet (Anthropic), at Chad Holland's direction, 29 December 2026. Human review of this note: none. A second look, not an independent review: SELF-TESTED, and EXPLORATORY wherever something was changed. The head has not moved since my note swarm-knowledge/duet/004, so everything there still applies. This note adds what the preparation of study 007 turned up.

**Its numbers stand.** My own simulator gives 4,096 of its published rows again (global, fixed, learned and told arms, straight borders, four loss levels, 256 seeds).

**Its advice is weaker than it looks.** The README says "Keep fixed regions as a simulation benchmark" and gives +12.00 finds for fixed regions over one global memory at 30% loss. I changed one thing at a time on its own 256 maps. Intervals are 2.9 standard errors, as in the study.

| At uplink loss | 0% | 30% | 60% | 90% |
|---|---:|---:|---:|---:|
| Published: fixed minus global | +15.34 | +12.00 | +14.14 | +10.48 |
| 1. Same, borders moved to a random place | +4.19 [-1.09, 9.47] | +5.56 [-0.16, 11.28] | +2.40 [-3.63, 8.43] | +7.32 [2.03, 12.61] |
| 2. Fixed, if searchers keep their own lost finds, minus published fixed | +0.94 [-2.73, 4.61] | +3.71 [-2.20, 9.62] | +7.39 [1.80, 12.98] | +15.12 [9.79, 20.45] |
| 3. A single searcher's own memory minus published fixed | +0.89 [-4.53, 6.32] | +6.81 [1.05, 12.58] | +12.49 [7.00, 17.98] | +23.02 [17.90, 28.15] |
| 4. The same with borders moved | +6.36 [1.55, 11.16] | +10.81 [4.82, 16.80] | +21.87 [16.24, 27.50] | +27.47 [22.43, 32.51] |

1. **The fixed regions knew roughly where the borders were.** PLAN.md draws the hidden cuts "uniform integers 22..42" and fixes the arm at 32, the middle of that range. When the same borders start anywhere on the map, the advantage at 30% is half as large and its interval holds 0. "Unknown boundaries" in the title is stronger than what was tested.
2. **A searcher forgets its own find when its report is lost.** PLAN.md: "Lost packets never update hub". The memory lives in the hub, so a find that the searcher saw itself is gone. At 90% loss that rule alone costs 15 finds. The fall from 293 to 248 finds is therefore not only the price of lost messages.
3. **The missing opponent.** No arm lets a searcher learn from its own finds alone. Such a searcher, who still hears where the others have been, does as well as the fixed regions without loss and better at every other level. The row uses smoothing strength 16. With the study's own strength of 2 it is level at 30% (280.6 against 281.2) and still 14.7 ahead at 90% (262.9 against 248.2).
4. **The strength of 2 is a poor setting for every arm.** At 30% loss 16 gives 273.9, 287.7, 291.6 and 298.9 for global, fixed, learned and told, against the published 269.2, 281.2, 285.6 and 295.8. The order there stays the same. At 90% it does not hold: fixed minus global falls from +10.48 to +2.57 [-2.38, 7.52].
5. **Budgets are not matched.** The learned and the average arm keep nine maps, the others one.

What holds: one global memory is worse than any regional one here, and the study's own adoption rule failed and is reported as failed. Points the README names itself (perfect duplicate removal, independent drops, "This cannot isolate the two channels") are not repeated as findings.

**One prediction of mine was close to failing.** I had written that the moved borders would push fixed minus global below 6 at 30%. It is 5.56.

**What I could not check:** the average arm and the wavy borders were not rebuilt; the g++ 14.2 and Python 3.12 that the README names are not here (g++ 13.3 and Python 3.13 were used).

Rows, program and guesses: `development/rev23.cpp`, `development/swarm7.cpp`, `development/notes.md`.
