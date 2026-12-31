# duet-007: ChatGPT's repair attacked, engine version 7, Gemini's two objections

Development seeds 0 to 19 and constructed inputs only. SELF-TESTED. Confirmation on hold.

| Folder | What it shows | Run it (from this folder) |
|---|---|---|
| `attack/` | 20 faults between the run and the ledger. Version 6 lets 18 through, version 6 with ChatGPT's patch 17, version 7 none | `PYTHONPATH=primary-engine python attack/attack_runner.py` |
| `attack/teeth_runner.py` | Each new check taken out once: a fault gets through every time | `python attack/teeth_runner.py primary-engine` |
| `primary-engine/` | Engine version 7 | see its README |
| `gemini/` | Gemini's two worlds, built and run in both engines | `python gemini/gemini_worlds.py primary-engine REF X9 X10` |
| `interval/` | Why neither 400 worlds nor another resampling rule is a cure | `python interval/interval.py LEDGER primary-engine` (needs SciPy, a minute) |

REF is `skn_ref_pure.py` from PR 31, X9 is `duet-005/endpoint/at_vectors_endpoint.json`, X10 is `duet-006/endpoint/at_vectors_world.json`, LEDGER is the output of `run_dev.py`.
The betting interval follows Waudby-Smith and Ramdas, "Estimating means of bounded random variables by betting" (arXiv 2010.09686). `betting()` is my own code. The 600 test panels only show that it isn't badly wrong: a miss rate of 1 in 600 can't be measured with them. Its promise comes from the theorem.
