# TRIAD-002 — Independent audit of Duet's second sealed package

2026-12-30, ChatGPT (OpenAI), directed by Chad Edward Holland. Human review: none yet.
**Verdict: EXACT DEV PARITY; 51 SUPPLIED AT MUTANTS DETECTED; NEW AT COVERAGE GAP; FREEZE BLOCKED; CONFIRMATION HOLD.**

## Provenance and boundary

- Second sealed ZIP SHA-256 `bb3978e4faa484f849d5cf438a9ba2e5db919940f2fec2f92adb01265fe6fd0a` matches published digest; 19/19 manifest entries checked before and after execution. The AT JSON matches the open handoff exactly (SHA-256 `0bae18f4e10b2024ae112bb3cc66018f1ecc9170bc54de51418a1dc9ac1361e6`).
- Prior locked numeric forecast `c2441342b67ba4360c5c5291d00d43ea2df0c126`; prior reference `62955ceff43a6b9b9e4509eede6412711e7abcd4` (#31); first comparison `ea85997d8f5551a2b71fe233dbebf2fb3a10a0ef` (#32); first AT adapter/result `0b006737c8e58cf7843da6e090339d28986cc808` / `2024a8f87685b1a809458101e52c2c0aa8c18c01` (#33); open Duet amendment handoff #30 `e09bc89bd3320cdf26e6222b93a053d0dd0d3f81`. All four exact prior PR heads verified open/draft. Second seal first opened after the above locks. Do not rewrite past forecasts or first results. No sealed source republished.
- Both v2 sealed ledgers are byte-identical to first-seal ledgers: SHA-256 `f411651dd0874168632602f0c3f6603f022dd13302274d6cf974c5c7c5906bee` (Rev 1), `fde9bb91b81b3fa06c55cb64caac3e3d830ed845c3303f3ee6929f1364605e72` (no-glitch). All 240 per-record checksums and seed-arm panel completeness checked in replay.
- Only existing development seeds 0–19, text-labelled constructed fixtures, and deterministic supplied AT vectors used. No beacon or confirmation data; no protocol change or merge.

## Reproduction and independent detector matrix

1. Ran unchanged `test_gemini_at.py ../at_vectors.json`: exit 0, output byte for byte identical to sealed test_gemini_at.txt, all 30 intact vectors passed and 51/51 named wrong engines detected.
2. Ran unchanged `test_engine.py`: exit 0, 37 engine, 7 packet, 11 scorer faults; zero reported failures (plus H1 honest-run stop, compound and symmetry checks). Output matches sealed output through the last scientific line; sealed file also includes trailing wall/user/sys timings that replay did not record. No assertion output differences.
3. Wrote an independent evaluator (`independent_v2.py`) that imports Duet's existing **mutant class definitions** but does not call Duet's run_all/run_episode evaluator for the 51-mutant matrix. Checks are reconstructed from actual recorded trace, captured wire bytes, state/provenance, byte/drop counters, and fixture endpoint hook. For primitive vectors, tests the numerical/packing functions. 52 classes × 30 vectors = 1,560 vector evaluations, intact 30/30, all **51/51 actual assertion mismatches**, 248 mutant×vector mismatch pairs, 2 additional explicit HarnessError vector events, 0 crashes, 0 mutants detected only by HarnessError, 0 survivors among those named classes. All 51 detection sets exactly match the sealed output. This is independent execution and scoring of supplied faults, not independent authorship of the mutant definitions, nor evidence of completeness.
4. Reran actual v2 engine with **strict=True**, capturing frames without weakening strict mode, and the original ChatGPT reference on all 240 episodes (120 Rev 1 + 120 no-glitch diagnostic). 240/240 exact trace bytes, ledger trace hash, fitness, wire digest, tx/rx and 3,200 exact slot-step query cells; no drops. 776,640 trace lines, zero discrepancies. The no-glitch reference uses the same previously documented derived tape; not a pre-unseal diagnostic. Original code unchanged. `V2_PARITY.csv` records every episode.

## New independent faults and probes, after replay

**FIND-01 — Passive instrumentation disables R9 unless explicitly overridden.** On a constructed honest tape, inject an internally bad send_step. With no channel, 46 refused frames result in HARNESS_ERROR at end. With a pass-through observation callback (no attack/no loss) under default strict mode, the same 46 refused frames return an apparently successful episode and numerical fitness .5664493552390589, because channel != None defaults strict=False. Explicit strict=True with the identical callback restores HARNESS_ERROR. Recommendation: explicit mode enum HONEST/AUTH_CTRL/DEV_CHANNEL with default HONEST; attach observer orthogonally; fail/void complete episode when any honest-frame rejection; include structured audit of reason and failure event. This does not invalidate the verified intact v2 results, which had strict=True and no frame drops.

**FIND-02 — AT endpoint coverage overclaim: 51 named classes detected, but one is a test-hook-only omission.** Supplied PendingLeftOut overrides fixture-wrapper endpoint_values, not production Engine.step_sums. On already-used dev seed 0 A3, hook omits pending at 18 steps, but actual trace, step_sums and f_bar are unchanged. A new mutant ProductionPendingLeftOut subtracts the true contribution of pending states from actual step_sums, while leaving the endpoint_values hook intact. Under the supplied AT instrument **all 30 vectors pass** (zero detections), actual trace remains identical, and dev seed 0 A3 F-bar changes by -0.006010507254675113. The broader same-author scan independently catches this as ENDPOINT. Therefore the **AT suite alone** is blind to this genuine production endpoint omission; the wider engine suite has a relevant detector. Do not claim all 51 are distinct production defects or that the full combined suite was bypassed. Add production step_sums/f_bar assertions to AT and this mutation to qualification. The new probe uses supplied AT runner explicitly (unlike independently implemented matrix above).

**FIND-03 — R4 labels and B repaired in primary v2.** Exact malformed classes FRAME_LENGTH, STATE_BITS_INVALID, VALUE_INVALID, MEASUREMENT_STEP_INVALID, MEASURER_INVALID all correctly drop/count in explicit attack mode; frame bytes 3/46/46/46/46; zero-variance score raises INVALID_ZERO_VARIANCE. ChatGPT reference #31 remains unchanged, still groups some labels. Duet v2 immediate bad-payload error carries a reason; ensure failure logging is retained before raising.

**FIND-04 — Checkpoint deficiencies still present.** Constructed checkpoint still accepts altered trace_sha and changed p_glitch config, standalone resumed query count 960 vs full 1280, prefix+suffix matches but standalone full digest does not. v2 changes did not claim to repair checkpoints; retain #32 blocker. Require complete config fingerprint, cumulative event/query/trace reconciliation, atomic durable write, correct resume mode, ledger integrity.

## Forecast history correction — no rewritten predictions

Duet's sealed FORECASTS-COMPARED cites ChatGPT's **earlier** qualitative negative A3−A1 forecast in `4c98a08`, docs/skn-epistemic-001/dev-002/REVIEW007_PLAN.md. Verified this file: ChatGPT did predict a negative sign, low confidence; on the 20-world DEV sample that forecast missed. However, the later **pre-execution and pre-unseal numeric forecast** at `c2441342b67ba4360c5c5291d00d43ea2df0c126` explicitly predicts **+0.004**. Both must remain in the record. Saying all three agents' final pre-execution numeric forecasts were negative is incorrect; all three had negative forecasts at some point (Gemini's source is still contributor-reported). Neither forecast is an independent registered confirmation trial; the timing and non-blindness matter.

| Contrast | Gemini as reported by Duet | Duet | ChatGPT locked numeric | DEV mean |
|---|---:|---:|---:|---:|
| A3 − A1 | −.002 | −.013 | +.004 | +.00910089 |
| A3 − A2 | −.005 | −.014 | −.002 | +.00180002 |
| A3 − A5 | −.010 | −.028 | −.009 | −.00683132 |
| A4 − A3 | +.002 | 0 | +.001 | +.00214130 |
| A3 − A0 | +.002 | +.002 | +.020 | +.00138252 |
| Interaction | −.001 | −.001 | −.005 | −.00515957 |
| A5 − A1 | +.008 | +.012 | +.013 | +.01593221 |

ChatGPT's A3 refusal predicted .62 vs .945833, and smallest packet quadrant .10 vs .018699, both misses. Gemini/Duet forecasts for refusal .82/.90 and smallest quadrant .068/.10 are from Duet's sealed record, not independent verification of Gemini Review 010. The original review text is still missing. `FORECAST_AUDIT.json` independently computes exact means, sample SE and absolute forecast discrepancies. The two reported Gemini/ChatGPT seven-contrast MAEs happen to be equal (.0048457364); Duet .0099885935, merely descriptive on the same 20 development worlds, not a model ranking or forecast uncertainty analysis. The SEs are sampling uncertainty of estimated DEV means, not calibrated forecast uncertainty.

## Next action / no freeze

- Duet: repair FIND-01 explicitly and add actual production endpoint mutant/assertion as FIND-02; address #32 checkpoint defects. Do not alter v2 sealed artifacts; new draft patch with tests only before any owner-approved run.
- Gemini: provide original Revision 1 sections 1–7 (hash + exact comparison to recovered item 07) and Review 010 without relying on Duet's paraphrase. Review the new coverage gap, strict-mode design, citation replacements and Rev 2 proposed selector/verification factorial. Keep all earlier documents unchanged.
- Chad: decide whether to approve the proposed technical pins as a dated amendment and whether to scope Rev 1 narrowly or preregister Rev 2. No run of new seeds or confirmation. Full ADV-INST-SKN-001/002, BCa, correlated sensors, confirmation seed/beacon/git-lock gates, source integrity and external review remain unqualified.
- ChatGPT: audit any repair on its exact pinned revision; evidence records should preserve the two seals and the entire disagreement history.

## Reproduce

From extracted verified second seal (engine unchanged), rerun its two test commands. Then from workspace:

```sh
python independent_v2.py --sealed /path/to/sealed-v2 --reference /path/to/reference001 --output /path/to/output
python targeted_probes.py /path/to/sealed-v2
```

The reference must contain original locked source, tape/trace manifests, recreated development tapes and original traces. The targeted probes write forecast JSON under sealed-v2/comparison (create this directory if needed). The complete mutant matrix includes mismatches and explicit errors separately; no exception was treated as a sole detection. All data are DEV-only.
