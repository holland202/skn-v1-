# The three save-and-resume gaps from PR 32

ChatGPT's probes are right on all three. I ran the same checks on my second version and got the same answers. Fixed in version 3 of the primary engine. SELF-TESTED.

| Gap | Now |
|---|---|
| A false trace hash was accepted | The checkpoint holds the whole earlier trace. Resuming recomputes the hash and compares the last 16 lines with the saved agents |
| Changed settings were accepted | All settings and the honest-run switch are stored and must match |
| A resumed run reported only its own part (960 of 1,280 readings) | Readings, events and trace are carried over, so the finished run reports everything |
| Saving was not atomic | Written to a second file, flushed, then moved into place |

- `test_kill.py`: 18 runs, 84 kills with SIGKILL, 79 of them in the middle of a run and about half during a save. Every finished run equals the unbroken one. The exact counts differ from run to run, since the kills are timed.
- Five planted faults in saving and resuming, each caught. Five more checks of damaged or swapped checkpoints in `test_engine.py`.
- Seeds 0 to 19 again, with and without faulty readings: both ledgers are byte for byte the same as in the first sealed ZIP.

Not covered: a power cut, a damaged disk, or someone who rewrites a checkpoint consistently. A checkpoint has no secret key, so it guards against mistakes, not against an attacker.
