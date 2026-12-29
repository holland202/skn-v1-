# Prospective addendum before implementation or evaluation
Chad requested combining the earlier specialization proposal. Keep PLAN.md intact. Add a separate factorial family on the same 512 matched primary maps with GPT off. Reuse arm 3 for the base. Add five conditions (2,560 extra missions). Distinguish imposed differences from learned ones.

Capabilities concern private feedback availability only. Use a separate seeded stream (seed + 3000000000), shuffle agent indices, draw one uniform per tick and agent. Homogeneous limited teams (arms 7 and 8) each observe 75% of private labels. Heterogeneous teams (9 and 10) have four agents at 100% and four at 50%, matched in expectation. Labels affect posterior updates only. Physical finds and hub coverage unaffected. No terrain or role assigned.
Even arms 8 and 10 use a common incentive rule that varies with peers. Add .12 times the fraction of the seven peers whose last destination terrain differs from the candidate, zero at tick 1. Peer destination terrain is an extra signal outside the baseline hub. Arm 11 duplicates 10 but rotates private feedback terrain as in arm 5. No other changes.

Measure learned preferences on identical probes after ticks 120 and 160. In each quadrant compare the posterior's most likely best terrain (highest predictive mean, lowest index on ties), ignoring incentive and movement. Persistent disagreement = fraction of 112 pair-quadrant probes where both agents keep their own choice across snapshots and those choices differ. Count only if both have updated that quadrant by tick 120. Denominator remains 112. Also record eligible pair count. This measures persistent differences in beliefs, not functional roles.

Separate family, same intervals as plan, positive predictions
A. 10 minus 7 finds
B. 10 minus 9 finds
C. 10 minus 8 finds
D. (10 minus 9) minus (8 minus 7) finds
E. 10 minus 7 persistent disagreement
F. 10 minus 11 finds
G. 10 minus 3 finds
H. 10 minus 0 finds

Require A,B,C,E,F supported to describe complementary benefit with differentiated preferences. No claim of spontaneous specialization from assigned capability differences. Report contrary results. This comparison cannot separate additional peer information from using it as incentive.
