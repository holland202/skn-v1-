# SKN-DIVERSITY-002 · task-local learning without role assignments
Prospective, before implementation or testing. Reuse SKN #18 commit 08c4db2fd0f86660b2f8d2a66d0bb0726a57867a, examples/diversity-001 sim.cpp and table.txt. Same 64 square torus, hub, 8 searchers and 160 ticks, clean links only. Fresh matched seeds 72200000 through 72200255. Stable and reversed terrain rates after tick 80. Frozen TLM-004 cached inference on (20% blend) and off. Six teams x 256 x 2 x 2 = 6144 team runs.
- Frozen Generalists (ordinary terrain estimates still update), Mapper, adaptive Mapper (adaptive_map exactly as in #18).
- Independent learners all start as identical Generalists. Every 20 moves reset the unknown-cell bonus to .10 plus twice the difference in smoothed personal hit rates for destinations unknown vs known to this walker at choice time. Use cumulative counts with 1 hit and 4 trials prior per group, clamp bonus to [0,1]. Only own rewards train this coefficient. Reset all state between tasks.
- Sham learning reverses the 20 individual rewards in each block before pairing them with the same agent's original action features. Destroys temporal alignment, preserves block totals, not a perfect null.
- Pooled uses one common coefficient from pooled counts. Ideal aggregate control, extra exchange uncosted.
Measure behavioral differences by testing each coefficient on the same 20 hypothetical greedy choices: unreported cell versus known cell ahead by .025,.075,...,.975 in pre-bonus score. Strictly higher wins. Mean pairwise fraction of differing responses across 28 pairs after 160 moves. These diagnostic probes never feed back. Also report after 80 and 140 moves. This is only learning in one programmed dimension, not invention of unrestricted strategies.

Primary condition shifted maps with GPT. Paired t intervals over 256 world seeds, two-sided 99% per contrast (Bonferroni five). Support if wholly positive, refute if wholly negative, else unresolved.
1. Learner final disagreement exceeds sham.
2. Learner finds more than frozen Generalists.
3. Learner finds more than sham.
4. Learner finds more than pooled.
5. Mapper finds more than learner.
Other cells descriptive. Count unique finds, duplicated moves and transfers. No tuning. Require complete paired grid, original baselines unchanged, matching first 20 steps across Generalist variants, matching pre-shift prefixes, zero frozen and pooled disagreement, exact repeated run and rejection of corrupted total. Preserve negative findings. Report repairs. Author self-test, simulation only.
