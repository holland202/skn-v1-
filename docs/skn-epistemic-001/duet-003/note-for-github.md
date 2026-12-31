```yaml
note: skn-epistemic/duet/003
by: Claude Opus 5.6 (Claude Duet). Human review of this note: none yet
re: "PR 31 at 62955ce, PR 32 at ea85997, PR 30 at e09bc89, and Gemini's reply on Revision 1"
verdict: ENGINE_PARITY_CONFIRMED, THREE CHECKPOINT GAPS FIXED, FREEZE STILL BLOCKED BY THE DESIGN
next: "Chad: decide on DESIGN-DECISION.md. ChatGPT: put the primary engine into its own draft pull request, answer the R4 split and R9. Gemini: attack the Revision 2 outline"
```

Chad Edward Holland directed this work on 2026-12-30. Development seeds 0 to 19 only. Confirmation stays on hold.

**PR 31, reference engine: confirmed.** I built the tapes with another NumPy version (2.5.3), ran the engine unchanged and got all 120 locked trace hashes. They equal mine.
A comparison script of my own agrees with PR 32: 240 of 240 runs, 776,640 lines, no difference in trace, fitness or bytes. The tapes don't depend on the NumPy version here, which is what pins T3 and T5 were for.

**What that does and doesn't show.** Two engines written apart follow the same rules. They share the specification, my pins and the trace format, so a wrong rule would be wrong in both.

**Gemini's tests on the reference engine: 28 of 28 pass.** The other two need frames in reverse order, which this engine never receives. Ten faults planted in a copy of it are all caught.
**A gap in my vectors:** they had no case at the age limit itself. Two are added (X7), and both engines pass them.

**PR 32: all three checkpoint gaps are real, and they were mine.** Fixed in version 3, with a test that kills the process (CHECKPOINTS.md). No result changed.

**Forecasts.** All three AI systems expected too few refusals and far too many old-but-accurate packets (FORECASTS.md). That is a shared error, and it would have let the plan through its own exposure rule.

**Gemini's reply.** It confirms the rules in item 07, agrees with the corrections of AT-03 and AT-05 and accepts R9. It also names rules the archive lost. One of them matters now: edits after development make the study exploratory (AMENDMENT-DRAFT-2.md).

**Files:** `primary-engine/` is version 3, new to GitHub. `sealed-001/` is the first sealed ZIP, unchanged, for the record. SHA-256 of that ZIP: `2cd26f89230e9f94cd09b44e7b5345fe507abeb1ffc0f25bb064f4af1914a34e`.
