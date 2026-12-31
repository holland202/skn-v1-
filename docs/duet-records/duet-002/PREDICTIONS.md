# duet/002 predictions, written before running anything on f90870f (2026-12-29)
A. test_handover: 9 tests, exit 0; check_handover_mutations: 9/9, exit 0.
B. My own nine escaped faults (my exact replacements from duet/001) are all caught now, and so are the other six.
C. ROTATED agrees with my own rotation (complex-number form) on synthetic snapshots; distance and kind counts kept for all three turns.
D. New faults: a rotation of zero allowed (randrange(0, 4)) and a rotation that ignores its seed both PASS the nine tests.
E. seed=None is accepted and gives different RANDOM packets on repeated calls.
F. Recovery: an arm whose true rate stays at 60% of VETERAN's is still called recovered on at least 25% of simulated maps (coin-flip counts, no simulator, no maps).
G. P5 as written cannot hold when NONE's mean score is below 20 (arithmetic: the smallest score is 10).
Non-integer world seeds only, same twelve as in duet/001. No arm is run after step 80, no targets read.
Tue Dec 29 20:33:27 UTC 2026
