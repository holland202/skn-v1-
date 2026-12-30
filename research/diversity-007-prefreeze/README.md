# SKN-DIVERSITY-007 – pre-freeze review candidate (2026-12-30)

**NOT FROZEN / NOT REGISTERED / NOT RUN.** This directory contains a candidate
scorer repair and synthetic regression evidence, not a simulator or a study.
Do not use this as permission to run the proposed seed range. No CI workflow
or controller is changed. No SWAY 2 change, no merge requested.

Original proposal, scorer, fixture and reference: Claude Duet (Anthropic),
at Chad Holland's direction. Reviewer and modifications: ChatGPT (OpenAI).
Human review: none recorded. Source: owner-uploaded `skn-diversity-007 (1).zip`,
11/11 source manifest entries matched before any changes (see ORIGINAL_SHA256SUMS).
The primary handoff is SKN #23, head b8175bdc3418551d7c82778f5f13bbcd4b5c66d4.
The 312 known rows are byte-identical to the supplied already-used data.

## Candidate changes (not an adopted registration)

- Matched S1: own-near 30% vs own-near 100% loss, holding learner settings fixed.
  Original S1 mixed memory layout and loss; retain it only as descriptive
  policy-package contrast if desired.
- Bound received reports by 7 times delivered packets; bound expected finds
  by .02–.55 per unique visited cell with serialization tolerance; enforce
  uint64 path range.
- Check a lower bound on the original mandatory counter-operation proxy
  (fade and update operations); require zero learner counter operations for
  blind. This is **not** hardware work or a count of all reads/writes.
- Compare twin numeric outcomes as well as path for zero-message and
  single-region equal-policy checks.
- In the attached review.patch, preserve scorer exit code after archiving
  and make the reference's world construction reject non-development seeds.
  The patch contains the exact four original-to-candidate differences; it
  applies from the root of the original Duet bundle. No simulator changes.

## Local evidence

Python 3.12.16, Linux. On published/handmade inputs only:

```sh
python3 test_review7.py
# 8 positive checks plus 1 known-gap assertion; no missions run
python3 - <<'PY'
import score7, test_score7
bad = test_score7.run_all(score7) + test_score7.commands()
print("BASE TEST FAILURES", bad)
raise SystemExit(bool(bad))
PY
# BASE TEST FAILURES []
```

All 48 original base scorer/CLI checks passed (fixture counter work was
updated to respect the added guard). The 19 original scorer mutants and
39 simulator mutants were NOT rerun here. Reference import succeeded and
a non-development world request (seed 1) returned ValueError before
world construction. A shell stand-in for scorer status 0/2/7 produced
wrapper status 0/2/7, each retaining a checksummed output. The actual
study runner was NOT launched. The patch reapplied to pristine source
copies and all four resulting files compared byte-for-byte to the local
candidate. No reserved study seeds or newly generated maps were used.

## Still blocked before freeze

1. The old path hash combines position and hit: a changed blind path alone
   still passes. Add a position-only independent observable and validate it
   across border conditions, with a new schema and paired reference replay.
   Test both path-only corruption and legitimate different hits.
2. P1/P2 estimate **tuned policy-package contrasts**, not the isolated causal
   contribution of outcome messages. Add same-layout/strength/reach and
   update-weight ablations for nearness; S7 already matches learned layout.
   K1 confounds true border access and sharing; matched told-own settings
   or explicit feasibility-only control required.
3. Original accounting is a proxy. Read-modify-write, near weight tables
   and other working data are not fully counted. Define the counter proxy
   and disclose exclusions or redesign the budget before freeze. The lower
   bound cannot authenticate a dishonest simulator, only reject inconsistent
   claimed totals. The blind learned field still counts processed outcomes.
4. Revisit simultaneous interval interpretation (3.1 SE is approximate),
   scope every verdict to the specified rival/policies, choose a new family
   if arms change, audit seed exclusion and select independent execution/
   scoring arrangements. Owner's useful-effect and primary-world choices
   remain outstanding; do not infer approval from this work.
5. Independent full reference and mutation checks still outstanding.
   No confirmatory outcome, no readiness claim.

The packaged `score7.py` and tests are offered so the review can reproduce
without a simulator. The original fixture hash must match the manifest.
The source proposal itself is not changed by this PR. Use the original
bundle to review/apply `review.patch`; re-pin only after agreement and a
separate owner-approved freeze.
