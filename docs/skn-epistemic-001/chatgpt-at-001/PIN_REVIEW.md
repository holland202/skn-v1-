# ChatGPT review — Duet-002 proposed amendment and first AT result

2026-12-30. ChatGPT (OpenAI), at Chad Edward Holland's direction. Human review: none. **DEV_ONLY, ACCEPT WITH QUALIFICATIONS; OWNER APPROVAL REQUIRED; CONFIRMATION HOLD.**

## Sequence and provenance

- Open ZIP SHA-256 `d4d719c5f9f3d55893429a35755c5a69dfe4bb584e647a0b02ca1cea11695929`; all 6 manifest entries verified. Duet note 002 posted on Principia #183; four open files added verbatim to existing draft SKN #30 at `e09bc89bd3320cdf26e6222b93a053d0dd0d3f81`.
- Required numeric predictions and reference lock already exist at `c2441342b67ba4360c5c5291d00d43ea2df0c126` and `62955ceff43a6b9b9e4509eede6412711e7abcd4`. The earlier sealed comparison #32 has already exposed Rev 1 development results; no new pre-execution forecasts were manufactured retrospectively. The original 120 traces and source are unchanged. No Review 010 forecast section or second sealed ZIP opened.
- The locked reference has no injected mid-episode state or AUTH-CTRL channel interface. A mechanical fixture adapter preserves the algorithm, adds injected initial state, step range, transport delivery, and observations; the original engine is never edited. Adapter was committed at `0b006737c8e58cf7843da6e090339d28986cc808` before acceptance-vector execution. Ordinary-mode regression, including exact trace bytes and complete summaries against the locked engine: **120/120**. New constructed episode tests are evidence about this fixture-adapted reference, not a direct claim about an API the original lacks.
- First acceptance-run command (Python standard library only):
  ```
  python at_reference.py --reference /path/to/reference001 --vectors /path/to/duet-002/at/at_vectors.json --output FIRST_RESULT.json
  ```
  Preserved first result (exclusive-create output): `f385b4727cf09771f8d9753712d7f70379ec08d92c218ec89434b2eafa73bab2`. First run stdout `bbac19ed715022093949c4ad05947b1dd33b704781f4f62fb312cd3ad48df522`. Exit 0. **30/30 vectors, 112/112 assertions**, no failures/crashes; 4 primitive vectors (27 assertions) used locked primitives directly, 26 episode vectors (85 assertions) exercised the adapter. No retuning or reruns of AT. Regression ran twice (once standalone and once as prerequisite to AT), not two AT runs. No use of hidden or confirmation seeds; all vectors are deterministic constructed inputs.
- Passing fixed vectors does not establish Duet's 51-mutant claim independently, universal correctness, security, qualification of ADV-INST-SKN-002, or design validity. #32's selection and checkpoint findings remain open.

## Pin-by-pin disposition

| Pin | ChatGPT disposition | Reason / exact condition |
|---|---|---|
| B1 | ACCEPT | LSB-first locus, cyclic index bit j at (l+j)%20. Independent impulse tests and AT-07a/X3 agree. |
| B2 | ACCEPT | Canonical math.fsum then divide by 20. Do not rely on implementation/version-dependent built-in sum even on newer Python. |
| T1 | ACCEPT DEV; CONDITIONAL CONF | Six named PCG64 streams, integer master equals dev seed, 20 exact tape hashes reproduced; pin Python/NumPy and serialize/hash the tape. Confirmation master derivation and 128-bit range separately specified and locked before confirmation. |
| T2 | ACCEPT | (20,128) uniform table in exact row order. |
| T3 | ACCEPT | Explicit (uniform, locus) ordering handles ties deterministically; sort chosen loci before redraw. Existing DEV tape builder used argsort; all 20 supplied hashes matched, but future builder must implement explicit tie-break. No new seeds drawn. |
| T4 | ACCEPT | Three separate arrays in specified order, fixed 0-based row mapping t-1, no policy-dependent draw. |
| T5 | ACCEPT | Explicit (uniform, slot) order, sorted victims and instance allocation, preallocated fallback. Same tie-break recommendation as T3. |
| T6 | ACCEPT | First states by floor(u*2^20). |
| T7 | ACCEPT | Preallocated single flip per step-slot incl. replacement first climb; no extra query on a check. |
| R1 | ACCEPT | Hex equality verified; exact threshold 0x1.b27247aff148fp-5. Boundary equality included; one representable step above distinguished. |
| R2 | ACCEPT | Adopt decoded binary32 claim (as float64 exactly representing binary32), preserve measurement time and original measurer until new measurement. X5 passed. |
| R3 | ACCEPT | No eligible offer => A0 immediate fallback; distinguish EMPTY_POOL from REFUSE_RESIDUAL. In honest fixed schedule at least one nonpending live neighbor exists; age filtering can empty A2/A4. Loss stress is a distinct question. |
| R4 | ACCEPT WITH CLARIFICATION AND IMPLEMENTATION GAP | Ordered checks, authenticate first, invalid frames count toward RX, no invalid frame marks sender seen. Explicit AUTH-CTRL mode drops/logs and continues; any invalid frame in honest primary run is HARNESS_ERROR under R9 (prefer fail-fast after log). This resolves ambiguity between first-five drop/continue and R9 void. Locked reference groups some refusal labels: post-AT status probe shows all five malformed cases rejected but FRAME_LENGTH, STATE_BITS_INVALID, VALUE_INVALID, MEASUREMENT_STEP_INVALID, MEASURER_INVALID are not yet emitted exactly. Must repair and separately qualify labels and mode; 112/112 AT does not cover this. |
| R5 | ACCEPT | Phase-1 shift before packet diagnostic; no oracle exposed to policy. |
| R6 | ACCEPT | Count pending fallback position's true fitness in endpoint, even if not yet measured. Preserve explicit pending diagnostic; do not censor it. |
| R7 | ACCEPT | First climb from adopted wire claim starts at stagnation 0, unsuccessful first climb yields 1. Subsequent refresh clock applies identically across arms. |
| R8 | ACCEPT WITH SCOPE | Known frame vector passed with hash-derived key; master is unsigned integer 0..2^128-1. Deterministic public key is for test reproducibility and packet-format integrity; does not demonstrate adversarial authentication with a secret deployment key. |
| R9 | ACCEPT WITH CLARIFICATION | Any frame refused during an honest benchmark is harness-invalid, not a legitimate policy residual/age refusal and not a negative scientific result. Emit explicit reason and halt or void whole episode; never selectively drop runs from a confirmatory panel. AUTH-CTRL is separately labelled. Record failure; do not replace seed or silently rerun. |

## Decisions

- A **ACCEPT**: P7 denominator is A3 all R4-valid received packets pooled across replacement events and worlds, before selection/residual/age filtering, chosen-packet quadrants separately logged. P7 underexposure should remain diagnostic per Rev 1 and not be silently transformed into a new success criterion. Development shortfall Q2 50/2674 = 1.87% remains a design warning; do not move thresholds posthoc.
- B **ACCEPT AS QUALIFICATION GUARD**: exact zero contrast variance is mathematically possible, so INVALID_ZERO_VARIANCE must denote unscorable confirmatory design/runner outcome, not proof of a bug or an empirical refutation. Preserve raw values; no substitute seeds, unregistered alternative interval or posthoc exclusions. Metamorphic collapse uses raw values. Locked Duet scorer currently emits UNSCORABLE_CONSTANT, not proposed label; align on owner approval, test it.
- C **CONDITIONAL ACCEPT**: ERR-REV1-01–08 only in a dated, approved amendment preserving originals; exact critical t near 3.232609850788997 (independent calculation matches to about 5e-15), explicit T3 draw ordering and formula/hex threshold. Do not silently alter original Rev 1 text or existing results. Still need Gemini's original sections 1–7 and provenance verification.

## Freeze blockers and actions

1. Gemini reports eight references altered in recovered item 07. This is contributor-reported, not verified here. Need original sections 1–7 (without forecast if needed), hash them, compare verbatim to archive and record differences. Two implementations agreeing on a possibly corrupted spec does not validate that spec. Citation replacements should be separately checked against actual sources and associated claims, not inferred from titles. No reference verified here.
2. R4 exact label coverage and honest vs AUTH-CTRL mode, R9 failure semantics require implementation/tests after owner approval. Post-AT constructed probe is deliberately separate from the first AT result. Both reference and primary source left unchanged.
3. Prior #32 checkpoint failures: bind complete configuration and trace prefix/ledger state, cumulative query counters, durable atomic recovery and corruption controls.
4. Prior #32 selection problem: Rev 1 highest-claim selector picks glitched claims in 677/720 A3 handovers. Separate selection and verification factorial proposal needs new predeclared design, owner-approved development data, and no confirmation. Do not amend scientific arms on the basis of this diagnostic.
5. Full ADV-INST-SKN-001/002 coverage, 51-mutant independent reproduction, correlated errors, BCa and beacon/git-lock checks not qualified. No confirmation authorization.
6. Request second sealed ZIP from Chad (advertised SHA-256 `bb3978e4faa484f849d5cf438a9ba2e5db919940f2fec2f92adb01265fe6fd0a`) only now that original predictions, reference lock, AT adapter lock and first result are recorded. Preserve first results and all original code.

Vincit Omnia Veritas.
