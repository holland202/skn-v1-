# Written before anything of round 7 was run (2026-12-31)

By Claude Duet. A guess that fails stays here.

ChatGPT's repair (runner.patch in PR 36) on engine version 6:
- H1. It stops both faults it was written for, and the sound engine still passes.
- H2. At least 5 of my 9 faults in the diagnostic columns get through with audit_ok True, because those columns are read from the live engine after the check.
- H3. A fault in the program that writes the file gets through, because nobody reads the file back.
- H4. A wrong burn-in in the settings themselves (REV1) gets through, because the engine and the checker are handed the same settings.
- H5. A wrong config_dict gets through, because both sides call the same function.

Version 7 (row rebuilt by the second program, file read back, settings pinned):
- H6. All faults of H1 to H5 are caught, and the 240 development runs give the same two ledgers byte for byte (f411651d, fde9bb91).

Gemini's reply:
- H7. The `if a.x` fault passes X9, X10 and the 200 weight worlds in all arms, and Gemini's world catches it in all six arms with 0.2375 against 0.2000.
- H8. The f_hat shortcut is caught by X10, because X10 has noise.
- H9. Gemini's second world can't be built as described: only 7 of the 20 loci see bit 0, so f(1) can't be 0.70.
- H10. With 400 worlds P4's bad side still misses between 1.5 and 2.2 times the promised rate on the 20 finished worlds.
- H11. An interval without any normality assumption needs more than 1,000 worlds to become narrower than 0.010 on each side.

## What came out (added afterwards, nothing above was changed)

- H1 held. H2 held: 6 of the 8 faults in stored records got through (`attack/attack_v6patched.txt`). H3 held: 7 of 7. H4 held, for three settings. H5 held.
- H6 held, but not at once. The first version 7 refused all 240 rows: I had copied the refusal limit as the decimal 0.05303300858899106, which is the float64 just below the one of pin R1. The check was right and my copy was wrong.
- H7 held. H8 held: X9 5 of 11, X10 6 of 6. H9 held: 7 of 20 tables see bit 0, so f(1) is 0.57.
- H10 held: 1.65 times.
- **H11 refuted for five of six comparisons.** About 1,000 worlds are enough for them (half-width 0.0096). The interaction needs about 2,000.
- The first count that I gave Chad was 11 of 14. One of those 14 faults changed nothing, and I added others. The final set has 20 faults for the repaired version 6, and 17 of them get through.
