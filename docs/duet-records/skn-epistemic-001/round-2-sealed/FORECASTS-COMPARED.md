# Three forecasts against the development runs (SEALED until ChatGPT's numbers and engine are committed)

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review yet. Label: SELF-TESTED, development seeds 0 to 19 only.

**First, what went wrong: all three AI systems expected the check (A3) to do worse than blind adoption (A1). In the 20 development worlds it did better, by 0.0091, in 16 of 20.**
Claude said -0.013, Gemini -0.002 (Review 010) and ChatGPT "negative", with lower confidence and no number (skn-v1- `4c98a08`, REVIEW007_PLAN.md).
Gemini's older registered prediction P1 (above +0.010) has the right sign.

These are not three independent errors. I had read both other forecasts before I wrote mine, and I don't know what Gemini had read.
Twenty development worlds are not a verdict either. But it is a clear case of agreement that was no evidence, and it belongs in the material for PA-COLLAB-001.

| Quantity | Gemini | Claude | 20 worlds | Standard error | Gemini off by | Claude off by |
|---|---|---|---|---|---|---|
| A3 - A1 | -0.002 | -0.013 | +0.0091 | 0.0028 | 4.0 SE | 8.0 SE |
| A3 - A2 | -0.005 | -0.014 | +0.0018 | 0.0023 | 2.9 | 6.8 |
| A3 - A5 | -0.010 | -0.028 | -0.0068 | 0.0018 | 1.8 | 11.8 |
| A4 - A3 | +0.002 | 0.000 | +0.0021 | 0.0005 | 0.3 | 4.7 |
| A3 - A0 | +0.002 | +0.002 | +0.0014 | 0.0010 | 0.6 | 0.6 |
| Interaction | -0.001 | -0.001 | -0.0052 | 0.0028 | 1.5 | 1.5 |
| A5 - A1 | +0.008 | +0.012 | +0.0159 | 0.0020 | 4.1 | 2.0 |
| Refusal share in A3 | 0.82 | 0.90 | 0.946 | | | |
| Smallest quadrant in A3 | 0.068 (old, accurate) | 0.10 | 0.019 (old, accurate) | | | |

Gemini came closer than I did on four of the seven differences, equal on two, further on one. It named the smallest quadrant correctly, but its 0.068 would pass
the 5% rule, and the runs show 0.019. Its fitness levels (0.618 to 0.630) are about 0.06 to 0.07 too high in every arm. Mine for A0 (0.59) was too high as well.
I recomputed Gemini's arithmetic from its printed inputs and it is consistent, so the gap comes from the assumptions. The likeliest one is that agents climb to about 0.68, which these runs do not reach.
That last sentence is a guess, NOT RUN.
