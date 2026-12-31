# SKN-EPISTEMIC-001 Revision 1: development results of the primary engine

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. Human review so far: none.
**Label: SELF-TESTED, development only.** Seeds 0 to 19. No registered verdict exists, and confirmation is on hold.

## What went wrong or could be wrong, first

1. **Five of my 14 predictions failed.** I expected blind adoption (A1, A2) to beat the gate. It did not: A1 came out below even A0.
   I also put the advantage of A5 four times too high, and all fitness levels too high.
2. **Revision 1 cannot test its own question yet.** See "the design problem" below. That blocks the freeze.
3. **The same author wrote the engine, the second checker and the planted faults.** Agreement among them is not independent validation.
4. **My predictions were not blind.** I had read Gemini's and ChatGPT's forecasts first.
5. **The fault tests gave me a hint.** Their coverage line shows how often the gate refused on constructed tapes. I saw it after the predictions were fixed.
6. BCa, the beacon and git-lock checks and the correlated-sensor suite are not tested or not built (STAND_INS.md).

## Raw output

```
arm  mean F-bar  sd over worlds
A0   0.5553      0.0108
A1   0.5476      0.0148
A2   0.5549      0.0149
A3   0.5567      0.0111
A4   0.5588      0.0115
A5   0.5635      0.0126

contrast        mean      sd       half-width expected at n = 100
A3-A1        +0.0091   0.0123   0.0040   worlds above zero: 16 of 20
A3-A2        +0.0018   0.0104   0.0034   worlds above zero: 12 of 20
A3-A5        -0.0068   0.0080   0.0026   worlds above zero: 3 of 20
A4-A3        +0.0021   0.0020   0.0007   worlds above zero: 18 of 20
A3-A0        +0.0014   0.0043   0.0014   worlds above zero: 10 of 20
interaction  -0.0052   0.0123   0.0040   worlds above zero: 8 of 20
A5-A1        +0.0159   0.0087   0.0028   worlds above zero: 20 of 20
A5-A0        +0.0082   0.0081   0.0026   worlds above zero: 19 of 20

A3 gate: refused 681 of 720 = 0.946
A3 chosen claims from a glitched reading: 677 of 720 = 0.940
A3 chosen claim minus truth: mean +0.360
true value of refused states: mean 0.535; below 0.500: 203 of 681
true value of allowed states: mean 0.638
A3 packets: fresh+accurate, old+accurate, fresh+inaccurate, old+inaccurate = 0.307, 0.019, 0.446, 0.228
share of agent-steps after burn-in whose stored value is more than 0.04 too high: A0 0.632, A1 0.735, A2 0.718, A3 0.632, A4 0.631, A5 0.631

diagnostic p_glitch = 0: A3 refused 243 of 720 = 0.338
  A0 0.6091  A1 0.6266  A2 0.6320  A3 0.6304  A4 0.6314  A5 0.6354
  A3-A0 +0.0213 sd 0.0087
  A3-A5 -0.0050 sd 0.0081
  A3-A1 +0.0038 sd 0.0106
  A5-A0 +0.0263 sd 0.0117

predictions
D1   +0.9458  HELD
D2   +0.9403  HELD
D3   +0.0014  HELD
D4   +0.0068  REFUTED
D5   +0.0091  REFUTED
D6   +0.0018  REFUTED
D7   +0.0021  HELD
D8   -0.0052  HELD
D9   A5  HELD
D10  +0.0159  HELD
D11  +0.0187  REFUTED
D12  +0.5553  REFUTED
D13  +0.3375  HELD
D14  +0.0213  HELD
9 of 14 held
```

After seeing that, I counted one more thing (`posthoc.py`, no prediction attached):

```
A1 replacements 720  at least one accurate offer 0.654  chosen offer accurate 0.017  best true state on offer 0.619  state chosen 0.531  quadrants 0.263 0.013 0.370 0.353
A2 replacements 720  at least one accurate offer 0.665  chosen offer accurate 0.158  best true state on offer 0.622  state chosen 0.553  quadrants 0.270 0.019 0.416 0.296
A3 replacements 720  at least one accurate offer 0.722  chosen offer accurate 0.042  best true state on offer 0.627  state chosen 0.540  quadrants 0.307 0.019 0.446 0.228
A4 replacements 720  at least one accurate offer 0.729  chosen offer accurate 0.161  best true state on offer 0.629  state chosen 0.552  quadrants 0.309 0.019 0.445 0.227
A5 replacements 720  at least one accurate offer 0.721  chosen offer accurate 0.046  best true state on offer 0.630  state chosen 0.544  quadrants 0.310 0.018 0.444 0.227
```

## The design problem

In 94.6% of its 720 checks the A3 gate refuses (681). The gate is not at fault. In Revision 1 a newcomer takes the **highest** claim it hears.
A glitch replaces 12% of readings with a uniform number, and an agent keeps such a number for up to 25 stagnant steps when it is high.
So 94.0% of the chosen claims came from a glitched reading, on average 0.360 above the truth. An accurate claim was on offer in 72.2% of the
replacements, and the newcomer chose an accurate one in 4.2%.

Two consequences:
- A3 is A0 with one lost step (difference +0.0014). The gate never gets a fair trial.
- "Old but accurate" knowledge, the case the study is about, is 1.9% of the packets in A3. Revision 1's own rule wants at least 5% (P7).

With glitches switched off and nothing else changed, the gate refuses 33.8% and A3 beats A0 by 0.0213. So the mechanism can work.

**If the spread stays the same on 100 worlds**, the intervals would come out roughly as: P1 undecided, P2 refuted, P3 supported, P4 supported,
P5 refuted, P6 close to its bound. Running the confirmation now would mostly measure the selection rule.

## What this shows and does not show

- Shows, for these 20 worlds and this engine: A5, the simplest rival, has the highest mean (best in 11 of 20), and blind adoption (A1) is below a blank start (A0) in 16 of 20, by 0.0077 on average.
- Does not show that verification is useless, that old knowledge is useless, or anything about real agents, language models or robots.
- Says nothing about security. Every packet in the main runs is genuine.

## Ways forward (each one changes the specification, so each is Chad's decision)

1. **Name the selection rule as part of the question.** Keep Revision 1 and state plainly that it tests "take the highest claim, then check".
2. **Give the gate a fair trial.** After a refusal the newcomer checks the next-highest claim on its next step, up to all neighbours, before it draws a blank state.
   My suggestion, because it keeps noise, budget and arms as they are and is what a careful newcomer would do. Nothing of it has been run.
3. **Make glitches rarer.** Simple, but it removes the problem the gate is meant to solve.

Whichever is chosen: new predictions first, then development seeds, then a freeze.

## Next, not run

The comparison with ChatGPT's separate engine, on the same tapes, trace by trace.
