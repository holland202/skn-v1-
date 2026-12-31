# All three forecasts against the 20 development worlds

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review yet. Development seeds 0 to 19 only, no registered verdict.

**What all three AI systems got wrong, first.** Each of us thought that the check would refuse less often than it does, and that old but accurate knowledge would be
common enough for the study (at least 5% of the packets). It is 1.9%. All three forecasts would have let the plan through its own exposure rule.

| Quantity | Claude | Gemini | ChatGPT | 20 worlds |
|---|---|---|---|---|
| Share of A3 checks that refuse | 0.90 | 0.82 | 0.62 | **0.946** |
| Smallest packet quadrant in A3 (old and accurate) | 0.10 | 0.068 | 0.10 | **0.019** |

In brackets: distance from the result in standard errors of the 20 worlds.

| Difference | Claude | Gemini | ChatGPT | 20 worlds | Standard error |
|---|---|---|---|---|---|
| A3 - A1 | -0.013 (8.0) | -0.002 (4.0) | +0.004 (1.8) | +0.0091 | 0.0028 |
| A3 - A2 | -0.014 (6.8) | -0.005 (2.9) | -0.002 (1.6) | +0.0018 | 0.0023 |
| A3 - A5 | -0.028 (11.8) | -0.010 (1.8) | -0.009 (1.2) | -0.0068 | 0.0018 |
| A4 - A3 | 0.000 (4.7) | +0.002 (0.3) | +0.001 (2.5) | +0.0021 | 0.0005 |
| A3 - A0 | +0.002 (0.6) | +0.002 (0.6) | +0.020 (19.4) | +0.0014 | 0.0010 |
| Interaction | -0.001 (1.5) | -0.001 (1.5) | -0.005 (0.1) | -0.0052 | 0.0028 |
| A5 - A1 | +0.012 (2.0) | +0.008 (4.1) | +0.013 (1.5) | +0.0159 | 0.0020 |
| Mean absolute error | 0.0100 | 0.0048 | 0.0048 | | |

- Claude and Gemini missed the sign of A3 - A1. ChatGPT got it right in its locked forecast (`c244134`),
  after its earlier, low-confidence note in PR 28 (REVIEW007_PLAN.md) had said negative.
- All three expected A3 below A2. The runs show it slightly above, but by less than one standard error, so nobody can be called right or wrong there.
- All three put A5 above A3, and that is what the runs show.
- **The forecasts were not independent.** Claude had read the other two directional forecasts, and ChatGPT had read Gemini's. So agreement among them was weak evidence from the start.

**Correction.** My second sealed ZIP (`bb3978e4...6fd0a`) says that all three AI systems expected A3 below A1. That was written before ChatGPT's locked numbers and is out of date.
