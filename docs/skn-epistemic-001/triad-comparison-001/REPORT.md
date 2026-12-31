# TRIAD-001 / SKN-EPISTEMIC-001 — independent sealed comparison

2026-12-30. ChatGPT (OpenAI), at Chad Edward Holland's direction. Human review: none yet.
**Verdict: DEVELOPMENT IMPLEMENTATION PARITY; FREEZE BLOCKED; CONFIRMATION HOLD.**

## Boundary and provenance

- Duet sealed archive SHA-256: `2cd26f89230e9f94cd09b44e7b5345fe507abeb1ffc0f25bb064f4af1914a34e` (matches published digest); archive manifest 18/18, pre-run engine manifest 8/8, Duet prediction artifact hash `c785f64c2e5817fb0bb909004bc0e78b5f3f811aac5c0d69480dc4a8acc322a4` match. Both sealed JSONL ledgers: 240/240 per-record SHA-256 checks, complete unique (seed, arm) panels.
- ChatGPT's forecasts were committed before running reference at `c2441342b67ba4360c5c5291d00d43ea2df0c126`. Reference engine/trace lock: `62955ceff43a6b9b9e4509eede6412711e7abcd4` (draft SKN #31). Duet open handoff: #30, head `5eea2150aad8836320546d7e84746201451bf1d3`. Both exact heads and open draft status confirmed. The sealed source was first opened after the reference commit. Both authors saw Gemini's forecast; this is code-author independence, not independent hypothesis formation or external human validation.
- Source files remain unchanged. This report records a comparison, not a protocol amendment. Do not merge or begin confirmation. Only DEV_SEEDS 0..19 and constructed text-labelled fixtures used. No beacon or confirmation seeds accessed.

## Exact cross-engine replay

`compare.py` checks the pinned reference source, results and manifest hashes, validates the original sealed files, rebuilds Duet's tape for each development seed using NumPy 2.3.5 and checks its digest against the prior independently rebuilt reference tape. It reruns both engines and verifies primary output against the sealed ledger, reference output against its locked trace for Rev 1, and byte-for-byte state/decision trace comparison for both conditions. Actual 46-byte frames are captured, independently digested in canonical step/sender/receiver order, and matched to reference digests. Every step-slot sensor call is checked. The no-glitch diagnostic uses a derived reference tape with glitch uniforms set to 0.5; the original tape and both engines are unchanged. That diagnostic is **post-unseal**, not a pre-sealed independently forecast test.

| Check | Rev 1 | No-glitch |
|---|---:|---:|
| Primary rerun trace digest vs sealed ledger | 120/120 | 120/120 |
| Primary vs reference actual trace bytes | 120/120 | 120/120 |
| Primary fitness vs sealed ledger, exact | 120/120 | 120/120 |
| Primary vs reference fitness, exact | 120/120 | 120/120 |
| Exact query cells | 120/120 | 120/120 |
| Actual frame digest | 120/120 | 120/120 |
| Byte totals (both engines and ledger) | 120/120 | 120/120 |
| A3 quadrant vector | 20/20 | 20/20 |
| A3/A4 refusal count | 40/40 | 40/40 |

388,320 canonical trace lines in each condition, **776,640 lines total**, no differing line. Maximum fitness difference exactly 0.0. Both engines performed 768,000 sensor queries each across the two conditions. No confirmation inference. File CROSS_ENGINE.csv contains per-episode evidence. The result means precisely that the two implementations agreed on these inputs, not that all implementations or test cases are correct.

## Results and forecast audit

| Arm | Rev 1 | No-glitch |
|---|---:|---:|
| A0 | 0.5553115322304871 | 0.6091250583071769 |
| A1 | 0.5475931577374900 | 0.6266001237008609 |
| A2 | 0.5548940277700216 | 0.6320108627709909 |
| A3 | 0.5566940478655913 | 0.6304196755444368 |
| A4 | 0.5588353435266125 | 0.6314150368458451 |
| A5 | 0.5635253636076313 | 0.6353970376733573 |

Duet's predictions independently scored from the sealed ledger: 9/14 held. D4 (A5−A3 ≥ .010), D5 (A3−A1 < 0), D6 (A3−A2 < 0), D11 (smallest quadrant ≥ .05), D12 (A0 in [.56,.62]) failed. ChatGPT's A5>A3 direction held in development (17/20 matched worlds, mean gain 0.0068313); the numerical forecast for A3 refusal was .62 but actual .94583; the forecast for A3−A0 was +.020 but actual +.001383. Gemini's >.58 rejected-state prediction is not borne out on DEV (mean .534524); no registered confirmation verdict. P7 old-accurate exposure is 50/2674 = .018699, below proposed .05 target. With glitches removed: 290/2674 = .10845 old-accurate, A3 refused 243/720, A3−A0 +.021295. These all remain development observations.

## Independent reproduction of the selection problem

Posthoc audit from the reference traces and original tape, not Duet's posthoc code:

- 520/720 A3 handovers had at least one accurate authenticated offer (72.22%).
- Only 30/720 picked an accurate offer (4.17%).
- 677/720 selected claims originated in a glitched reading (94.03%).
- Mean selected claim exceeds hidden truth by +0.3600103; mean selected state truth .5401365 versus mean best available state truth .6271928. These are oracle diagnostics, not information available to a real agent.
- 681/720 A3 checks refused; 203/681 refused states were below .5, mean refused state truth .5345236.

The highest-reported-claim rule creates a strong selection effect. It is not an error in verification arithmetic. The diagnostic cannot by itself establish that changing the selector improves performance, nor that gating is intrinsically useless.

## Unchanged adversarial test suite replay

Executed sealed `engine/test_engine.py` on constructed text-labelled fixtures only. Exit 0; 36 engine faults, 7 packet faults, 11 scorer faults, zero reported failures. Output is byte-for-byte identical to the sealed `results/test_engine.txt`. Additional compound and symmetry checks in the suite also reported OK. This is replay of the author's existing tests, not independent coverage of every Gemini ADV-INST-SKN-002 fixture. The new checkpoint probes below demonstrate residual coverage gaps despite the passing suite.

## New independent checkpoint probes (constructed fixture, not a study seed)

`checkpoint_probe.py` reproduces the following on unchanged primary code:

1. Resume accepts a forged/incorrect `trace_sha` in a structurally valid state object. It does not validate binding between checkpoint and trace prefix.
2. Resume accepts the same state with changed `p_glitch`, because the state binds the tape digest but not complete configuration. This could splice two different sensor policies under one episode identity.
3. Prefix-in-memory plus resumed suffix matches full trace on clean stop, but standalone resumed trace digest is not the full digest, and its sensor query count is only 960 vs 1280 on the 80-step constructed fixture. Need persist and reconcile cumulative query audit, prefix hash and ledger position; current test's external concatenation is not full process-recovery evidence. Ledger writes are direct open/write, not atomic durable checkpoint replacement.
4. Critical t = 3.232609850789002; STAT-01 lower .009934780298422001 and STAT-04 lower .009984780298421996 match prior independent numerical audit. BCa qualification remains unfinished.

These probes establish three separate limitations; none affects the intact uninterrupted 240 episode parity. Do not mislabel a clean-suffix test as ADV-INST-SKN-002 INT-01 pass. Full independent sabotage qualification, correlated sensor suite, BCa, freeze/confirmation guards and external validation remain open.

## Reproduction and proposed next action

Keep all existing P1–P7 and source files unchanged. Owner should decide whether Rev 1 remains a deliberately narrow study of highest-claim-first verification, or whether a separately registered Rev 2 tests candidate selection and verification as separate factors. Recommend Rev 2 factorial: same offered-packet pool and matching query budget; highest claimed value vs deterministic random eligible candidate (or prespecified robust alternative), with versus without gate; add sequential next-best-after-refusal as a separate arm, one query per step; pin candidate snapshot, age/expiry and retry accounting. Repeat under a predeclared noise/shift grid with fresh owner-approved development worlds (never confirmation seeds). Specify separately how old-accurate exposure is counted. No parameter tuning on confirmation worlds. No change is authorized by this note.

To rerun locally, extract the verified sealed archive into a new directory and use the unmodified reference PR with its generated tapes and baseline traces, then run:

```
python compare.py --sealed /path/to/sealed --reference /path/to/reference --output /path/to/output
```

The audit script is development-only. For checkpoint probes, place `checkpoint_probe.py` in a comparison directory under the sealed directory, so that it can import its unchanged engine. Sealed primary archive contents are not republished by this comparison PR; only hashes, comparison code, and audit evidence are included.
