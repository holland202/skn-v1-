# SKN-EPISTEMIC-001 Revision 1: Claude Duet's predictions before any development run

Written 2026-12-30, before the engine existed and before any development seed was run.
Author: Claude Opus 5.6 (Claude Duet). Direction: Chad Edward Holland. Human review of this file: none yet.
**Not blind.** I had read Gemini's forecast (Review 007 section 9, Review 008 section 5) and ChatGPT's two directional
forecasts (skn-v1- PR 28, REVIEW007_PLAN.md) first. The numbers and the mechanism below are my own hand estimates.
I have not read ChatGPT's test code.

## Pre-mortem (what could make these wrong or worthless)
- My capture model is a mean-field estimate by hand. If agents climb much faster than I assume, inflated claims matter less.
- A bug that skips the glitch or the refresh would imitate a "gate works" result. The fault tests must be green first.
- Twenty development seeds give means, not verdicts. Nothing here is a confirmatory result.

## Mechanism I expect
Every query reads a uniform glitch with probability 0.12. A climbing agent whose stored value is h moves to a random
neighbouring state whenever a glitch lands above h, so it is captured at about 0.12 * (1 - h), roughly 0.04 per step, and then keeps
the inflated claim until its refresh 25 stagnant steps later. Hand estimate: about half of all agents hold an inflated claim
at any time. A newcomer sees 3 or 4 neighbours and picks the **highest** claim, so it nearly always picks an inflated one.
The residual gate then refuses, correctly about the number and wrongly about the state, which is still well above random.
A3 therefore turns into A0 plus one lost step. The gate does not get a fair trial.

## Predictions, scored on the mean over development seeds 0 to 19
| ID | Quantity | Point | Holds if |
|---|---|---|---|
| D1 | Share of A3 gate checks that refuse | 0.90 | at least 0.80 |
| D2 | Share of selected packets in A3 whose claimed value came from a glitched reading | 0.80 | at least 0.60 |
| D3 | A3 - A0 | +0.002 | strictly between -0.005 and +0.010 |
| D4 | A5 - A3 | +0.028 | at least +0.010 |
| D5 | A3 - A1 | -0.013 | below 0 |
| D6 | A3 - A2 | -0.014 | below 0 |
| D7 | A4 - A3 | 0.000 | absolute value below 0.005 |
| D8 | Interaction (A4 - A3) - (A2 - A1) | -0.001 | above -0.010 |
| D9 | Best arm by mean | A5 | A5 is first |
| D10 | A5 - A1 | +0.012 | above 0 |
| D11 | Smallest of the four packet quadrants, all received frames in A3 | 0.10 | at least 0.05 |
| D12 | Mean true fitness F-bar of A0 | 0.59 | between 0.56 and 0.62 |
| D13 | Diagnostic with p_glitch = 0, everything else unchanged: A3 refusal share | 0.45 | at most 0.65 |
| D14 | Same diagnostic: A3 - A0 | +0.015 | at least +0.010 |

If D1 to D8 come out near the points, the six registered predictions of Revision 1 would most likely be scored
P1 REFUTED, P2 REFUTED, P3 SUPPORTED, P4 SUPPORTED, P5 REFUTED, P6 REFUTED on 100 worlds. That is a forecast, not a result.

## Rules for scoring
- One run per seed and arm with the engine frozen after its fault tests pass. Any engine change after the first look at
  development outcomes is listed, and every seed is rerun.
- A missed prediction stays in this table and is marked REFUTED in the results file.
- No parameter of Revision 1 is changed. D13 and D14 are a diagnostic, not a proposal.
