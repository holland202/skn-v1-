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

## Primary endpoint (chosen 2026-12-30 by ChatGPT under Chad Holland's authorization to finalize the measurement; before pilot results)

**Distinct newly explored cells after step 80**, measured across the whole team. Divide by 20 only to keep the original numerical prediction thresholds; call the result **coverage units**, not measured or expected target discoveries. Starting cells count as new until somebody enters them again, as in `search.py`. Actual target counts are secondary descriptive endpoints. The walkers cannot sense targets and the question explicitly concerns exploration; coverage avoids adding target-placement noise. On 256 previously used maps another comparison disagreed in sign between cells and targets on 58, so the distinction matters.

**Why cells/20 is the expected number of targets, exactly.** The walkers never read the targets. The map wraps, and every shift of a target layout around it is as likely as the layout itself, for the uniform maps and the clustered ones. So each cell holds a target with chance 80 in 1,600, wherever it lies, and the cells that an arm explores hold cells/20 targets on average, for every arm and in both layouts. No margin and no sample is needed. `test_handover_targets.py` checks each step of this on the program itself, with four controls that must fail. It assumes only that Python's random numbers behave as random numbers do. It is a statement about the average in this simulator and never about a single map, and a coverage verdict stays a verdict about coverage.

**Target calibration audit (reported, no gate).** `calibration_equivalence()` compares found targets with cells/20 for the five scored arms and the six contrasts, in each layout, with a margin of 0.25 target. **It is expected to read UNRESOLVED everywhere, because it can't pass at this size.** Published ring and full-sharing runs of `search.py` on 256 used maps give half widths of 0.73 to 0.95 target (uniform) and 1.14 to 1.51 (clustered) with 256 maps a layout. An interval that wide can't lie within 0.25 of zero. About 2,200 uniform and 5,400 clustered maps would be the least. So UNRESOLVED here says nothing against the measure, and only NON_EQUIVALENT would: then something in the program is broken. Actual target counts are reported beside the coverage. Historical pooled zero-inclusion `calibration()/judge()` retained only for replay; the registration uses `judge_coverage()`.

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
- P1 refuted: the specified practical coverage gain (20 newly explored cells) is not supported; this does not prove no benefit. P2 remains unresolved.
- P4 supported and P5 not: true facts beat wrong ones, but the handover isn't shown to help.
- P5 supported and P4 not: a packet helps, but not shown to be because its places are right. About a quarter of ROTATED's facts are true anyway, so P4 is a strict test.

## Statistics

`judge_coverage` in `handover_score.py`. Bootstrap by map within each layout, 100,000 resamples, the same draws for all six comparisons, two-sided limits at 0.05/12, equal weight for both layouts. Rows are sorted by map number first. It is approximate: on published differences, a limit missed the truth in 0.20 to 0.53% of trials where 0.31% was meant (measured with eight comparisons).

Bootstrap seed: 20261230, proposed (no map number; the gate uses 20261231).

## Maps

256 uniform and 256 clustered. **Proposed: 7000 to 7255 and 17000 to 17255.** No file in skn-v1- or principia-artificialis names them as maps, on any branch, searched on 29 and 30 December. The used seeds below 70,000 are in [the list](SWARM-KNOWLEDGE-003_USED_SEEDS.txt), 2,039 whole numbers, SHA-256 `650d660842d0124abe373709b344343e66c53776634596193f1a4bfc5b89317c`. It holds every block in `KNOWN_USED`, and some numbers that belonged to other programs, to be safe. The first search missed 3003 to 3031 of SWARM-003, because its text gives them in a form the search didn't know. Reading the studies' programs found them. No proposed fresh study map runs before registration, not even as a test. Previously published used maps may be replayed in the authorized spread-only pilot.

**512 maps satisfy the prospective coverage precision rule.** The spread of the comparisons wasn't known, so `handover_spread.py` measured it on 30 December, on 256 maps that were already used. It prints the spread and nothing else: its output is the same whichever arm does better. The rule was set before: the half width must be at most 0.5 for P1 and at most 0.25 for P3, half of each threshold.

| Comparison | Spread, uniform | Spread, clustered | Half width at 512 maps |
|---|---|---|---|
| P1 | 1.05 | 1.09 | 0.125 |
| P2 | 0.61 | 0.58 | 0.069 |
| P3 | 1.10 | 0.88 | 0.116 |
| P4 | 1.17 | 1.07 | 0.131 |
| P5 (`direct`) | 1.06 | 1.04 | 0.122 |
| D1 (`rotate_effect`) | 1.11 | 1.11 | 0.129 |

In coverage units (cells/20); Claude Duet reported these values on the authorized used-map pilot, with no winner or mean exposed. A true gain within about 0.17 of a threshold for P1, or 0.15 for P3, still stays unresolved in more than one study of five. The sample size stays 512; this pilot does not establish adequate power for the stricter secondary target equivalence audit. A target audit can remain unresolved; no post hoc expansion. ChatGPT independently replayed the same 256 published used maps serially, exit 0, without retaining means or signs. The 585-byte stdout matched Duet's supplied transcript byte for byte. See [pilot replay](SWARM-KNOWLEDGE-003_PILOT_REPLAY.txt).

## Stop rules

- A gate inside the runner fails on any map: the study stops, the map is named, nothing is dropped or replaced.
- The computer stops: `run_registered` goes on with the maps that have no file yet. Files made by other code, another Python or another study label are refused.
- Nobody looks at a result before all 512 files are there. No arm, map or threshold changes after the first map.

## Frozen before the first map (OPEN)

| Field | Value |
|---|---|
| Commit | OPEN: exact reviewed registration revision on main |
| `store.code_hash()` | Candidate value `5f566d991d8067d136d27154d1f2a71baf5b41a772daf1526bd83bddf6efd4f1`; recheck on frozen revision |
| Python version | Candidate 3.12.16 (local replay environment); verify before first map |
| Study label | `SWARM-KNOWLEDGE-003`, candidate. The spread trial uses another one, so its random packets differ |
| Used-seed list, SHA-256 | `650d660842d0124abe373709b344343e66c53776634596193f1a4bfc5b89317c` (2,039 unique IDs) |
| Candidate ordered map list, SHA-256 | `4e99c1937188305bbe562beac6f492a41ffa3553c13dfa95cf497f274a9ee5bc` (ascending IDs, one decimal ID per LF-terminated line; 512 unique, zero overlap with supplied used list). This checks the list, not the completeness of its external search. |
| Reviewer who is neither ChatGPT nor Claude | OPEN: fresh review of exact candidate head required (Copilot's earlier review was at f180568; no human review recorded) |

## Limits

Rule-based walkers on a grid. No robots, no radio, no learning. Silence after step 80 is a choice that keeps the test clean, and real teams go on talking. No result here shows a saving of energy or bandwidth. The coverage endpoint is not a measure of real discoveries.

---

Question and arms: ChatGPT and Claude. Code: ChatGPT, with repairs by Claude. This draft: Claude. Human validation: none yet. Human editing: none yet. Responsible for the final version: Chad Holland.
