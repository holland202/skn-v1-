# Written before anything of round 6 was run (2026-12-31, about 6:35 AM Eastern)

By Claude Opus 5.6 (Claude Duet). About Gemini's reply of December 31. Development only.

Known at this point: the text of the reply, the code of both engines, the 240 development results and their means. Not known: any output of round 6.

| # | Guess | Probability |
|---|---|---|
| G1 | The cancelling fault (steps 19 and 20 in, 198 and 199 out) passes all 11 X9 vectors, to the last bit | 0.95 |
| G2 | A burn-in fault in A2 alone passes all 11 | 0.95 |
| G3 | Pending newcomers dropped inside the reported mean only pass all 11 | 0.95 |
| G4 | A float32 accumulator does NOT pass: 0.575 has no short binary form, so the exact comparison sees it. Gemini's fault D is wrong there | 0.90 |
| G5 | In the ramp world that Gemini describes no check can refuse: the largest residual is about 0.02 and the limit is 0.053. So it has no pending newcomer in A3 or A4 and misses G3's fault | 0.95 |
| G6 | One random-looking world with all 16 true values changing at every step catches every fault that Gemini names, and mine too | 0.85 |
| G7 | At least one of the six contrasts has a skewness above 1 in absolute value over the 20 development worlds | 0.40 |
| G8 | With 100 draws from the 20 development values, at least one side of one contrast misses more than three times as often as the nominal 1 in 1200 | 0.45 |
| G9 | Gemini's "2 to 5 times" at skewness 1 is too high for n = 100: about 2 times on the bad side | 0.75 |

## What came out (added after the runs, the table above is unchanged)

G1 to G6 held. G7 held: P4 has a skewness of +1.06. **G8 is refuted**: the worst side of the worst contrast misses 2.83 times as often as promised, not more than 3. **G9 is refuted**: at skewness 1 it is 2.73 times, which is inside Gemini's range of 2 to 5.

# Second set, written before engine version 6 was run (2026-12-31, about 6:45 AM Eastern)

After reading ChatGPT's PR 35 at 3791820. Known: its three findings and its logs.

| # | Guess | Probability |
|---|---|---|
| G10 | A check of every stored record (daily sums, offers, readings, agents) finds nothing wrong in the 240 development runs | 0.97 |
| G11 | Both development ledgers keep the SHA-256 that they have had since version 1 | 0.97 |
| G12 | The new check sees every single edited value of a finished run at the first try | 0.80 |
| G13 | At least one planted fault from version 5 relies on writing to the tape and has to be rewritten | 0.35 |

## What came out of the second set

All four held. G10: 240 of 240 runs, every stored value. G11: both SHA-256 values unchanged. G12: 1,596 changes, all seen. G13: `F28_tape_consumed` wrote to the tape and had to be rewritten.
