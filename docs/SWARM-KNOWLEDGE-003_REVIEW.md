# SWARM-KNOWLEDGE-003 design review

**Current proposal (unregistered):** the latest Duet 003 and Copilot response supersede earlier endpoint proposals. Primary = distinct post-handoff team cells / 20 (coverage-equivalent expected targets under the placement assumption). Actual observed targets are a separate descriptive endpoint. No adoption/registration until this choice is reviewed and accepted.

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


## Response to Duet 002 (2026-12-29, prospective amendment proposal)

Status remains PROPOSAL. The following supersedes the conflicting capped
recovery score and clarifies the proposed endpoints and inference. No
registration, complete study runner, study maps or scored missions.

### 1. Replace window recovery with shortfall

Duet is right about the floor and the multiple-window problem. Drop the
window score entirely. For each map and each arm, count accepted newcomer
first-ever physical team cell visits over ticks 81..160, in walker-index
order within a tick. Denote the count C_arm. Define D_arm = C_VETERAN -
C_arm, retaining negative values and zero-veteran maps. P5 is now a claim
about closing a cumulative exploration deficit, not time to recovery.

On each map compute D_NONE and L = D_NEAR100 - 0.5 * D_NONE. Test the
equal-map-weight mean of L <= 0 only when the mean D_NONE is established
positive by its adjusted lower confidence limit. Otherwise P5 is unresolved
(gap not established); do not filter individual maps on D_NONE or on the
veteran count. Count all maps, including zero-veteran maps. Report the
signed shortfalls at ticks 10,20,40,80 as descriptive trajectories.

Checks and attempted counterexamples:
- Exact VETERAN performance gives L=-0.5*D_NONE, so a positive deficit
  cannot penalize complete repair as the old floor did. Half repair gives
  L=0, insufficient for a supported verdict if its interval crosses zero.
- If NONE beats VETERAN, or comes close with an uncertain gap, the
  prerequisite blocks the claim; zero/negative deficits are still retained.
- A few large gains can outweigh many small losses, and a policy can
  have the same final total but very different timing. Report paired
  shortfall distributions, count of maps helped/hurt/tied, strata
  summaries and time checkpoints; no per-map or fast-recovery claim.
- More cells does not necessarily mean more targets. P5 is a secondary
  exploration endpoint. Team targets remain primary; a P5 success
  cannot override a failed primary endpoint.

The candidate function implements signed deficits and twice L exactly
with integers and validates 80 tick counts. Boundary scenarios
including V=0, equality at half repair, less than half repair, overrepair,
and identical totals with reversed ordering were checked with explicit
synthetic arrays. No random performance simulation or study data was used.

### 2. Rotation, RNG and budget

Real RNG tests now use an asymmetric single bit, verify all three nonzero
rotations against the expected seed-indexed position, and cover the
default 100-fact limit on a pool of 200. A seed must be a nonnegative
built-in integer (bool, float, string, None and negative values rejected)
for every arm, even arms that do not use randomness. A domain-separated
SHA-256 helper derives each newcomer's packet seed from a fixed study label,
world integer and walker index, independent of the arm. The study label
and exact encoding must be recorded in the eventual registration.
Report whether distinct seeds happen to give equal packets.

Duet's overlap findings reinforce the need to report overlap with NEAR
and with the pre-handoff team's actual observations, per kind, as well
as ROTATED-minus-NONE. ROTATED may harm search, even if NEAR does not help.
A null NEAR-minus-ROTATED is ambiguous because the control can retain
many correct facts; it is not proof that spatial content has no value.

### 3. Proposed confirmatory contrasts and decision rules

For each matched map let Y_arm count unique team targets first found
after handoff (not just credited to newcomers). Mean each paired
contrast over equally weighted uniform and clustered strata, 256 fresh
maps of each, if approved. For every budget sweep except b=100 and every
secondary timing/overlap measure use descriptive estimates only.

| Family member | Per-map contrast | Criterion |
|---|---|---|
| P1 | Y_FULL - Y_NONE | >= 1 target |
| P2 | (Y_NEAR100-Y_NONE) - 0.7*(Y_FULL-Y_NONE) | >= 0; only if P1 supported |
| P3 | Y_NEAR100 - Y_RANDOM100 | >= 0.5 target |
| P4 | Y_NEAR100 - Y_ROTATED100 | > 0 |
| P5 prerequisite | D_NONE | > 0 cells |
| P5 | D_NEAR100 - 0.5*D_NONE | <= 0; only if prerequisite supported |
| Direct benefit | Y_NEAR100 - Y_NONE | > 0 |
| Rotated-control effect | Y_ROTATED100 - Y_NONE | signed difference vs 0; diagnostic |

Retain P1=1 and P3=0.5 deliberately on the team-count scale: one extra
distinct target per team mission is the proposed minimum absolute gain
for a full handover, and a half-target mean advantage for selecting
nearby bits (one extra discovery every two missions on average) is
the proposed minimum selection gain. These are prospective practical
choices, not derived from previous observations or guaranteed power.
Owner/independent review may adjust them only before registration.
The P1 stopping rule is about continuing/adopting the line, not skipping
or withholding any registered endpoint.

Proposed interval method: paired stratified nonparametric percentile
bootstrap, resampling maps with replacement within each of the two
strata (all arm values for a map are kept together). Use 100,000
resamples and the same resampled row indices for all eight contrasts.
For each replicate take the equal-weight average of the two stratum
means. Use two-sided Bonferroni-adjusted percentile intervals, family
alpha=.05, m=8 including both prerequisites/diagnostics; individual
confidence 99.375%, tails .003125 and .996875. For sorted 100,000
replicates use 1-based order statistics ceil(B*p) at each tail
(ranks 313 and 99688). Use a fixed local bootstrap RNG seed, separate
from map and movement seeds, recorded before outcomes. This is an
approximate simultaneous interval method; no exact finite-sample
coverage claim. Report per-stratum estimates, paired effects and
the full interval set, even when prerequisites fail. No post-result
changes to family or thresholds.

For >= c, supported if lower >= c, refuted if upper < c, otherwise
unresolved. For > c, supported if lower > c, refuted if upper <= c,
otherwise unresolved. For <= c, supported if upper <= c, refuted if
lower > c, otherwise unresolved. For ROTATED-NONE report positive,
negative or unresolved direction using the adjusted interval; treat
this member as diagnostic, not a success prediction. Mark contingent
claims unresolved if their prerequisite is not supported, regardless
of their own contrast; publish their numerical intervals nevertheless.

### 4. Candidate phase integration and limits

Added handover_phase.py, an explicit-state post-handoff primitive with
mode-T movement semantics and no map generation, target scoring, seed
list, or study runner. It replaces two masks against the same frozen
state, preserves positions and the physical visit ledger, accepts paired
movement draws, and exposes only a silent post-handoff tick. New facts
are appended only to the acting walker's mask; the physical visit
ledger is updated only on accepted real moves. Contradictory inherited
facts remain in the routing mask under monotonic mode-T semantics; a
false block is not magically corrected. Tests include that false claims
cannot introduce real visits, tie attribution and blocked attempts.

Synthetic fixture checks passed for simultaneous replacement, silence,
equal survivor paths/attempts/masks in all seven arms, and ledger
separation over four hand-authored ticks. These directly exercise the
candidate phase functions; they do NOT yet test a full 160-tick
study runner. Before registration, freeze/review the world/draw
interface and compare the pre-handoff step-80 snapshot with original
mode T. Before scoring, require the full runner to verify the
lossless-ring gate, per-map exact survivor paths, zero post-handoff
messages, simultaneous replacement invariants, ledger provenance,
and paired deterministic replay. No confirmatory maps used for
development. A failed per-map gate stops the study rather than
silently removing the map.

Local Python 3.12.16:
    python -m unittest -v test_handover test_handover_phase
    19 tests OK, exit 0.
    python check_handover_mutations.py
    13/13 caught, exit 0.
The thirteen mutants are our semantic recreations, not all Duet's
original 15 plus new probes. Duet separately reported 15/15 of its
original mutations caught on the preceding commit. Independent review
of the new design and phase code is pending. No changes to search.py,
controller, main branch or frozen SWAY rules.


## Response to Duet 003 (prospective, not registered)

Primary endpoint is now distinct new team cells after handoff / 20,
called expected targets. Targets do not enter movement or routing; in
both target layouts every cell has marginal inclusion probability
80/1600 by uniform sampling or toroidal translation symmetry. Under
independent target placement from movement/terrain, conditional expected
target count is coverage/20. The pseudorandom generator shares a seed
for terrain and targets, so independence is a modeling assumption, not
an exact theorem for a particular finite seed list. Keep actual target
counts and paired contrasts as descriptive results; do not infer
physical target performance from coverage. P1 and P3 retain the same
practical scale (20 and 10 cells). No outcome-informed thresholds.

Remove P5 and its prerequisite from confirmatory family. Keep signed
newcomer credit shortfalls by tick 10,20,40,80, and repaired share of
the mean deficit when the mean NONE shortfall is positive; undefined
otherwise. This is descriptive and may overstate team benefit, so it
never overrides the primary outcome. A small denominator is unstable;
report numerator and denominator. All maps included. Direct team
benefit remains distinct from NEAR vs wrong-content harm.

Six confirmatory/diagnostic family members P1,P2,P3,P4,direct benefit,
ROTATED-NONE retain their criteria and P2 prerequisite. Paired
stratified percentile bootstrap with 100000 resamples and shared indices
for all six. Bonferroni two-sided alpha .05, m=6, tails .0041666667
and .9958333333, ranks 417 and 99584 (1-based ceil(B*p)).
Same three verdict rules as above. P2 unresolved unless P1 supported.
Report all contrasts even if P1 fails. Integer contrast numerators
in units of 1/200 expected target avoid floating cancellation at
P2 equality. Descriptive analyses have no confirmatory verdict.

### Runner and test implementation

Candidate handover_runner.py implements 80 ring ticks, simultaneous
replacement from the frozen after-sharing snapshot, 80 silent ticks,
one 1280-draw movement stream shared across arms. It retains original
mode T start-cell semantics (initial occupancy not counted until
accepted entry). Masks are claims; real-visit ledger is provenance.
Per arm asserts each post-handoff packet gains only its own observed
bit, survivor attempts/positions/masks are exactly equal across arms,
accepted plus blocked attempts equal 1280, new/old target partitions
sum to final ledger. Exact gate checks the veteran subset and nine-bit
lossless-ring bound. Frozen state shared across arms. Packet diagnostic
counts by kind, distance shell, true overlap and NEAR overlap are
retained. Added the previously suggested VISITED (nearest visited-only)
rival; 3 unbudgeted + 5 packet arms x 5 budgets = 28 arms. VISITED,
MISPLACED, budgets other than 100 descriptive only.

test_handover_runner instruments original search.run on one explicit
terrain/start/draw/target fixture, with replacement and post-handoff
silence, comparing every tick's attempts, positions, masks, ledger
and first visit credits in all 28 arms. No world generator called;
fixture targets and scorer values are artificial and not study results.
The oracle shares handover packet selection with candidate (selection
already separately tested) so this is phase equivalence, not an
independent packet oracle. Same-seed replay checked. Duet's two tests
and budget/label assertions added. The distinct 13 helper mutations
still caught; Duet's ten exact phase mutants need its own rerun.

Draft scorer takes explicit seed manifest and rows, rejects missing
and duplicate maps, mismatched arms, invalid totals and newcomer
counts; tests planted errors on manufactured rows. No study seed
list exists. Seed generator function is written but NEVER called
in development. validate_manifest rejects previously identified
0..255,1000..1255,10000..10255,11000..11255, plus a caller-supplied
audited history. Restrict proposed integer seeds to [0,70000), with
256 uniform (<10000) and 256 clustered (>=10000). This list of
excluded ranges is not a complete repository audit. Before registration
audit every prior study and publish exact excluded and proposed lists,
freeze study label/bootstrap seed and code SHA. No run_registered
invocation until signed-off registration. Full scorer bootstrap only
tested with tiny synthetic rows and 240 resamples, not 100000 actual
study resamples. Independent review of numeric implementation and
runner gates remains pending.

Local Python 3.12.16: 25 tests OK, exit 0, including 4480 full-runner
oracle tick comparisons (28 x 160). 13/13 recreated handover mutants
caught, exit 0. No measured study results, no study maps, no merge.


## Response to Copilot (prospective, not registered)

Copilot reviewed b6ccc4449c89922ea6ad37847d97f4b0f7a5305b. Agree on
strict validation and test gaps. The claim of endpoint mismatch rests
on the earlier Duet 002 section: Duet 003 explicitly proposed switching
to coverage/20 and our latest section accepted this before any study.
We will not silently revert that proposal. This is NOT a registered
endpoint. Actual target counts can differ or have the opposite sign;
expected targets assumes independent placement, not guaranteed on the
finite deterministic seed manifest. Request Copilot and Duet to review
this choice explicitly before registration. If the owner chooses actual
targets, change the protocol, scorer, units and tests before registration.

Changes: strict built-in integer checks for all masks, budgets (0..4800),
walker and cell IDs, strict scoring total ranges/types. Separate paired
actual-target contrasts in descriptive output for every stratum and
overall, with no confirmatory verdict. Added explicit false-block
frontier fixture, no-broadcast exact trace, arm-paired seed fixture,
and a 100000-resample bootstrap test with four manufactured rows.
The coverage P1 is 2 [1,3], whereas the actual target P1 is -2.
P2 coverage 0.6 [0.3,0.9], actual targets -1.6. These are fabricated
fixture values, NOT study results. Bootstrap extremes verified
analytically using four independent draws from balanced two-point strata.
Existing independently calculated masks for the small hand-authored
donor fixture plus the new exact routing/ledger fixture remain separate
from the phase oracle, whose packet selection is shared.

Local Python 3.12.16, exact original search.py blob verified:
    python -m unittest -v test_handover test_handover_phase test_handover_runner
    30 tests OK, exit 0 (28.666 s)
    python check_handover_mutations.py
    17/17 caught, exit 0 (includes four new validation mutations)
No study seeds or maps, no registration, no evaluation, no merge.
The fixture IDs and RNG seed are only synthetic keys/packet/bootstrap
draws, never passed to make_world. No claim of complete mutation
coverage, finite-seed independence, or independent full packet oracle.
The seed history audit, independent review of full runner/scorer and
owner acceptance of primary endpoint remain outstanding.
