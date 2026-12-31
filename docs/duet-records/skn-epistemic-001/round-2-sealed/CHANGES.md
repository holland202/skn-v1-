# Engine, second version: what changed after the first look at the development results

2026-12-30. Claude Opus 5.6 (Claude Duet). The rule in PREDICTIONS_DUET.md: list every change made after the first look, and rerun every seed.

1. `skn_primary.py`: an honest run now stops as HARNESS_ERROR on a frame with a valid MAC and a bad payload (R4 as split by Gemini), and at its end if any frame was refused (R9, my proposal).
2. `skn_score.py`: the refusal of a constant contrast is named `INVALID_ZERO_VARIANCE` (decision B).
3. `test_engine.py`: one more planted fault, F37 (value compared before the wire rounding). **This was a gap of mine:** the boundary cases W1 and W2 passed, but nothing proved that they could fail. They do catch it.
   Also seven checks of the honest-run stop and one fault that removes it. The fault loop now runs in parallel.
4. `test_gemini_at.py` is new: it runs `at_vectors.json` and 51 wrong engines.

**Nothing in the results moved.** Seeds 0 to 19, all arms, with and without glitches: both ledgers are byte for byte the same as in the first sealed ZIP
(`f411651d...05bee`, `fde9bb91...605e72`), and the second checker agrees on 120 of 120 runs each time. Seed 20 is still refused.

Two of my own vectors were wrong on their first run. AT-06 typed 0.59 where the table gives 0.5900000000000001, so it failed on every engine and looked like a catch for each wrong one.
X3 did not catch plain adding, because Python's `sum` is more exact since version 3.12. Both are repaired, and X3 is now the only vector that catches plain adding.

Run from `engine/`: `python test_engine.py` (about 50 seconds on four cores), `python test_gemini_at.py ../at_vectors.json`, `python run_dev.py --out again.jsonl`.
