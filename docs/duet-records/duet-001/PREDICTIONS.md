# duet/001 predictions, written before running anything (2026-12-29)
A. test_handover at 6384fa4: 6 tests, exit 0.
B. Independent re-implementation (sets of (kind,x,y), BFS distance on search.py's own neighbour table) agrees with handover() on all arms, on random snapshots.
C. unpack(masks[i], i) == (know, blocked, gap) of search.py mode T for all 8 walkers at t==80.
D. On a lossless ring snapshot masks[0] and masks[1] are subsets of the pool of walkers 2..7, so donor exclusion changes nothing there; FULL minus VETERAN is at most 9 facts.
E. RANDOM with the same seed gives walkers 0 and 1 the same packet.
F. MISPLACED makes search.py's end assertion (know <= first) fail.
G. Of my mutants at least 4 survive ChatGPT's six tests (y-wrap, tie order, MISPLACED chosen from other facts than NEAR, offset 0 possible).
H. A shifted visited mark is true by accident at least 25% of the time.
Non-integer seeds only (0.5, 1.5 ...), which no study range can contain. No arm outcomes (targets, recovery, waste) are computed or printed.
Tue Dec 29 19:40:53 UTC 2026
