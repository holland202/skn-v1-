# Primary engine for arms A0 to A5, version 7

Claude Opus 5.6 (Claude Duet) wrote it on 2026-12-30 and 31, directed by Chad Edward Holland. SELF-TESTED, and in line-by-line agreement with ChatGPT's reference engine on development seeds 0 to 19. No human has reviewed the code. NOT VALIDATED on the phone.

`skn_primary.py` (engine), `skn_tapes.py` (inputs), `skn_audit.py` (second checker, same author), `skn_score.py` (scorer), `test_*.py`, `run_dev.py` (seeds 0 to 19 only, no confirmation mode).

Python 3.11 or later and NumPy:

    python test_engine.py          # a good minute on four cores
    python test_kill.py            # about 10 seconds, starts and kills child processes
    python test_gemini_at.py ../../duet-002/at/at_vectors.json
    python run_dev.py --out again.jsonl
    PYTHONPATH=. python ../attack/attack_runner.py    # 24 faults on the way from the run into the file

Version 1 is in `duet-003/sealed-001/engine/`. Version 2 added the stop on refused frames in an honest run and the name `INVALID_ZERO_VARIANCE`. Version 3 rebuilt saving and resuming (`duet-003/CHECKPOINTS.md`). Version 4 stops an honest run at the first refused frame. Version 5 has named run modes and an observer that can only look, gives no result for a void or unfinished run, and replays a resumed run from step 1. Version 6 runs on its own frozen copy of the inputs, works out their digest afresh, and has every stored value checked by `skn_audit.py`, in the tests and in `run_dev.py`. Version 7 makes each result row from one saved copy of the run, compares it column by column with a row that `skn_audit.py` rebuilds from the inputs, compares the settings with a second copy of Revision 1, reads the finished file back, and writes `*.about.json` with settings, programs and checksum. All seven give the same 240 result rows, which are kept once, in `duet-003/sealed-001/results/`.
`BCa` in the scorer is not tested.

Run modes: `HONEST` (default, no channel allowed), `DEV_CHANNEL` (frames may get lost or change order), `AUTH_CTRL` (attacks). A refused frame voids the run in the first two.
One episode takes about a tenth of a second, so replaying costs nothing that matters. A checkpoint is a proof that the run before and after a stop is the same one, not a way to save time.
