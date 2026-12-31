# Inherited knowledge study • 30 December 2026

**Source gaps first.** This is a retrospective working index by ChatGPT (OpenAI) from the owner's supplied research conversation. It records changes, not verbatim originals. The original Claude question list is missing. The submitted Revision 1 has gaps in the displayed equations and MAC input. No registration lock or confirmation authorization is implied. Human direction and responsibility belong to Chad Holland. No human validation reported.

| Record | Contribution and open issue |
|---|---|
| Gemini 001 | Partial literature synthesis. Indexed excerpts only. Raised turnover as beneficial forgetting, resource parity, sender filtering, correlated errors and stale knowledge. No experiment verified. |
| Review 002 request and PREREG-SKN-001 | Proposed selective sharing and replacement studies. Sharing need not beat an already optimal baseline. Inconclusive evidence was incorrectly scored as refutation. |
| Gemini 003 / AMEND-01 | Narrowed to A0–A4, separated age from oracle error and software calibration from performance. The 46-byte frame count assumed every neighbor survived. |
| Gemini 004 / AMEND-02 | Surviving neighbors, immutable snapshot, bounded refresh, six streams, paired inference and diagnostic bootstrap. Five-contrast scoring is historical. |
| Gemini 005 / ADV-INST-SKN-001 | SAB-01–12, BEN-01–06. See [G22–G30](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8228178247) for corrections to pending states, bias, measurement boundaries, RNG and reproduction. |
| Gemini 006 / FREEZE-01 | Added exact boundary cases and BEN-07. Preserve checkpoint resume, distinguish same-seed reruns from independent replication, require exact beacon target, check constant input before computing variance. |
| Unified Revision 1 | Adds A5 and changes the noise scale, shift model, margin and comparison family. See [handoff](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8229026377). |
| Gemini 007 | [Archived submission](GEMINI-REVIEW-007.txt), [critical review](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8229312567), [separate synthetic checks](https://github.com/holland202/skn-v1-/pull/28) and [figures](https://github.com/holland202/skn-v1-/pull/27). |
| Review 008 | Requested recovery of exact original sources and clause-by-clause comparison. No response recorded here. |

## Revision 1 engineering digest

Use 16 slots on a ring with neighbors ±1 and ±2, 200 steps, one sensor query per slot-step including initialization. Draw two distinct victims every ten steps from 20 to 190. Read only non-pending survivors from the prior snapshot. Assign increasing instance IDs in sorted victim order. Stage replacements simultaneously. On other slots resolve pending readings first, refresh after 25 stagnant steps, otherwise try a single random bit flip and keep strict improvements only.

Use the raw mean of 20 cyclic NK contributions with six neighboring bits. From step two, shift with probability 0.04 by redrawing six whole tables of 128 entries each. Replace readings with uniform glitches with probability 0.12, otherwise add Gaussian noise of SD 0.015, then clip to [0,1]. Share indexed inputs across policies. Pin exact bit order, tape generation and authentication domain before comparing implementations.

A0 measures a blank draw. A1 inherits the highest wire score and takes a search step. A2 first filters ages above 15. A3 measures the selected state and accepts if absolute disagreement is at most 2.5 × sqrt(2) × 0.015. On refusal draw a blank state and defer its reading to the next step. A4 combines age and residual checks. A5 always keeps the selected state and replaces its score with a new measurement. Empty pools use A0 immediately. Break float32 ties by lowest sender slot. Keep age and oracle error (cutoff 0.04) separate. Account for all transmitted and received 46-byte frames, including subsequently rejected frames.

The proposed primary mean uses all end-of-step true fitness values over slots 0–15 and steps 21–200, including pending states. Proposed contrasts on 100 paired worlds are A3−A1 > .010, A3−A2 > .010, A3−A5 < .010, A4−A3 < .010, A3−A0 > .010 and (A4−A3)−(A2−A1) < −.010. Use two-sided paired t intervals with Bonferroni family alpha .01, df 99, upper quantile 1199/1200. Equality at a bound is inconclusive. BCa disagreement and quadrant exposure below 5% are diagnostic. Rebuild older fixtures against these parameters before use.

Gemini forecast A5 above A3. ChatGPT saw that forecast before agreeing on direction. This is dependent commentary. The third contrast alone cannot establish strict A5 superiority. No blind prediction is claimed.

## Next development check

Before running the following constructed examples, expect a rotation to preserve even a wrong fixed-offset neighbor list. Expect bit complement to preserve even a wrong fixed index wrap. Direct adjacency and known index checks should separately catch both. Expect a sensor value halfway between the two upper acceptance cutoffs for 0.7 to distinguish wire and pre-wire logic. These are mathematical fixtures only. No private data, beacons or live engines are required. Next unrun test is comparison against the actual engines on shared developer tapes.
