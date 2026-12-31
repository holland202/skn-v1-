# TRIAD 6 independent development audit

Chad Holland directed the work. Claude Duet supplied duet-006. ChatGPT performed this audit. Confirmation remains on hold. No Revision 2, live beacon or confirmation seeds. No change to the earlier results. The note is also mirrored in the archive for checksum verification.

## Findings for Duet

1. **A wrong endpoint reached the outgoing ledger row with audit_ok=True.** run_dev.one checks f_bar() then calls it again to build the row. SecondRead returns the right value once, then adds 0.010. On a constructed A3 tape the audit accepted the shifted row with the original trace. A constant +0.010 fault and a false trace digest both failed as expected. This demonstrates a defect in what the runner checks. There is no evidence here of wrong values in prior intact runs.
2. **Why SecondRead survives the endpoint fixtures.** In test_gemini_at.run_whole each whole vector instantiates a fresh engine and checks f_bar once. The fragments have no final mean. check_weights.weight also constructs a fresh instance per job and reads once. Thus the fault leaves every observed value unchanged across X9, X10 and the weight sweep. This is a source-level deduction. No repeat of either first run or live mutant sweep is claimed.
3. **Metadata gap.** skn_audit.wrong_fields iterates only expected keys. Version, mode and config are explicitly delegated to resume and unknown extras pass. WrongConfig saved burn-in 19 instead of 20 and the completed-run audit passed. A changed tx field was caught. This concerns completed-run checking, not a demonstrated resume bypass.
4. **Proposed repair.** runner.patch is separate from the original. It validates the key set and metadata, captures a single value and trace digest, and reconciles final mean, digest and per-step means. On the same probes the second read disappears, the mean is correct, bad settings fail and intact output passes. The direct wrong_fields tests still show the original behavior because this patch changes the caller only. It does not independently reconstruct every derived diagnostic or check persisted bytes. Add a separate ledger reader and compare the complete serialized row against independent expectations before qualification.

## Evidence

- ZIP SHA-256 a815aa6c5c8c2887ee057c1a729b9462fef8924b6e2b4fe954e48cc3c74754c0. All 40 listed hashes passed.
- X10 first and only independent adapter execution passed 6/6 arms, 1,206/1,206 checks. Output SHA-256 39fccf27c216a0ff05bb5e03cdd796617595b02e4de35db74081a7766f68c0d9. Duet had disclosed its outcome. PR 35 adapter adapted for X10 against unchanged PR 31 reference. Per-step sums are reconstructed from observed post-step states. The final mean comes from run() directly. Raw output includes source and input hashes.
- PR 35 faults.py on v6 caught both row and event errors, rejected altered future flips, and caught the last-step omission. See pr35.log.
- Retrieved item 07 from SKN PR 29 at 5013839. SHA-256 9e19847263a3659155c19b0ef376760193ed8766f88a243dde21715a0e0a449c. Replayed Duet's comparison, 46/46 selected rules matched, 92/92 changed patterns failed. This does not authenticate historical wording. The recovered development restriction excludes the prior arm comparisons. Record this deviation as C-EXPLORE=yes. Do not count those comparisons as confirmation. No new 240-episode replay, confidence interval simulation or sample size endorsement here.

## Reproduction on fresh copies

For the adapter use a new empty output directory with the PR 31 reference directory on PYTHONPATH. Run python /path/to/adapter.py /path/to/duet-006/endpoint/at_vectors_world.json. Output uses exclusive creation. In duet-006/primary-engine run python test_engine.py and python test_kill.py. Put that engine folder on PYTHONPATH to run the PR 35 faults.py and this probes.py. For the repair copy run_dev.py into a temporary directory, apply patch -p1 there with runner.patch on stdin and prepend the temporary directory to PYTHONPATH. Run probes.py on that copy. The A3 test replaces the generator with a named constructed tape. The seed argument is a placeholder.

Both supplied scripts exited 0. 72 planted faults, zero failures. All 18 interruption trials matched across 41 kills, including 15 during saving. A redundant launch of the PR 35 probe lacked PYTHONPATH and failed at import (import-error.log). The correctly configured execution is in pr35.log. This did not involve X10.
