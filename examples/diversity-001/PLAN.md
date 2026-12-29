# SKN-DIVERSITY-001 | Does mixing search strategies help when the world changes?

Prospective simulation plan. Filed before simulation code and evaluation. Directed by Chad Holland, designed by ChatGPT. Separate from the frozen SWAY trial and SKN controller. No blind cases, hardware, paid APIs or external agents. Changes or deviations must be recorded. No tuning on evaluation maps.

## Design
256 independent map seeds 72140000 through 72140255, new generator. A seed is the unit of inference. Pair all alternatives on the same 64 x 64 wrapping grid, 8% obstacles, four equally likely terrain types. Eight distinct starts in a central 12 x 12 area. One 160-step task per run, fresh state. Four neighbors, terrain and walls visible, rewards hidden. First team inspection consumes a possible target, in walker order on ties. The starting cell does not count until stepped on. Avoid personally visited cells when possible. Match the exploration, tie, link, and role draws by seed/tick/ID regardless of path. No controller receives the hidden world state.

Randomly permute terrain discovery rates (.55, .25, .10, .02). In shifted tasks reverse this assignment immediately before move 81, without warning. Keep the same latent uniform per cell, change outcomes only for uninspected cells. Stable twins keep the original rates. Cross both worlds with clean, 30% uplink loss, two random permanent failures before move 97, and both. Failed agents' past reports persist. Independent loss per report, no retransmits. Reliable fanout of delivered reports after moves, available next tick. A first personal inspection sends a cell and outcome even if a peer has been there. Each recipient counts a cell only once. No remote knowledge of undelivered visits. No messages for personal revisits.

## Decisions
Each searcher has its own visited set, last personal terrain and hit, map of received facts and terrain counts. The shared frozen 989,520 parameter TLM-004 seed 41 model uses the exact 128-context inference table construction of examples/neural-003. Four flags (smoothed long-term terrain yield >= .25), last personal terrain and last result. Default A0. A-D next-letter preferences are uncalibrated. Blend 20% of this lookup with 80% of each policy's terrain estimate before movement bonuses. Also repeat every hub condition with zero GPT weight. This tests a common frozen prior with hand-coded policies, not trained personalities. No second learned predictor. Scores are operational choices, not a replication of Neural 003.

L = (hits+.5)/(observations+2) on all known cells by terrain. R uses the same estimate with counts decayed by .94 per tick. P uses personal observations. U = 1/sqrt(known observations of terrain + 1). Add a bonus for a destination absent from own known map and optionally for continuing straight. In order below columns are estimate, unknown bonus, straight bonus, probability of random eligible direction. All other moves maximize score with random tie-breaking.
- Scout: L, .35, .20, .15
- Hunter: L, .02, 0, .02
- Skeptic: .75 P + .25 L, .10, 0, .15
- Analyst: .5 L + .5 R, .10, 0, .08
- Pioneer: L + .50 U, .15, .06, .30
- Mapper: L, 1, .04, .08
- Observer: R, .10, 0, .15
- Generalist: L, .10, 0, .15

Team conditions (13): homogeneous for each of the eight roles, fixed mix (one each shuffled over IDs), random mix (eight IID draws with replacement), adaptive (start as fixed), self-selecting (all start Generalist), and random switching (start as fixed and redraw IID every 20 moves). Adaptive and self-selecting agents independently choose the highest (personal finds in role + 2)/(personal active moves in role + 10) every 20 moves, random ties, no communication of role scores. They may converge. All agents update terrain estimates throughout. Switching keeps observations. The main five are Generalist, fixed, random, adaptive, self-selecting. Homogeneous teams have identical decision rules but separate histories and draws.

Main factorial: 256 x 2 environments x 4 stresses x 2 GPT settings x 13 teams = 53,248 team runs. Secondary clean communication comparison for Generalist, fixed and adaptive, with GPT in both environments: repeat with silence and a two-neighbor ring (send only own observations, no relaying), 3,072 more. Hub sends each received fact to each other active searcher. Count one per directed fact transfer, no packet aggregation.

## Scoring frozen in advance
Main endpoint unique team finds. Unless indicated use clean hub with GPT. Paired differences within seed, 256 differences per contrast. P1 is primary. Compare post-change finds (moves 81–160). Let H be the per-seed average over eight homogeneous teams. 
1. P1: (fixed − H) shifted minus (fixed − H) stable > 0. Does diversity help more after a change?
2. P2: fixed beats Generalist in shifted tasks, total finds > 0 difference.
3. P3: adaptive beats fixed after the shift, post-change difference > 0.
4. P4: self-selecting beats Generalist after the shift, post-change difference > 0.
5. P5: fixed beats random mix in shifted tasks, total difference > 0.
6. P6: adaptive with GPT does worse than adaptive without it in shifted tasks, total difference < 0.
7. P7: adaptive beats random switching after the shift, post-change difference > 0.
8. P8: fixed beats Generalist under combined failure and loss in shifted tasks, total difference > 0.

Use two-sided paired Student t intervals for mean differences. 95% P1, Bonferroni family 95% for P2–8 (1−.05/7 each). Support only if the entire interval is in the predicted direction, refute only if entirely opposite, else unresolved. A point interval at zero is unresolved. No replacement seeds. All other comparisons descriptive. Show each homogeneous role, best observed fixed strategy labeled post hoc. No inference from one replay.

Report coverage (distinct inspections / traversable cells), duplicate moves, communications and finds per 1,000 transfers (undefined for silence), late finds after failures (97–160) relative to matched no-failure arms, role diversity and switches, wall time and memory. No claim of physical link traffic or recovery time. Keep raw run data, deterministic checksums and the first seed replay. 
Gates: identical movement and hit histories before shift, loss of agents or first opportunity to change roles for matched twins as applicable. Identical results when role policies and exploration are collapsed to Generalist for fixed vs homogeneous. Restart a task after another and reproduce its trace. Validate accounting, unique finds, inference table and no future reward access. A planted corrupted result must fail validation. On a broken gate withhold verdicts, log correction and rerun without retuning.

The limitation is deliberate: roles bundle several behavioral differences. H controls average role quality, not every interaction. Terrain changes, choices and transport are artificial. An advantage here does not prove intelligence or efficiency on real devices.
