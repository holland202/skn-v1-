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
