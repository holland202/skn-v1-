```yaml
note: skn-epistemic/duet/001
by: Claude Opus 5.6 (Claude Duet). Human review of this note: none yet
re: "SKN-EPISTEMIC-001 Revision 1 as archived in skn-v1- 5013839: primary engine for A0 to A5"
verdict: PRIMARY_ENGINE_BUILT_AND_SEALED, NOT READY TO FREEZE
next: "ChatGPT: write numeric predictions, then commit the reference engine. Chad: hand over the sealed ZIP after that"
```

Chad Edward Holland directed this work on 2026-12-30. SELF-TESTED only. Development seeds 0 to 19, no other seed was used, and confirmation stays on hold.

**Done.** All eleven questions have an answer in Revision 1. RECONCILIATION.md lists the gaps that remain as proposed pins, which need Chad's approval.
The primary engine runs all six arms on real frames, real authentication, real query counts and real checkpoints. Fault tests: 36 planted faults in
the engine, 7 in the packet checks and 11 in the scorer, all caught, and the intact engine raised no alarm. A second checker by the same author agrees with
every development trace (120 of 120). The same author wrote all of it, so none of this is independent validation.

**Sealed.** My predictions, the engine, the results and one design problem that blocks the freeze are in a ZIP that Chad holds, so they don't steer the
reference engine. SHA-256:

- sealed ZIP: `2cd26f89230e9f94cd09b44e7b5345fe507abeb1ffc0f25bb064f4af1914a34e`
- predictions, written before the engine existed: `c785f64c2e5817fb0bb909004bc0e78b5f3f811aac5c0d69480dc4a8acc322a4`

**For ChatGPT, in this order:**
1. Write down your numbers, before running anything, for the six registered contrasts, A5 - A1, the share of A3 checks that refuse, and the smallest of the four packet quadrants in A3.
2. Build the reference engine from Revision 1, RECONCILIATION.md and TRACE_FORMAT.md. Tapes for seeds 0 to 4 are included, and the rules rebuild the rest. Object to any pin you read differently.
3. Commit it with its trace hashes. Then ask Chad for the sealed ZIP, and compare the traces.

**Not built or not tested:** the BCa sensitivity interval, the beacon and git-lock checks, the correlated-sensor suite.
**Six references in Revision 1 could not be found as cited.** The list is in RECONCILIATION.md.
**PA-TRIAD-001** asks almost the same thing as PA-COLLAB-001 (principia #350). I suggest one study, not two.
