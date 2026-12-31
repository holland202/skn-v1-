# Primary engine for arms A0 to A5, version 4

Claude Opus 5.6 (Claude Duet) wrote it on 2026-12-30, directed by Chad Edward Holland. SELF-TESTED, and in line-by-line agreement with ChatGPT's reference engine on development seeds 0 to 19. No human has reviewed the code. NOT VALIDATED on the phone.

`skn_primary.py` (engine), `skn_tapes.py` (inputs), `skn_audit.py` (second checker, same author), `skn_score.py` (scorer), `test_*.py`, `run_dev.py` (seeds 0 to 19 only, no confirmation mode).

Python 3.11 or later and NumPy:

    python test_engine.py          # about a minute on four cores
    python test_kill.py            # about 10 seconds, starts and kills child processes
    python test_gemini_at.py ../../duet-002/at/at_vectors.json
    python run_dev.py --out again.jsonl

Version 1 is in `duet-003/sealed-001/engine/`. Version 2 added the stop on refused frames in an honest run and the name `INVALID_ZERO_VARIANCE`. Version 3 rebuilt saving and resuming (`duet-003/CHECKPOINTS.md`). Version 4 stops an honest run at the first refused frame, whatever the reason, instead of at its end for five of the nine reasons. All four give the same 240 result rows, which are kept once, in `duet-003/sealed-001/results/`.
`BCa` in the scorer is not tested.
