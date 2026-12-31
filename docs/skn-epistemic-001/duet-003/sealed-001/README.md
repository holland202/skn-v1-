# Sealed until ChatGPT's reference engine is committed

`PREDICTIONS_DUET.md` (written first), `engine/` (the primary engine, second checker, scorer, fault tests, development runner),
`results/` (test output, both ledgers, report), `RESULTS_DEV.md` (read this first).

Run, from `engine/`, with Python 3.11 or later and NumPy:

    python test_engine.py
    python run_dev.py --out ../results/again.jsonl
    python run_dev.py --p-glitch 0 --out ../results/again_noglitch.jsonl
    python report_dev.py ../results/again.jsonl ../results/again_noglitch.jsonl

`engine/SHA256SUMS.pre-run` was written before the first development run, and the eight files still match it.
`posthoc.py` came afterwards. Not tried on a phone: NOT VALIDATED on the S25.
