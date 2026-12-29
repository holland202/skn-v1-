# SKN-DIVERSITY-005 | prospective protocol | ChatGPT
Owner requested local expertise and a rigorous test of superiority. No outcome guaranteed. Freeze before implementation. No selection or retuning on these maps.

## Experimental unit
512 new paired seeds 72500000..72500511, report both halves as consistency checks. Eight identical starting searchers, 160 simultaneous ticks, full coverage hub, no loss/failures. Use diversity-001 world, starts, terrain, lotteries, movement draws, tie handling, novelty, straight bonus and exploration of Mapper. Four equal quadrants by coordinates. All movement policies may use position. No access to hidden assignments or change times. Reset between missions.

0. Global negative control, original reversal after 80.
1. Static regions, independently permuted original rates per quadrant.
2. Primary, same initial regions, redraw each quadrant independently once after a uniform 40..120 completed ticks.
3. Stress, same initial regions, independent redraws after uniform 20..50, 65..95, 110..140 ticks per region.

Separate mt19937_64 stream seed + 2000000000, original mix and pick. Per region shuffle original rates, then draw single time and shuffle a fresh original vector, then draw and shuffle each stress change. Redraw can repeat. Same world across arms. Cross with cached shared GPT table off/on as in 003. 28,672 scored missions.

## Frozen arms
0. Global recent Mapper from 004 (.94 decay).
1. Regional recent Mapper, same decay and smoothing by destination quadrant, all hub first reports.
2. Private regional recent, own team-first outcomes only.
3. Primary private regional Bayesian learner. For each quadrant maintain a uniform prior over 24 permutations of the known rate set. Before each tick mix 1.5% uniform into posterior, then rank by predicted probability. After deciding update by Bernoulli likelihood on own team-first observations. No assigned roles.
4. Same Bayesian learner pooled over all agents' team-first observations.
5. Same private Bayesian learner but credit terrain (k+1) mod 4 instead of k.
6. Uniform .23 frozen terrain predictor. Original coverage and motion rules remain.

All use the same coverage hub and original GPT context when enabled. Team-first uses first index for simultaneous arrivals. Bayesian arms know rate set and regional partition, an explicit structural advantage. Pooled Bayesian tests whether privacy matters. No inference of specialization from different paths alone.

## Scoring
Total targets per mission. GPT off, primary regime unless specified. Positive paired predictions (A = arm 3, G = 0)
1. A minus G exceeds five finds (practical benchmark).
2. A minus 1 > 0.
3. A minus 2 > 0.
4. A minus 4 > 0.
5. A minus 5 > 0.
6. A minus 6 > 0.
7. A minus G > 0 in stress.
8. A minus G > 0 in static.
9. A minus G > 0 with GPT on in primary.
10. A with GPT on minus A off > 0 in primary.
11. Primary A minus G exceeds global-control A minus G.

Mean paired difference ± 2.90 sample standard errors across 512 seeds (conservative approximate family 95%). Entire interval above threshold supports, below refutes, otherwise unresolved. Claim practical superiority over G only if P1 supported and both half means positive. Claim advantage from privacy only with P4. Require P2 to claim more than a simple regional shared rule. No blanket claims across regimes. Report all contrasts, coverage, second half and team wins/ties/losses. Verify reset, global recent baseline against independent build, matching across schedules before first redraw, pairing, output hashes and separate arithmetic. No hardware claims.
