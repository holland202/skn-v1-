# Can eight different strategies beat one shared rule?

**SKN-DIVERSITY-001 · preliminary, self-tested simulation.** Eight walkers have separate histories and a common map of reported observations. They can start in eight roles, change roles using personal success rates, and consult a single frozen TinyStories model. All of the roles and switching rules were programmed. This is a standalone experiment. No SKN controller was changed, and no physical devices were involved.

**Main finding.** Mixed roles helped against eight Generalists. We did not establish that diversity itself is especially valuable when the environment changes. In a second experiment on new maps, giving every adaptive role a stronger preference for unreported cells was more useful than relying on role changes alone. No clear gain from adding GPT.

## How to read the numbers

A find counts once per team. These are mean finds in 160 moves per walker. Eight healthy walkers get 1,280 moves in total. Every row below uses the shared hub, no lost reports or failed walkers, and a reversal of terrain quality after move 80. All rows use the shared frozen model except where specified. Dashes denote untested combinations. Each column averages different maps, so compare teams **within** a column.

| Team | First 256 maps | New 256 maps | Duplicate moves on new maps |
|---|---:|---:|---:|
| Eight Generalists | 250.42 | 248.44 | 350.48 |
| One of each role, fixed | 264.94 | 262.35 | 309.41 |
| Random roles with replacement | 264.88 | — | — |
| Start as Generalists and choose roles | 261.34 | — | — |
| Start with eight roles and adapt | 267.40 | 265.62 | 302.63 |
| Eight Mappers | 288.12 | 286.69 | 208.13 |
| Mappers with a weaker preference for unknown cells | — | 263.86 | 318.00 |
| Fixed roles with the Mapper preference | — | 280.48 | 231.42 |
| Adaptive roles with the Mapper preference | — | 283.35 | 224.24 |
| Eight Mappers without GPT | 286.63 | 289.66 | 208.67 |

The Mapper gives a large bonus to neighboring cells absent from its record of team visits. This does not guarantee that a cell is new. Two searchers can choose the same cell simultaneously and messages can be lost. A duplicate is any move onto a cell already inspected by the team, including same-tick collisions after the first arrival. A role is a scoring policy. For example, an Observer emphasizes recent results, a Skeptic emphasizes personal evidence, and a Scout favors straight travel. Every 20 steps, an adaptive walker ranks roles by its own smoothed success in that task. The eight adaptive walkers ended with 5.23 distinct roles on average in the new maps. The simulation resets between tasks.

### Initial predictions

[Registered plan](PLAN.md) · [Per-map differences](paired.csv) · [Full precision](predictions.csv) · [All 220 conditions](summary.csv)

The primary comparison used the average of **all eight** single-role teams as its control. The fixed mix's second-half advantage over that control went from −1.31 on stable maps to +1.15 on shifted maps. Their difference is too uncertain to establish the predicted interaction. It is possible to beat a Generalist baseline without outperforming the typical specialist baseline.

| ID | Paired difference in finds | Estimate [interval] | Verdict |
|---|---|---:|---|
| P1 | Shifted minus stable, second-half benefit of the fixed mix over the homogeneous average | +2.46 [−0.13, 5.05] | Unresolved |
| P2 | Fixed mix minus Generalists | +14.52 [9.10, 19.94] | Supported |
| P3 | Adaptive minus fixed, second half | +2.34 [−1.59, 6.28] | Unresolved |
| P4 | Self-selecting minus Generalists, second half | +7.89 [3.76, 12.03] | Supported |
| P5 | Fixed minus random mix | +0.06 [−5.26, 5.38] | Unresolved |
| P6 | Adaptive with GPT minus without, predicted negative | +0.64 [−5.08, 6.36] | Unresolved |
| P7 | Adaptive minus random switching, second half | +3.73 [0.17, 7.29] | Supported |
| P8 | Fixed mix minus Generalists, two failures and 30% uplink loss | +11.45 [6.23, 16.67] | Supported |

P1 uses a 95% interval. P2–P8 use 99.286% intervals (Bonferroni). P7 compares against redrawing every 20 moves. Relative to that control the adaptive agents switch less often, so P7 cannot isolate the value of reward feedback by itself. No claim that adaptation beat fixed roles.

### Separate confirmation after seeing the first results

The first study highlighted Mapper after examining all teams. [Five new predictions](FOLLOWUP.md) were committed before generating 256 additional maps. All were scored on shifted maps only. Intervals are 99%, paired within seed. [Full precision](followup_scores.csv)

| ID | Difference in total finds | Estimate [interval] | Verdict |
|---|---|---:|---|
| F1 | Mappers minus adaptive | +21.07 [15.59, 26.55] | Supported |
| F2 | Mappers minus weaker-bonus Mappers | +22.83 [17.77, 27.88] | Supported |
| F3 | Adaptive with stronger bonus minus adaptive | +17.73 [12.99, 22.47] | Supported |
| F4 | Mappers minus adaptive with stronger bonus | +3.34 [−1.73, 8.42] | Unresolved |
| F5 | Mappers with GPT minus without, equivalence margin ±3 | −2.97 [−8.14, 2.20] | Unresolved |

In F3 the only scoring change was setting every role's unknown-cell bonus to 1. The adaptive teams made **78.38 fewer duplicate moves** per task. Both versions shared reports. The comparison identifies the effect of using that information differently, without isolating the effect of the hub itself. F4 leaves a meaningful gap possible in either direction. F5 cannot establish equivalence or rule out harm.

### Communication and stress tests

These are descriptive results for adaptive teams in the first 256 shifted maps with GPT. Silence yielded 236.71 finds, two-neighbor sharing 248.41 and the hub 267.40. The hub gets more traffic by design. It averaged 9,660 directed transfers per task, 27.68 finds and 709.89 new recipient-cell records per 1,000 transfers. These are logical counts, not bandwidth, information in bits or a causal reward per message.

With 30% uplink loss, adaptive teams found 263.95. Removing two walkers before move 97 yielded 243.36, and both stresses together yielded 238.09. Over the last 64 moves with two removals and otherwise reliable communication, they retained 76.61% of the intact team's finds with 75% of its movement budget. There was no replacement or time-to-recovery test.

## Reproduction

Work in this directory in a disposable copy. No network is needed for the archived table or statistics. The archive contains one row per scored run. The 56,320 initial and 2,048 follow-up runs share maps across arms, so there are **512 independent map seeds** across two separate studies. Repeated checks are excluded.

- Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3. GNU g++ 14.2.0 with OpenMP, Linux x86_64. No GPU.
- Quick read-only second calculation using the standard library: `python audit.py`. Checks archive hashes, all 13 paired estimates, Student t masses via a cosine integral, classifications and adaptive role choices on the example traces.
- Check the archived output with `gzip -dc raw.csv.gz > raw.csv` followed by `sha256sum -c DATA.sha256` and `sha256sum -c FOLLOWUP.sha256`. Recompute the first scores with `python score.py raw.csv.gz`. This writes new summaries.
- Full regeneration in a fresh copy, from the stored inference table:

```bash
bash run.sh
python confirm.py
cmp raw.csv <(gzip -dc raw.csv.gz)
sha256sum -c FOLLOWUP.sha256
python audit.py
```

- For new model inference, obtain [the TLM-004 seed 41 checkpoint](https://github.com/holland202/principia-artificialis/blob/254a5f111487034dbb43bd00fe9f40f980257b8e/hf/model.safetensors) separately and pass its absolute path to `bash run.sh /absolute/path/model.safetensors`. The model is not bundled. make_table.py verifies SHA-256 and builds 128 distributions. run.sh requires the archived table hash, so floating-point differences on other systems may stop the check. Use a separate copy for the archived-table run. This is the token rebuild, not the byte-level model. GPT contributes a 20% blend to terrain scores only on eligible greedy choices, before movement bonuses. There is no text generation, weight update or on-device timing. These results cannot be compared numerically with Neural 003's different task and trained predictor.
- The follow-up driver compiles the same core twice, with and without bonus overrides, verifies that the five untouched conditions give identical rows, and saves confirm.csv. Both studies keep one prespecified replay. trace.csv and confirm_trace.csv record one row per move in the illustrated arms. IDs and cells start at 0, ticks at 1. Cell index = 64*y+x, with wrapping. Role IDs follow PLAN.md in order. world.csv is the initial study's first map only.
- Raw columns: shift, loss, fail, gpt are binary, net gives routing, b1–b8 count finds in consecutive 20-step blocks, r0–r7 count active moves by role, post covers 81–160, late 97–160. up includes lost reports. down counts directed peer deliveries or hub fanout. useful counts new cell records received. initial/final count distinct active roles. p20, p80, p96 and path are rolling trajectory fingerprints for matching, not secure content hashes. Hardware overhead cannot be inferred from process timings. See run.txt for aggregate simulator wall and CPU time and peak process memory on this host.

### Evidence and limitations

[Plan commit](https://github.com/holland202/skn-v1-/commit/20878b79f7532cb0de99381a26de3749c7716faf) · [First code](https://github.com/holland202/skn-v1-/commit/70cd858c5c7b5a36b267348b014cfb5044f87712) · [Correction](CORRECTION.md) · [Corrected scorer](https://github.com/holland202/skn-v1-/commit/1190b8aeb4c9662a924fd7762b29392dd8331fe2) · [Follow-up plan](https://github.com/holland202/skn-v1-/commit/60fbeca4b73ad024f356f131de4946276218b38e) · [Follow-up code](https://github.com/holland202/skn-v1-/commit/8b8af62611808de17b5eb4bb6734d3afe1699643).

The first replay checker failed before scoring due to a pandas attribute collision. The corrected rerun reproduced raw.csv, trace.csv and world.csv byte for byte. Corrupted totals, a mismatched prefix and wrong traffic failed validation. Roles collapsed to the same rule reproduced Generalist trajectories, a restart reproduced the adaptive result and matched prefixes agreed. A role switch uses a score from past outcomes and can change later decisions. Policies see neighboring terrain and known reports. The simulator assigns rewards only after movement choices.

One synthetic generator, one architecture and checkpoint, a fixed hand-coded interface, a single change time, abundant targets and no physical network costs. The mechanism may behave differently when targets replenish or when retracing a path is valuable. This is author self-testing under Chad Holland's direction using ChatGPT. Neither independent review nor physical validation has been performed.
