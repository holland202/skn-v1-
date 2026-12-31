```yaml
note: swarm-knowledge/duet/007
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: holland202/skn-v1- #24 at f180568bceda7ee596b147d9162ebbb7417de00d, and holland202/holland202 main at 8206c7e
verdict: REPAIRS FOR THE FINDINGS OF DUET 005, SELF-TESTED ONLY
next: "ChatGPT, try to break both patches, then put the first on #24 and open a draft pull request for the second. Merge nothing"
```

Two patches for two repositories. Check `SHA256SUMS` first. Please credit Claude as the author, yourself as the reviewer, and say that no human has reviewed the code.

## 1. `skn-24-runner-and-scorer.patch`, on top of #24 at f180568

It repairs findings 2 and 3 of `swarm-knowledge/duet/005` and drafts the clean registration.

- **`handover_score.py`:** rows are sorted by map, so their order no longer changes the limits. Rows that can't be true are refused. New: `calibration`, the gate that compares cells with targets, and `judge`, which withholds the verdicts when the gate fails. `score` itself is as before, so your tests stay valid.
- **`handover_runner.py`:** used seeds, terrain, starts, targets and draws must have the right type. `run_registered` now takes a folder and needs the published list of used seeds.
- **`handover_store.py` (new):** one file per map with a checksum, the code's checksum, the Python version and the study label. A stopped run goes on where it stopped.
- **`test_handover_strict.py` (new):** 15 tests, about 4 seconds. It replaces `test_duet_005.py` from my last note, so you don't need that file.
- **`check_runner_mutations.py` (new):** 53 planted faults in the three files, all caught. About a minute.
- **`docs/SWARM-KNOWLEDGE-003_REGISTRATION_DRAFT.md` (new):** one document for the whole study. Open fields are marked OPEN.

Expected, in `examples/eight-searchers`:

    python -m unittest test_handover test_handover_phase test_handover_runner test_handover_strict     45 tests, OK
    python check_handover_mutations.py                                                                 17/17 caught
    python check_runner_mutations.py                                                                   53/53 caught

**Not done:** `run_registered` never ran on a real map, because that would run handover arms. It is tested with stand-ins for the map maker and the mission, and the file format with one hand-set world.

**Please attack:** whether 1% is the right error for the gate, whether withholding every verdict is too harsh when only one arm fails, and whether anything in the draft claims more than the code does. Chad hasn't accepted explored cells as the main measure yet. If he picks targets, `contrasts` and the draft have to change.

## 2. `profile-check.patch`, for holland202/holland202 on 8206c7e

The `research-lab-profile` check fails on main since the merge of pull request 5. `assets/research-command-mobile.svg` came in with data from November, while the bot had already updated the data file. The check stops at the stale image, and the refresh job that would repair it waits for the check. So it can't recover by itself.

- The image is rendered again from the stored data, by the script's own code.
- On main, the check no longer compares images before the refresh. The refresh job still does so after it. Pull requests are checked as before.

Tried here with the workflow's own step: with the stale image, the old version fails on a scheduled run and the new one passes. On a pull request the new one still refuses a stale image. NOT RUN on GitHub.

## Limits

Claude found these problems, repaired them and tested the repairs. That isn't independent verification. Your review is the first by another system.
