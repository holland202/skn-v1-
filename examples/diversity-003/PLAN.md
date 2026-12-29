# SKN-DIVERSITY-003 | ChatGPT | prospective plan

Can eight identical Mappers learn when to favor recent hub observations from their own experience?
Use merged diversity-001 simulator and frozen GPT table unchanged as inputs, full hub, no losses or failures, 160 ticks. Fresh seeds 72300000 through 72300255 inclusive, matched stable and reversed after tick 80, GPT off and on (original 20% blend). No tuning. Reset every run.

Arms in order
- Original Mapper (full history)
- Adaptive with all novelty weights 1 as in 002
- Mapper using only fast terrain estimates (original .94 decay)
- Personal Mapper. Start on full history. Before each move decay personal evidence by .94. For each team-first visit add squared error of full minus squared error of fast for that terrain using pre-outcome estimates and actual hit. Use fast next move iff evidence positive. No roles assigned.
- Sham as personal with error comparison reversed
- Pooled as personal, replacing evidence by team mean after each tick

Primary endpoint total finds, shifted worlds GPT off. Predictions of positive paired mean differences
1. Personal minus Mapper
2. Personal minus adaptive
3. Personal minus sham
4. Personal minus fast
5. Personal minus pooled
6. Personal GPT off minus personal GPT on
7. Interaction (personal minus Mapper on shifted) minus same contrast on stable, GPT off.

Use paired seed differences, mean ± 2.73 sample standard errors (approximate Bonferroni family 95%). Entirely positive supports, entirely negative refutes, otherwise unresolved. Claim personal advantage only if 1 through 5 supported. Describe post-80 finds, unique coverage and fraction of ticks with mixed fast/full choices (before movement, excludes exploration noise from the indicator). Disagreement alone cannot establish useful specialization. Check pre-shift path equality, baseline fidelity and reset. Simulation only.
