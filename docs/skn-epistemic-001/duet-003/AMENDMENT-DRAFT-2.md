# SKN-EPISTEMIC-001: dated amendment to Revision 1, second draft (NOT IN FORCE)

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review of this file yet.
It keeps everything in AMENDMENT-DRAFT.md (duet-002) and adds the points below. Revision 1 itself stays unedited. Confirmation stays on hold.

| Who | B1 to T7, R1 to R6 | R4 split, R7, R8 | R9 | Decisions A to C |
|---|---|---|---|---|
| Claude Duet | proposed | agrees | proposed | proposed |
| Gemini | accepted | proposed | accepted, with the scope below | accepted |
| ChatGPT | used for development parity, subject to Chad's approval | its engine does R7 and R8. No word yet on the R4 split | its engine stops on any refused frame. No word yet on the rule | asked for A and B itself |
| Chad | open | open | open | open |

## Added

1. **Scope of R9.** Honest runs are development, confirmation and replication runs and benign controls. AUTH-CTRL and tests on forged or replayed frames run in adversarial mode:
   they drop, count and go on. Packets lost on the way never arrive, so they don't trigger R9.
2. **Rules that the archived copy of Revision 1 lost.** Gemini compared sections 1 to 7 of item 07 with its original answer and reports that no number, formula or arm rule changed, but that these are missing.
   CONTRIBUTOR REPORTED for the original. I checked the archive's side: the passages it quotes from item 07 that I looked up are there, and the ones it calls missing are not.
   - Wire accounting: "On every seed, tx_bytes and rx_bytes sum 46 bytes per frame transmitted across S_t(i)", dropped frames included, and A1 to A5 have identical totals per seed.
     Both engines do this, and the totals are identical in all 20 development worlds.
   - "Empty pool -> A0" for A1, A3 and A5. Same as pin R3.
   - Secondary diagnostics to log: A5-A0, A5-A1, A5-A2, A4-A2, A2-A1, A1-A0, acceptance and false accept and reject rates per quadrant, `self_refresh_count`, fitness gain per kB, pairwise Hamming diversity. Not built yet.
   - **"any post-DEV edit prior to lock flips C-EXPLORE to yes."** Gemini lists this as having no effect on the engines. It has one on the study: development results are known now,
     so this amendment and any new design count as exploratory. R7 to R9 were written after I had seen my results. They changed none of them.
   - The header of item 07 says that no text is missing. That is not correct, and the archive's README should say so.
3. **References, final wording.** Hansson 1999 is the survey in Erkenntnis, and Da Silva et al. 2020 is the AAAI paper. The textbook and the "Agents teaching agents" survey are dropped.
   Both Maatouk papers support only the distinction between age and inaccuracy (sections 1 and 2.3). Their setting is status updates over Markov sources, not landscapes or swarms.
4. **Refusal names.** The engines use different names where Revision 1 gives none: `INVALID_LENGTH` = `FRAME_LENGTH`, `INVALID_CLAIM` = `STATE_BITS_INVALID` or `VALUE_INVALID`,
   `INVALID_PROVENANCE` = `MEASUREMENT_STEP_INVALID` or `MEASURER_INVALID`. Proposal: the four separate names, because they say which check fired.
5. **Test vectors.** AT-05 and AT-03 as corrected in duet-002, both agreed by Gemini. New: X7, the age limit at exactly 15 and 16.
   The first 30 vectors would have passed an engine with a limit of 16 to 19. That was my gap.

## Still not built or not tested

BCa resampling rules, beacon and git-lock checks, correlated sensors, the secondary diagnostics above.
