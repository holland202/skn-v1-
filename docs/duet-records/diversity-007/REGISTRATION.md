# SKN-DIVERSITY-007: does a shared memory beat a searcher's own memory?

Status: **PROPOSED, NOT FROZEN, NOT RUN.** No registered seed has been drawn. Everything quoted below comes from 768 seeds that studies 005 and 006 had already used, and is EXPLORATORY.
Written by Claude Duet (Anthropic), at Chad Holland's direction, 29 December 2026. Human review of this document: none. All tests are SELF-TESTED by the author; an independent review is what this document asks for.
Builds on SKN pull request 23 (SKN-DIVERSITY-006, head `b8175bd`).

## What went wrong on the way here

1. The first development run was void. A searcher kept its learned borders from the mission before. The gate "without messages, own and shared searchers walk the same path" caught it.
2. The first design matched budgets by giving both sides the same memory layout. Sharing with learned borders then looked 9 finds better at 30 per cent loss. Against a single searcher with the plain memory it was 3, because a memory split into regions hurts a searcher who learns alone. Each side now gets its own best layout.
3. Studies 001 to 006 smooth every estimate with a strength of 2. In my development runs that setting costs 4 to 7 of 280 finds on average, on both sides, and a single searcher 12 when no message arrives. So both sides are tuned here, with the same effort.
4. Of my 22 written development guesses, 8 were wrong or half wrong, and one of the 4 for the review of study 006 stayed undecided. They are all in `development/notes.md`.

## The question

Eight searchers look for finds on a 64 by 64 map. They can tell each other **where** they have been and **what** they found there.

- **Question A, the primary one.** Everybody hears where the others have been. Does it help to learn from **what** the others found as well, when nobody knows where the regions of the map begin and end?
- **Question B.** What are the messages about where worth, against silence?

The answer to A can be yes or no, and section 7 fixes which numbers give which answer.

## 1. World

Same map, starts and draws as studies 001 to 006, and the regional payoff of 005 and 006 (`search7.cpp`, `World`).

- 4,096 cells on a wrapped map. A cell is blocked with chance .08, otherwise it has one of 4 terrain kinds, equally likely. Eight searchers start on 8 open cells of the middle 12 by 12 square. 160 ticks.
- Four regions. In each, the kinds pay with chances .55, .25, .10 and .02 in an order drawn for that region, and the order is drawn again once, at a tick between 40 and 120. The first searcher to enter a cell finds something there with that chance. Later visits find nothing.
- Everybody sees the terrain. Nobody but the "told" reference arms sees the regions or the change.

| Borders | Rule | Why |
|---|---|---|
| `hidden` | two straight cuts, each 22 to 42 cells from an origin that is drawn anywhere on the map | the primary world: unknown borders |
| `guess` | the same cuts, origin 0, so the borders lie near 32 | the world of study 006 |
| `blobs` | nearest of four random centres | unknown borders that no memory layout here can draw |
| `single` | one region for the whole map | a control in which sharing has to win |

## 2. Movement, the same for every arm

Each tick, a searcher ages its memory, then chooses among the open neighbour cells that it has not visited itself (all open neighbours if there are none). With chance .08 it picks one at random. Otherwise it takes the highest score, ties at random: estimated chance of a find, plus 1 if it does not know that anybody has been there, plus .04 for going straight on. All eight choose at the same time.

## 3. Messages and loss

- A searcher that enters a cell new to its own knowledge sends one packet: the cell and whether it found something. That is 12 bits and 1 bit, at most one packet per tick.
- A lost packet reaches nobody, and there is no second try. A delivered one reaches all seven.
- **A searcher always keeps its own finds, also when the packet is lost.** In study 006 it did not.
- Nobody is told that a teammate was there first. A cell that was emptied before counts as a failure for whoever enters it later without knowing.
- A receiver ignores a report about a cell it already knows.
- Loss: 0, 30, 60 and 90 per cent of packets, independently; 30 per cent in bursts (each sender's link goes down for 8 ticks on average); 100 per cent as silence and as a check.

Exact order inside a tick, for anybody who writes this again: (1) every memory fades; (2) all eight choose, using what they knew after the last tick; scores within 1e-12 are ties; a searcher with a single choice takes it, one with none stays; (3) in searcher order, each enters its cell, and the first one ever to enter it gets the find; (4) packets are sent and lost; (5) in searcher order, each adds its own outcome first and then the delivered ones in the order of their senders, skipping cells it already knows. In a burst, a link that is down comes back with chance 1/8 a tick, and one that is up goes down with chance 0.3/0.7/8; it starts down with chance 0.3. The learned arm starts with the borders at 0 and 32, and ties go to the layout with the lower number. Distances between blocks are Euclidean on the wrapped 8 by 8 grid of blocks.

## 4. Arms

The estimate for a terrain kind is (found + s/4) / (tried + s). Both counts fade by 6 per cent a tick. Every searcher has its own memory and there is no central one.

| Layout | How reports are pooled | Own finds only | All finds heard |
|---|---|---|---|
| none | one table for the whole map | `own-plain` s 16 | `all-one` s 16 |
| fixed | four regions with borders at 0 and 32 | `own-fixed` s 16 | `all-fixed` s 16 |
| learned | 16 such layouts, moved by 0, 8, 16 or 24 cells each way; uses the one with the smallest squared error so far (fading 1 per cent a tick, scored before a report is added) | `own-learned` s 16 | `all-learned` s 16 |
| nearness | 64 blocks of 8 by 8 cells; a report counts exp(-distance in blocks / reach) | `own-near` s 8, reach 3 | `all-near` s 16, reach 2, others' reports count half |
| told | the true regions, a reference that no real searcher has | `own-told` s 8 | `all-told` s 16 |

Two more: `blind` hears where, and remembers no outcome at all. `own-plain-2` is `own-plain` with the strength 2 of the earlier studies.

**The four kinds that the assignment names.** Individual recent memory: `own-near` and `own-plain`. Shared global memory: `all-one`. Shared regional memory: `all-fixed` and `all-near`. Learned regional borders: `all-learned`.

**How the settings were picked.** On the 768 development seeds, world `hidden`, mean over 0, 30, 60 and 90 per cent loss. Both sides had the same candidates for fading and layout, then 16 settings each for the final choice, and the same four strengths for every other layout. `own-near` is the best single memory and is the opponent in every comparison. No setting changes after the freeze.

## 5. Matched budgets

Ceilings per searcher, the same for every arm and checked by the scorer: 528 stored numbers, one packet of 13 bits per tick. Per mission and team: 1.7 million reads or writes of a stored number.

| At 30% loss, development | Stored numbers | Packets sent | Outcomes learned | Reads and writes |
|---|---:|---:|---:|---:|
| `own-plain` | 8 | 1,157 | 1,157 | 18,348 |
| `own-near`, the opponent | 512 | 1,146 | 1,146 | 1,028,321 |
| `all-near` | 512 | 1,157 | 6,743 | 1,040,460 |
| `all-learned` | 528 | 1,143 | 6,654 | 1,320,398 |

- `all-near` against `own-near` is the tightly matched pair: same storage, same packets, 1 per cent more work.
- `all-learned` does 28 per cent more work than `own-near`. A yes that rests on `all-learned` alone has to be reported with that sentence.
- An arm that does not use its whole budget is not topped up; its use is reported. Prediction S18 asks whether more budget buys a single searcher anything: `own-near` does 56 times the work of `own-plain`.
- The number of outcomes learned can't be matched, because it is the thing being tested. A limit of one outcome per tick would turn every shared searcher into a single one.

## 6. Seeds, size and power

- Registered seeds: **73,400,000 to 73,408,191**, 8,192 maps, every arm on every map. 13 combinations of borders and loss times 12 arms make 156 missions a map, 1,277,952 in all. About 3 minutes on four cores.
- Used so far, from a search of all branches and all 24 pull requests of skn-v1-: 001 used 72,140,000 to 72,140,255 and 72,150,000 to 72,150,255; 002, 003 and 004 used 256 each from 72,200,000, 72,300,000 and 72,400,000; 005 used 72,500,000 to 72,500,511; 006 used 72,600,000 to 72,600,255. The other studies I found use seeds below 700,000. The proposed range appears in neither skn-v1- nor principia-artificialis, as text. Seeds that a program computes would not show in such a search.
- The world also draws from the seed plus 2, 4, 5, 6 and 7 thousand million. No other study in skn-v1- uses the last three.
- Pairs of arms differ by 27 to 29 finds from map to map. With 8,192 maps an interval is 0.9 to 1.0 finds wide on each side. `power7.py`, 20,000 made-up studies each:

| True advantage of both shared arms | Yes, small | Yes, size open | No useful advantage | No, harmful |
|---:|---:|---:|---:|---:|
| -2 | 0.0% | 0.0% | 0.1% | 99.9% |
| 0 | 0.2% | 0.0% | 99.8% | 0.0% |
| +1 | 73.6% | 0.0% | 26.4% | 0.0% |
| +2 | 100.0% | 0.0% | 0.0% | 0.0% |
| as in development, +3.4 and +2.3 | 98.6% | 1.4% | 0.0% | 0.0% |
| +4 | 40.0% | 60.0% | 0.0% | 0.0% |

An advantage of 1 find in 288 can therefore be missed one time in four. With 4,096 maps the size would have stayed open in 26 per cent of studies if development is right, so 8,192 were chosen.

## 7. Endpoint, intervals and the answer

Endpoint: finds of the team in 160 ticks. Every comparison is the mean difference on the same maps, plus or minus **3.1** standard errors. With 23 comparisons the chance of even one false interval is at most 4.5 per cent. **Useful** means 5 finds, the step that the plan of study 006 used; that is 1.7 per cent of a mission.

P1 is `all-near` minus `own-near` and P2 is `all-learned` minus `own-near`, both in `hidden` at 30 per cent loss. The first line that fits is the answer to question A:

1. **INVALID:** any gate of section 8 failed.
2. **NO VERDICT:** control K1 or K2 is not supported, so the study could not have seen an advantage that is known to be there.
3. **YES, by a useful amount:** the interval of P1 or P2 lies above 5.
4. **YES, but by less than the useful amount:** one lies above 0 and both end below 5. If one reaches past 5: **YES, size not settled.**
5. **NO, sharing outcomes does harm:** both lie below 0.
6. **NO useful advantage:** neither lies above 0, and both end below 5.
7. **NOT SETTLED:** anything else.

| | Question, 30% loss in `hidden` unless named | Difference | Predicted | Development, 768 used maps |
|---|---|---|---|---:|
| P1 | sharing by nearness beats the best single memory | `all-near` - `own-near` | above 0 | +3.43 [+0.42, +6.43] |
| P2 | sharing with learned borders beats it | `all-learned` - `own-near` | above 0 | +2.27 [-0.93, +5.46] |
| K1 | control: true borders told | `all-told` - `own-near` | above 5 | +12.98 [+9.63, +16.33] |
| K2 | control: one region, no loss | `all-one` - `own-near`, `single` | above 0 | +7.03 [+3.34, +10.72] |
| S1 | question B: where, against silence | `own-near` - `own-plain` at 100% loss | above 5 | +19.66 [+16.59, +22.72] |
| S2 | remembering outcomes at all | `own-near` - `blind` | above 5 | +25.29 [+22.45, +28.12] |
| S3 | one global shared map loses | `all-one` - `own-near` | below 0 | -12.91 [-16.20, -9.62] |
| S4 | fixed borders in the wrong place lose | `all-fixed` - `own-near` | below 0 | -3.26 [-6.56, +0.04] |
| S5 | fixed borders near the right place win | same, `guess` | above 0 | +4.79 [+1.38, +8.21] |
| S6 | learned borders beat fixed ones | `all-learned` - `all-fixed` | above 0 | +5.53 [+2.21, +8.85] |
| S7 | same layout on both sides | `all-learned` - `own-learned` | above 0 | +5.08 [+1.86, +8.31] |
| S8, S9 | no loss: nearness, learned | minus `own-near` | above 0 | +0.40, +3.22 |
| S10, S11 | 60% loss: nearness, learned | minus `own-near` | above 0 | +1.82, +1.14 |
| S12, S13 | 90% loss: nearness, learned | minus `own-near` | below 5 | +1.07, +1.06 |
| S14, S15 | bursts: nearness, learned | minus `own-near` | above 0 | +3.15, +1.96 |
| S16, S17 | `blobs`: nearness, learned | minus `own-near` | above 0 | +2.26, +1.79 |
| S18 | the plain single memory is as good | `own-plain` - `own-near` | within 3 of 0 | -1.25 [-4.37, +1.87] |
| S19 | strength 2 costs a single searcher | `own-plain` - `own-plain-2` | above 2 | +4.68 [+1.26, +8.09] |

Each is SUPPORTED if the whole interval keeps the prediction, REFUTED if the whole interval breaks it, otherwise UNRESOLVED. Only P1, P2, K1 and K2 decide the answer. The others are reported whatever they show.

**The author's bet, before the run.** Yes but small 70%, no useful advantage 18%, yes with the size open 10%, anything else 2%. The settings were picked on the maps that gave +3.43 and +2.27, so the true numbers are probably smaller. S8 is the prediction I trust least.

## 8. Gates

Before the run, `sh run7.sh check`: checksums, 182 hand-set checks, and 312 known rows equal on the machine that will run it.
After the run, in `score7.py`; one failure makes the run INVALID:

1. Every combination of borders, loss, arm and seed exactly once, and no other row.
2. Whole numbers only; finds ≤ cells visited ≤ packets sent ≤ 1,280; lost ≤ sent.
3. At 100 per cent loss nothing arrives, and `own-plain`, `own-fixed` and `own-learned` walk exactly the paths of `all-one`, `all-fixed` and `all-learned`.
4. At 0 per cent loss everybody knows every visited cell at the end.
5. In `single`, `all-told` walks exactly the paths of `all-one`.
6. `blind` moves the same way under all borders.
7. Own arms learned exactly their own outcomes, shared arms also every one they heard. No arm is above a ceiling of section 5.

If the run stops or is INVALID, its files stay as they are and are published. A repaired study needs new seeds and a new registration.

## 9. What was tested, and how it was broken on purpose

- `reference7.py`, a second version written in another style, gives the same path and counts for 312 of 312 rows on two development seeds. Same author, so not independent.
- `mutants7.py` plants 39 faults in the simulator. All 39 are noticed: 22 by the hand tests or the gates, and 17 only because the known rows or the second version differ. So a fault in the simulator could pass the gates of section 8 alone, and the known rows and the second version matter.
- `test_score7.py`: 48 of 48 tests, among them 11 made-up studies whose answer is known, one for every line of section 7. 25 broken files are refused. 19 of 19 faults planted in the scorer are noticed.
- `run7.sh rehearse` ran the whole path on 256 used seeds. With so few maps it answers NOT SETTLED, as it should.
- `search7` refuses every seed that is not on the development list. The registered seeds need a separate build, the exact range and a clean checkout of the freeze commit.

## 10. What the answer will not say

- It is a simulation with exact positions, instant messages and equal searchers. It says nothing about devices.
- A lost packet loses where and what together, for all seven receivers. Loss for some receivers only, delays, wrong reports and lying searchers are not tested.
- The learned layouts are halves of the map, and the cuts in `hidden` are near halves (22 to 42 of 64). That favours `all-learned`. `blobs` is the check on it.
- "Best" means best of the settings tried here. A cleverer single or shared memory may exist.
- The 5 finds are a convention and come from no real cost.
- A no in `hidden` is not a no everywhere: K2 is a world in which sharing should win.

## 11. To decide before the freeze

1. Is 5 finds the right size for "useful"?
2. Is 30 per cent loss with hidden borders the right place for the primary question?
3. Who runs it, and who scores it? The author should do neither.
4. The review: section 12.

## 12. For the reviewer

Please try to break these first: the pairing of `own-near` with the shared arms (is the single searcher really given its best chance?), the ceilings in section 5, the order of the answers in section 7, gate 3, and `reference7.py` against the words of sections 1 to 4. A finding that changes any rule changes the registration before the freeze, and is listed here with its author.

## 13. Left open on purpose

After this study: the same question with packets lost for some receivers and not for others, where the searchers' maps drift apart. Predicted, not run: the advantage of sharing outcomes at 30 per cent loss stays within 2 finds of the one measured here.
