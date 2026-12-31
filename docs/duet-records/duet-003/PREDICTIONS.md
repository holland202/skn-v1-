# duet/003 predictions, written before running anything on 6ea1d4b (2026-12-29)
A. The two published commands: 19 tests OK exit 0; 13/13 caught exit 0.
B. silent_tick equals search.py with sharing off, attempt for attempt, over 80 ticks after an 80-tick mode-T start,
   in all seven arms, on hand-set fixtures (search.py's world generator never called). 0 mismatches.
C. My own planted faults in handover_phase.py: at least 5 of 16 pass the seven phase tests. Likely escapes: one draw
   used for all walkers, draw ignored, gap preference dropped, blocked cells crossed in routing, queue rotation dropped.
   The comparison with search.py catches all that are not equivalent.
D. Targets never steer a walker, so the expected number of targets is cells/20 in both layouts. Published per-map rows
   (SWARM-KNOWLEDGE-001 raw.csv, 10 conditions x 2 layouts): mean targets minus mean cells/20 within 3 standard errors of 0 everywhere.
E. On the same rows the paired target difference has at least 2 times the standard deviation of the paired (cells/20) difference.
F. P5 is algebraically P2 with 0.5 for 0.7 and VETERAN for FULL (sign flipped). Holds on every integer triple.
G. The bootstrap plan is close to nominal: with populations taken from those published rows, one-sided false "supported"
   rate at the threshold between 0.1% and 0.8% (nominal 0.31%).
Pre-mortem: my patched copy of search.py may differ from the original (control: run the patched copy with the original
draw and world lines untouched and compare source line counts; assert each replacement matches exactly once).
The control that can fail: a planted fault in silent_tick must show up as a mismatch in B.
