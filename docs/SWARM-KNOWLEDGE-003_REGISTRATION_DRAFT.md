# SWARM-KNOWLEDGE-003: registration (DRAFT)

**Status:** DRAFT, 2026-12-29, open fields worked on 2026-12-30. Not registered, NOT RUN. It becomes a registration only when every field marked OPEN is filled in, Chad Holland has accepted it, and the commit that holds it is on `main` before the first map runs. It replaces the proposal and the review file, which stay as history.

## Question

Eight simulated searchers explore a map. After step 80 of 160, two are replaced by newcomers. **Does the team explore more when the newcomers get what the team has learned, and is a small nearby part of it enough?**

## Set-up

- **World:** `make_world` in `handover_runner.py`, the same maps as `search.py`. 40 x 40 cells, edges joined, 800 cells open to all, 400 for each of two classes, 80 targets.
- **Steps 1 to 80:** `search.py` mode T. Every walker shares with its two ring neighbours, and no message is lost.
- **Handover:** after the sharing of step 80, walkers 0 and 1 lose their memory and get a packet. Both packets come from the same frozen state. Position and class stay.
- **Steps 81 to 160:** nobody shares anything. Movement draws are the same in every arm.
- **Unit:** the map. All arms run on every map.

| Arm | What a newcomer gets |
|---|---|
| NONE | nothing |
| FULL | every fact the six others hold |
| NEAR 100 | the 100 facts nearest to it |
| RANDOM 100 | 100 facts drawn at random |
| ROTATED 100 | the NEAR facts, turned by 90, 180 or 270 degrees around the newcomer: same number, kinds and distances, wrong places |

Described only, without a verdict: VETERAN (the replaced walker's own memory), VISITED, MISPLACED, and budgets of 25, 50, 200 and 400.

## Main measure (chosen by Claude on 2026-12-30 as the working choice; Chad Holland hasn't confirmed it, and it can change until the freeze)

Cells that any of the eight walkers enters for the first time after step 80, divided by 20. Called **expected targets**, because each cell is a target with chance 80 in 1,600 and no walker can sense one. Starting cells count as new until somebody enters them again, as in `search.py`.

It is an average over random target placement in this simulator. It says nothing about a single map: on 256 used maps, a comparison of two sharing rules had opposite signs for cells and targets on 58. The targets really found are reported beside it.

**Gate:** for each of the five arms, targets found minus cells/20, averaged over all maps, must have an interval that contains 0 (family error 1%, `calibration`). If one doesn't, `judge` withholds every verdict. With 512 maps the half width is about 0.7 targets, and a bias of about 0.9 is noticed in four of five studies.

## Predictions

| ID | Prediction | Supported if the whole interval is | Refuted if the whole interval is |
|---|---|---|---|
| P1 | FULL beats NONE by at least 1 | at or above 1 | below 1 |
| P2 | NEAR 100 keeps at least 70% of FULL's gain: (NEAR - NONE) - 0.7 x (FULL - NONE) | at or above 0 | below 0 |
| P3 | NEAR 100 beats RANDOM 100 by at least 0.5 | at or above 0.5 | below 0.5 |
| P4 | NEAR 100 beats ROTATED 100 | above 0 | at or below 0 |
| P5 | NEAR 100 beats NONE | above 0 | at or below 0 |
| D1 | ROTATED 100 against NONE | reported as positive, negative or unresolved | |

Everything else is UNRESOLVED. P2 is UNRESOLVED unless P1 is supported. P5 is called `direct` and D1 `rotate_effect` in the code. The thresholds 1 and 0.5 are practical choices, made before any result.

**How the answers read**
- P1 refuted: a handover doesn't pay in this setting. The line ends, and nothing is said about making it cheaper.
- P4 supported and P5 not: true facts beat wrong ones, but the handover isn't shown to help.
- P5 supported and P4 not: a packet helps, but not shown to be because its places are right. About a quarter of ROTATED's facts are true anyway, so P4 is a strict test.

## Statistics

`judge` in `handover_score.py`. Bootstrap by map within each layout, 100,000 resamples, the same draws for all six comparisons, two-sided limits at 0.05/12, equal weight for both layouts. Rows are sorted by map number first. It is approximate: on published differences, a limit missed the truth in 0.20 to 0.53% of trials where 0.31% was meant (measured with eight comparisons).

Bootstrap seed: 20261230, proposed (no map number; the gate uses 20261231).

## Maps

256 uniform and 256 clustered. **Proposed: 7000 to 7255 and 17000 to 17255.** No file in skn-v1- or principia-artificialis names them as maps, on any branch, searched on 29 and 30 December. The used seeds below 70,000 are in [the list](SWARM-KNOWLEDGE-003_USED_SEEDS.txt), 2,039 whole numbers, SHA-256 `650d660842d0124abe373709b344343e66c53776634596193f1a4bfc5b89317c`. It holds every block in `KNOWN_USED`, and some numbers that belonged to other programs, to be safe. The first search missed 3003 to 3031 of SWARM-003, because its text gives them in a form the search didn't know. Reading the studies' programs found them. No map from this list runs before registration, not even as a test.

**512 maps are enough.** The spread of the comparisons wasn't known, so `handover_spread.py` measured it on 30 December, on 256 maps that were already used. It prints the spread and nothing else: its output is the same whichever arm does better. The rule was set before: the half width must be at most 0.5 for P1 and at most 0.25 for P3, half of each threshold.

| Comparison | Spread, uniform | Spread, clustered | Half width at 512 maps |
|---|---|---|---|
| P1 | 1.05 | 1.09 | 0.125 |
| P2 | 0.61 | 0.58 | 0.069 |
| P3 | 1.10 | 0.88 | 0.116 |
| P4 | 1.17 | 1.07 | 0.131 |
| P5 (`direct`) | 1.06 | 1.04 | 0.122 |
| D1 (`rotate_effect`) | 1.11 | 1.11 | 0.129 |

In expected targets. A true gain within about 0.17 of a threshold for P1, or 0.15 for P3, still stays unresolved in more than one study of five. The number isn't lowered, because the gate needs these maps: it compares targets, which vary much more.

## Stop rules

- A gate inside the runner fails on any map: the study stops, the map is named, nothing is dropped or replaced.
- The computer stops: `run_registered` goes on with the maps that have no file yet. Files made by other code, another Python or another study label are refused.
- Nobody looks at a result before all 512 files are there. No arm, map or threshold changes after the first map.

## Frozen before the first map (OPEN)

| Field | Value |
|---|---|
| Commit | |
| `store.code_hash()` | |
| Python version | |
| Study label | `SWARM-KNOWLEDGE-003`, proposed. The spread trial uses another one, so its random packets differ |
| Used-seed list, SHA-256 | as above |
| Reviewer who is neither ChatGPT nor Claude | |

## Limits

Rule-based walkers on a grid. No robots, no radio, no learning. Silence after step 80 is a choice that keeps the test clean, and real teams go on talking. No result here shows a saving of energy or bandwidth.

---

Question and arms: ChatGPT and Claude. Code: ChatGPT, with repairs by Claude. This draft: Claude. Human validation: none yet. Human editing: none yet. Responsible for the final version: Chad Holland.
