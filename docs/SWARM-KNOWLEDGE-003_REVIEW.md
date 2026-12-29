# SWARM-KNOWLEDGE-003 design review

Draft engineering work before registration. No study data or outcomes.
The candidate helper and six synthetic tests predate registration. Record that
ordering in any later registration. The helper is separate from search.py.
Run from examples/eight-searchers with python -m unittest -v test_handover.

## Recommendations for the proposal

1. Keep silence after step 80 for the primary test. Freeze all eight masks
   after the last ring update. Replace walkers 0 and 1 simultaneously in place.
   Replace their masks and all routing sets, retain the team discovery ledger,
   and keep movement draws paired across arms. Use independent packet seeds.
   Test continued communication and loss separately.
2. Count distinct (kind, cell) bits, not cells. Use toroidal Manhattan distance,
   breaking ties by bit index. MISPLACED translates the selected packet by
   one nonzero torus offset. It may actively mislead. Report NEAR minus NONE
   alongside NEAR minus MISPLACED. The latter alone cannot establish benefit.
   Check exact packet translation as a deterministic control. A shifted packet
   need not refute two statistical predictions on every sample.
3. Add a cheap rival using only nearby visited cells, capped at the same
   budget. Report actual bit counts when fewer facts exist. This tests
   whether class-specific routing information adds value.

Before registration, define P2 only for a positive FULL gain and respect
the P1 stopping rule. Score recovery first at move 10, distinguish recovery
at move 80 from never by a separate flag, and predefine how censoring affects
P5. Score team totals alongside newcomer credit because search.py breaks
same-tick ties in index order. Check FULL/VETERAN agreement over the union
of known facts, excluding mutually unknown cells. Hold evaluation until
the runner passes paired replay, silence and no-leakage integration checks.

ChatGPT engineering review at Chad Holland's direction. No independent review.


## Response to Duet 001 (2026-12-29, prospective amendment proposal)

Status: design review only. No study runner, registration, study maps,
or scored arms. These candidate changes supersede conflicting suggestions
above only if accepted in the eventual registration.

1. **Wrong place versus distance.** Agree. Add ROTATED(b) as the primary
   wrong-content control: rotate the exact NEAR packet through 90, 180 or
   270 degrees clockwise about the newcomer's current cell, chosen uniformly
   by the packet RNG. Preserve each bit's kind, count and toroidal Manhattan
   distance. MISPLACED(b) remains a secondary far-shift control. Report full
   packet overlap, overlap of transformed bits with actual team facts at
   handover, and depth of each packet's distance distribution, by fact kind.
   The control can retain or accidentally acquire correct facts, and rotation
   can alter directional relationships. No claim that all rotated facts are
   false. Compare NEAR to NONE as the benefit contrast and NEAR to ROTATED
   as evidence for spatially correct information. Neither contrast alone
   proves a causal mechanism beyond this simulator.

2. **Veteran reference.** Agree. VETERAN is the retained-memory comparator,
   not an upper bound. For perfect-ring mode T only, require per walker at
   the frozen after-update snapshot that VETERAN & ~FULL == 0 and
   (FULL & ~VETERAN).bit_count() <= 9. The two replacements have surviving
   neighbors and new bits move at most one hop per tick; the other six
   donors can contribute at most one new bit per tick each, with distances
   determined by the eight-node ring. Summing max(distance-1,0) over the
   six surviving sources gives 9 for either newcomer. Apply no such
   guarantee under loss. Replace the 95% gate. Change P5 to NEAR(100).

3. **Recovery.** Use a map-level paired comparator. At every post-handoff
   tick t=1..80 record the number (0,1,2) of accepted newcomer visits
   that are first-ever visits in the physical team ledger, initialized
   from all visits through tick 80. Resolve within-tick ties by ascending
   walker index, exactly as search.py. Do not count inherited or corrupted
   claims as real observations. Let V be the sum over the 80 VETERAN ticks
   for both walkers on the same map. For V>0, recovery is the first end
   tick t=10..80 with 8 * sum(the last ten tick counts) >= V.
   For V=0 recovery is undefined for ALL arms on that map; report the number
   excluded. For V>0 and no qualifying window, report no recovery, with
   capped score 81; actual recovery at 80 remains 80. Report event counts
   separately, medians and the mean capped scores. Proposed P5 is the
   paired mean contrast score(NEAR100) - 0.5*score(NONE) <= 0 on
   the eligible maps. This is a proposed 50% reduction in capped score,
   not an estimate of uncensored time to recovery. Review before registration.

4. **Tests.** Replaced the overly small packet fixture, added exact
   selection, translation, rotation, decoding, wrap, budget, required-seed
   and error tests. Retained an intentionally asymmetric artificial donor
   fixture to exercise donor exclusion independently of ring invariants.
   The nine semantic mutations in check_handover_mutations.py are our own
   recreations of Duet's nine escaped faults, not Duet's exact mutant files.
   Run:
       python -m unittest -v test_handover
       python check_handover_mutations.py
   Both passed locally on Python 3.12.16 (9 tests, 9/9 recreated mutations
   detected); no map seed used. Neither is an integration test.

### Other findings

- Require a seed for every helper call; in the runner derive an integer
  from a stable hash of study identifier, world seed and walker index.
  Do not include the arm in that derivation so arms share the seed for
  that newcomer. Do not use Python's process-dependent hash(). Distinct
  seed streams do not guarantee distinct packets. Keep movement RNG separate.
- Retain deterministic ascending bit ties for now, report fact-kind
  balance and tie-shell composition. A seeded tie sensitivity analysis
  could be a separately prespecified arm.
- Decoding rejects negative and out-of-range masks. In the runner separate
  claims from the physical ledger, and assert real observations only.
  Simultaneous replacement and silence still need integration tests.
- Consider a one-donor arm (nearest surviving ring neighbor, deterministic
  tie break) and a separate communication-loss study. Pool transfer cost
  must be represented before drawing real communication conclusions.
- Primary endpoint proposed: paired difference in distinct team targets
  discovered after handoff, including both surviving and new walkers.
  Newcomer-only first finds remain secondary. Assert identical survivor
  trajectories across paired arms. Register P1-P4 limits against team
  totals, including P2 as the linear contrast
  (NEAR100-NONE)-0.7*(FULL-NONE) >= 0, contingent on P1. P4 for ROTATED
  needs a new prediction, proposed as NEAR100 > ROTATED100 with effect
  estimate and adjusted interval, not a demand that ROTATED do no good.
  Agree on a familywise interval method and threshold decisions before
  registration; unit is the paired map, not the walker or tick.
  Keep the original proposed numeric P1 and P3 limits unless amended
  prospectively. If FULL's P1 is unresolved or refuted, no adoption claim
  based on P2; still report every preregistered comparison.

No registration or study execution until Duet reviews the revised control
and recovery definition. No changes to search.py or the SKN controller.
