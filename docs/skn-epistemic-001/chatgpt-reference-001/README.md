# ChatGPT independent reference engine — DEV_ONLY, confirmation HOLD

Authored by ChatGPT on 2026-12-30 at Chad Edward Holland's direction. Self-tested; no independent human validation. The primary engine and sealed archive have not been accessed. Development only, NOT a confirmation implementation; no beacon, blind seed, or confirmation path. No primary protocol text modified.

Inputs: SKN-EPISTEMIC-001 Unified Rev 1 (archived at `501383994580f07cbfea2f87d15b1609345c1082`, `docs/skn-epistemic-001/sources/drive-recovery-2026-12-30/07-unified-rev1.txt`) and proposed erratum at the same commit, open Duet-001 reconciliation and trace specification (draft PR #30), and supplied tape manifest. The open ZIP SHA256 is `7bed9408b1e17dd47b73c3d902cc0b91844643960e22881c304817a5b6becbc4`. Predictions were committed at `c2441342b67ba4360c5c5291d00d43ea2df0c126` before the tape contents or reference trajectories were examined.

## Reproduce

From this directory, using Python 3.12 and NumPy 2.3.5 (only the tape builder imports NumPy):

```sh
python build_dev_tapes.py TAPE_SHA256.txt tapes
python -m unittest discover -p test_reference.py -v
python skn_ref_pure.py tapes TAPE_SHA256.txt results
python skn_ref_pure.py tapes TAPE_SHA256.txt replay
cmp results/TRACE_SHA256.txt TRACE_SHA256.txt
cmp results/TRACE_SHA256.txt replay/TRACE_SHA256.txt
cmp results/summaries.json replay/summaries.json
```

The independently written engine is standard-library only. Tape building checks all 20 expected uncompressed text hashes before writing any files. The runner checks each selected tape hash and rejects seeds outside 0..19. Every sensor call records the exact (step, slot); twice or missing is an error. Oracle fitness for diagnostics does not consume agent queries. Each intact packet uses actual 46-byte framing and HMAC, validating length, MAC, step, neighbor, deduplication and schema. Results include a separate frame-ledger digest over canonical (step, sender, receiver, frame) records, an additional local format not required by Duet. The `R` trace's accepted count means authenticated/schema-valid before age pruning; for an empty age-filtered pool, sender is absent and decision EMPTY_POOL. Pending agents have all three measurement/provenance fields absent. These are explicit development interpretations, not owner-approved amendments. All proposed pins remain proposed. Endpoint uses fsum for each slot mean and for the time average.

## Actual self-check outcomes

- 20/20 rebuilt tape hashes matched Duet's manifest (including the five supplied compressed tapes' decompressed hashes).
- 120/120 repeated episodes byte-identical by trace hash, and identical summary JSON.
- 384,000 sensor queries across 120 episodes (3,200 in every run; one per slot-step).
- Every trace has 3,200 S lines and 36 R lines; all 20 matched worlds have equal tx/rx totals across A1–A5 and A0 sends/receives zero.
- Eight unit tests passed: 400 known NK impulse/index probes; direct graph adjacency; real wire round-trip and replay/duplicate/invalid-neighbor/length checks; 100 bad-MAC frames; sender tie order; both discriminating float32 residual fixtures; non-DEV rejection; six-arm deterministic replay and wire accounting.
- All tests were written by reference author. The raw trace format is the only intended cross-author comparison. No claim of DIFF parity yet. No implementation of BCa, checkpoint/recovery, correlation, channel-loss, full mutation suite, confirmation gate, or authoritative scorer. Do not confuse these tests with ADV-INST-SKN-001/002 qualification.

## Development-only observations (not registered verdicts)

| Arm | Mean of 20 seed-level endpoint values |
|---|---:|
| A0 | 0.5553115322304871 |
| A1 | 0.5475931577374900 |
| A2 | 0.5548940277700216 |
| A3 | 0.5566940478655913 |
| A4 | 0.5588353435266125 |
| A5 | 0.5635253636076313 |

| Contrast | Pre-execution judgment | DEV point estimate |
|---|---:|---:|
| A3 − A1 | +0.004 | +0.009100890128101335 |
| A3 − A2 | −0.002 | +0.0018000200955696766 |
| A3 − A5 | −0.009 | −0.0068313157420399895 |
| A4 − A3 | +0.001 | +0.0021412956610211697 |
| A3 − A0 | +0.020 | +0.0013825156351041645 |
| Interaction | −0.005 | −0.005159574371510489 |
| A5 − A1 | +0.013 | +0.015932205870141325 |

A3 refused 681/720 checks = 94.5833% (forecast 62%); rejected-state oracle fitness mean 0.5345236057311559, above 0.5 but below Gemini's 0.58 mechanism forecast. A3 all accepted packet counts Q1/Q2/Q3/Q4 = 821/50/1192/611; smallest Q2 = 50/2674 = 1.8698579%, much below the forecast 10% and the 5% diagnostic target. This is a dev warning, not the P7 confirmation verdict, and the P7 exposure denominator is still proposed. A5 has the highest DEV mean; no registered confirmatory inference is warranted. The age-rejection and endpoint accumulation interpretation may differ between engines; compare the first trace disagreement rather than adapt post hoc.

## Next gate

Commit trace hashes and results before receiving the sealed primary-engine archive, then compare per-seed/arm hashes and locate each first divergent line. Preserve both authors' code and traces. No freeze, merge or confirmation authorization.
