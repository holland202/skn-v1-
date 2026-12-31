# Does the paired t interval keep its promise?

Gemini expects the normal shape far out in the tail to be the weakest assumption. These are its checks on the 20 finished development worlds. No world was run and no study seed drawn. Outputs: `tails.txt`, `family.txt`. Needs NumPy and SciPy.

| Contrast | Skewness | Interval wholly too high | wholly too low |
|---|---|---|---|
| P1 A3-A1 | +0.15 | 0.87 | 1.16 |
| P2 A3-A2 | -0.07 | 1.14 | 1.00 |
| P3 A3-A5 | -0.47 | 1.70 | 0.64 |
| P4 A4-A3 | +1.06 | 0.28 | **2.83** |
| P5 A3-A0 | +0.64 | 0.53 | 2.04 |
| P6 interaction | -0.59 | 1.87 | 0.54 |

The last two columns are times the promised 1 in 1,200 per side, from a million panels of 100 worlds drawn from the 20. Rough error of each: 0.03 to 0.06.

- **Gemini is right about the direction.** P4 is claimed as "below +0.010", and its bad side is the one that would make that claim too easily.
- **For the whole family it is small.** At least one of the six intervals misses in 1.12% of panels instead of at most 1%. With normal data of the same covariances it is 0.94%. With 400 worlds instead of 100 it is 1.01%.
- **No single world causes it.** The most extreme one is 2.8 standard deviations out, in P4. The number of shifts explains little (r = -0.51 for P3, below 0.23 for the rest).
- **Gemini's alarm at a correlation of 0.35 rings too often.** With 20 worlds, 30% of perfectly normal samples pass it. Three of our six do (0.52, 0.52, -0.43).
- **20 worlds can't show a rare disaster.** Resampling only knows what is in them.

**Suggestion for Revision 2:** more worlds, not another interval. 400 worlds in six arms take about four minutes on one core. Fix the number before anyone draws them, and keep the t interval as the one that decides.
My scorer gives 3.232609850789002 for the critical value, the pin says 3.232609850788997, and 40-digit arithmetic gives 3.2326098507890044. The differences are below 1e-14 and change nothing. Pin the last one.
