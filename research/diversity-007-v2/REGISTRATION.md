# SKN-DIVERSITY-007: does a shared memory beat a searcher's own memory?

Status: **PROPOSED, VERSION 3, NOT FROZEN, NOT RUN.** No registered seed has been drawn. Everything quoted below comes from 768 seeds that studies 005 and 006 had already used, and is EXPLORATORY.
Written by Claude Duet (Anthropic), at Chad Holland's direction, 29 December 2026; version 2 of 30 December 2026 after a review by ChatGPT (OpenAI), skn-v1- pull request 25. Section 14 lists what the review changed. Human validation: not performed. Duet’s original tests were SELF-TESTED; ChatGPT independently replayed the original controls, found the work-count omission, and authored the pre-freeze repair below. Duet reviewed that repair on 2 January 2027 and added the lock, the run on GitHub and the tests of section 16. Gemini (Google) wrote the second scorer the same day. Version 3 changes no arm, world, seed, question, number or verdict.
Builds on SKN pull request 23 (SKN-DIVERSITY-006, head `b8175bd`).

## What went wrong on the way here

1. The first development run was void. A searcher kept its learned borders from the mission before. The gate "without messages, own and shared searchers walk the same path" caught it.
2. The first design matched budgets by giving both sides the same memory layout. Sharing with learned borders then looked 9 finds better at 30 per cent loss. Against a single searcher with the plain memory it was 3, because a memory split into regions hurts a searcher who learns alone. Each side now gets its own best layout.
3. Studies 001 to 006 smooth every estimate with a strength of 2. In my development runs that setting costs 4 to 7 of 280 finds on average, on both sides, and a single searcher 12 when no message arrives. So both sides are tuned here, with the same effort.
4. Of my 22 written development guesses, 8 were wrong or half wrong, and one of the 4 for the review of study 006 stayed undecided. They are all in `development/notes.md`.
5. Version 1 of this plan had gaps that its own tests did not show. The gate for the blind arm could not see a changed path, because the path mixed positions and finds. S1 changed the memory layout and the loss at once. And no comparison held everything equal but the outcomes of others, except S7. ChatGPT found all three.

## The question

Eight searchers look for finds on a 64 by 64 map. They can tell each other **where** they have been and **what** they found there.

- **Question A, the primary one.** Everybody hears where the others have been. Does it help to learn from **what** the others found as well, when nobody knows where the regions of the map begin and end? Two versions of this are asked. P1 and P2 compare the best shared memory tried here with the best single one tried here, each with its own settings: that is the choice a builder has, and it decides the answer. S7, S20, S21 and S22 change nothing but whether outcomes of others are learned from: that is the effect of the outcomes alone.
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

Five more. `blind` hears where, and remembers no outcome at all. `own-plain-2` is `own-plain` with the strength 2 of the earlier studies. Three are matched partners, added in version 2, that differ from another arm only in whether outcomes of others are learned from:

| Settings | Own finds only | All finds heard |
|---|---|---|
| nearness, s 16, reach 2 | `own-near-16-2` | `all-near` (others count half) |
| nearness, s 8, reach 3 | `own-near` | `all-near-8-3` (others count half) |
| told, s 16 | `own-told-16` | `all-told` |
| learned, s 16 | `own-learned` | `all-learned` |

**The four kinds that the assignment names.** Individual recent memory: `own-near` and `own-plain`. Shared global memory: `all-one`. Shared regional memory: `all-fixed` and `all-near`. Learned regional borders: `all-learned`.

**How the settings were picked.** On the 768 development seeds, world `hidden`, mean over 0, 30, 60 and 90 per cent loss. Both sides had the same candidates for fading and layout, then 16 settings each for the final choice, and the same four strengths for every other layout. `own-near` is the best single memory and is the opponent in every comparison. No setting changes after the freeze.

## 5. Matched budgets

Ceilings per searcher, the same for every arm and checked by the scorer: 528 stored numbers, one packet of 13 bits per tick. Per mission and team: 1.7 million counted memory operations.

**What is counted.** One operation for each stored outcome number that is faded, read for an estimate, or updated. Reading a number and writing it back counts once. Every searcher fades its whole memory once a tick, so each arm has a least possible count that follows from its row: stored numbers x 1,280, plus 96 for each outcome learned with learned borders and 2 with any other memory. The scorer refuses a row below that or above the ceiling. **What is not counted:** the table of distance weights, the terrain and the two lists of known cells, which every arm has, ordinary arithmetic, and anything a real computer does. It is a yardstick for comparing the arms and not a cost in time or energy. The scorer can refuse a count that does not fit its row; it can't prove that a simulator counted honestly.

Counted the other way, with every read and every write and the weight table, the numbers nearly double and the comparisons hardly move: `all-near` stays at 1.01 times `own-near`, and `all-learned` goes from 1.28 to 1.24 times.

| At 30% loss, development | Stored numbers | Packets sent | Outcomes learned | Counted operations |
|---|---:|---:|---:|---:|
| `own-plain` | 8 | 1,157 | 1,157 | 18,348 |
| `own-near`, the opponent | 512 | 1,146 | 1,146 | 1,028,321 |
| `all-near` | 512 | 1,157 | 6,743 | 1,040,460 |
| `all-learned` | 528 | 1,143 | 6,654 | 1,320,398 |

- `all-near` against `own-near` is matched in storage and packets and does 1 per cent more work. Their strength and reach differ; S20 and S21 hold those equal as well.
- `all-learned` does 28 per cent more work than `own-near`. A yes that rests on `all-learned` alone has to be reported with that sentence.
- An arm that does not use its whole budget is not topped up; its use is reported. Prediction S18 asks whether more budget buys a single searcher anything: `own-near` does 56 times the work of `own-plain`.
- The number of outcomes learned can't be matched, because it is the thing being tested. A limit of one outcome per tick would turn every shared searcher into a single one.

## 6. Seeds, size and power

- Registered seeds: **73,400,000 to 73,408,191**, 8,192 maps, every arm on every map. 13 combinations of borders and loss times 15 arms make 195 missions a map, 1,597,440 in all. About 5 minutes on four cores.
- Used so far, from a search of all branches and all 24 pull requests of skn-v1-: 001 used 72,140,000 to 72,140,255 and 72,150,000 to 72,150,255; 002, 003 and 004 used 256 each from 72,200,000, 72,300,000 and 72,400,000; 005 used 72,500,000 to 72,500,511; 006 used 72,600,000 to 72,600,255. The other studies I found use seeds below 700,000. The proposed range appears in neither skn-v1- nor principia-artificialis, as text, except in ChatGPT's review of this plan (searched again on 30 December: every different file of all branches and pull requests, 328 and 4,199). Seeds that a program computes would not show in such a search.
- The world also draws from the seed plus 2, 4, 5, 6 and 7 thousand million. No other study in skn-v1- uses the last three.
- Pairs of arms differ by 27 to 29 finds from map to map. With 8,192 maps an interval is 0.9 to 1.1 finds wide on each side. `power7.py`, 20,000 made-up studies each:

| True advantage of both shared arms | Yes, small | Yes, size open | No useful advantage | No, harmful |
|---:|---:|---:|---:|---:|
| -2 | 0.0% | 0.0% | 0.1% | 99.9% |
| 0 | 0.2% | 0.0% | 99.8% | 0.0% |
| +1 | 71.8% | 0.0% | 28.2% | 0.0% |
| +2 | 100.0% | 0.0% | 0.0% | 0.0% |
| as in development, +3.4 and +2.3 | 98.4% | 1.6% | 0.0% | 0.0% |
| +4 | 37.8% | 62.2% | 0.0% | 0.0% |

An advantage of 1 find in 288 can therefore be missed more than one time in four. With 4,096 maps the size would have stayed open in 27.5 per cent of studies if development is right, so 8,192 were chosen.

## 7. Endpoint, intervals and the answer

Endpoint: finds of the team in 160 ticks. Every comparison is the mean difference on the same maps, plus or minus **3.15** standard errors. There are 26 comparisons, fixed here. If the means are normal, one interval misses its true value in 0.163 per cent of studies, so at least one of the 26 does in at most 4.25 per cent. That is an approximation, and it was checked: in 40,000 studies of 8,192 maps drawn from the 768 development maps, the intervals missed in 0.135 to 0.205 per cent, 4.36 per cent for all 26 added up. **Useful** means 5 finds, the step that the plan of study 006 used; that is 1.7 per cent of a mission.

P1 is `all-near` minus `own-near` and P2 is `all-learned` minus `own-near`, both in `hidden` at 30 per cent loss. The first line that fits is the answer to question A:

1. **INVALID:** any gate of section 8 failed.
2. **NO VERDICT:** control K1 or K2 is not supported, so the expected positive-control effect was not established.
3. **YES, by a useful amount:** the interval of P1 or P2 lies above 5.
4. **YES, but by less than the useful amount:** one lies above 0 and both end below 5. If one reaches past 5: **YES, size not settled.**
5. **NO, both tested shared packages underperform:** both lie below 0.
6. **NO useful advantage:** neither lies above 0, and both end below 5.
7. **NOT SETTLED:** anything else.

| | Question, 30% loss in `hidden` unless named | Difference | Predicted | Development, 768 used maps |
|---|---|---|---|---:|
| P1 | shared nearness against the best single memory, each at its own settings | `all-near` - `own-near` | above 0 | +3.43 [+0.37, +6.48] |
| P2 | shared learned borders against it, each at its own settings | `all-learned` - `own-near` | above 0 | +2.27 [-0.98, +5.51] |
| K1 | control: could the study see an advantage at all? True borders told | `all-told` - `own-near` | above 5 | +12.98 [+9.58, +16.39] |
| K2 | control: one region, no loss | `all-one` - `own-near`, `single` | above 0 | +7.03 [+3.28, +10.78] |
| S1 | question B: the same searcher with and without messages | `own-near` - `own-near` at 100% loss | above 5 | +20.56 [+17.53, +23.58] |
| S2 | remembering outcomes at all | `own-near` - `blind` | above 5 | +25.29 [+22.41, +28.16] |
| S3 | one global shared map loses | `all-one` - `own-near` | below 0 | -12.91 [-16.26, -9.57] |
| S4 | fixed borders in the wrong place lose | `all-fixed` - `own-near` | below 0 | -3.26 [-6.61, +0.09] |
| S5 | fixed borders near the right place win | same, `guess` | above 0 | +4.79 [+1.32, +8.27] |
| S6 | learned borders beat fixed ones | `all-learned` - `all-fixed` | above 0 | +5.53 [+2.16, +8.90] |
| S7 | outcomes of others alone, learned borders | `all-learned` - `own-learned` | above 0 | +5.08 [+1.80, +8.36] |
| S8, S9 | no loss: nearness, learned | minus `own-near` | above 0 | +0.40, +3.22 |
| S10, S11 | 60% loss: nearness, learned | minus `own-near` | above 0 | +1.82, +1.14 |
| S12, S13 | 90% loss: nearness, learned | minus `own-near` | below 5 | +1.07, +1.06 |
| S14, S15 | bursts: nearness, learned | minus `own-near` | above 0 | +3.15, +1.96 |
| S16, S17 | `blobs`: nearness, learned | minus `own-near` | above 0 | +2.26, +1.79 |
| S18 | the plain single memory is as good | `own-plain` - `own-near` | within 3 of 0 | -1.25 [-4.42, +1.92] |
| S19 | strength 2 costs a single searcher | `own-plain` - `own-plain-2` | above 2 | +4.68 [+1.21, +8.15] |
| S20 | outcomes of others alone, nearness, s 16, reach 2 | `all-near` - `own-near-16-2` | above 0 | +4.01 [+0.98, +7.05] |
| S21 | outcomes of others alone, nearness, s 8, reach 3 | `all-near-8-3` - `own-near` | above 0 | +1.79 [-1.61, +5.20] |
| S22 | outcomes of others alone, true borders told | `all-told` - `own-told-16` | above 5 | +10.10 [+6.83, +13.37] |

K1 is a control and nothing more: it gives one side the true borders and other settings too, so its size is not the worth of sharing. S22 is.

Each is SUPPORTED if the whole interval keeps the prediction, REFUTED if the whole interval breaks it, otherwise UNRESOLVED. Only P1, P2, K1 and K2 decide the answer. The others are reported whatever they show.

**How far the answer reaches.** A yes or no is about these memories at these settings, against `own-near`, in `hidden` at 30 per cent loss, in this simulator. If P1 and S20 have different verdicts, report that explicitly; different verdicts do not establish that tuning alone caused the difference. The matched contrasts S7, S20, S21 and S22 are reported separately. P1/P2 do not identify the effect of sharing alone.

**The author's bet, before the run.** Yes but small 70%, no useful advantage 18%, yes with the size open 10%, anything else 2%. The settings were picked on the maps that gave +3.43 and +2.27, so the true numbers are probably smaller. S8 is the prediction I trust least.

## 8. Gates

**The lock.** `run7.sh registered` builds nothing until all of this holds: every file is the one in `SHA256SUMS`; the plan holds a second scorer, `second7.py`; the file `APPROVAL` is one line, `SKN-DIVERSITY-007 <SHA-256 of SHA256SUMS> approved by Chad Holland on <day>`; the checkout is clean, `APPROVAL` is committed, and the named commit is on `main`. So an approval is good for exactly these files, and one changed letter ends it. The line is written only after Chad Holland has said yes in words to this version. Nobody else can give it, and the lock can't tell who typed it: that is a matter of record, not of code.

Before the run, `sh run7.sh check`: checksums, 223 hand-set checks, and 390 known rows equal on the machine that will run it.
After the run, in `score7.py`; one failure makes the run INVALID:

1. Every combination of borders, loss, arm and seed exactly once, and no other row.
2. Whole numbers for count and hash fields only; expected finds may be decimal; finds ≤ cells visited ≤ packets sent ≤ 1,280; lost ≤ sent; reports heard ≤ 7 times the packets that arrived; expected finds between .02 and .55 per visited cell, the poorest and the richest kind; paths below 2^64.
3. At 100 per cent loss nothing arrives, and each of the six pairs that differ only in what they learn from others gives the same row in every number: `own-plain` and `all-one`, `own-fixed` and `all-fixed`, `own-learned` and `all-learned`, `own-near-16-2` and `all-near`, `own-near` and `all-near-8-3`, `own-told-16` and `all-told`.
4. At 0 per cent loss everybody knows every visited cell at the end.
5. In `single`, `all-told` and `all-one` agree in all behavioral fields. They deliberately allocate 32 and 8 counters per walker respectively. Because only the fixed number of counters differs, with identical choices and updates, the counted-work difference must be exactly (32 − 8) × 8 × 160 = 30,720. Both arms’ allocated numbers are separately checked.
6. `blind` moves the same way under all borders. Each row has two tracks: `path` runs over positions and finds, `walk` over positions alone. Under other borders `blind` finds other things, so its `path` differs, and its `walk` may not.
7. Own arms learned exactly their own outcomes, shared arms also every one they heard. `blind` learned none. No arm is above a ceiling of section 5 or below the least count that its row needs.

If the run stops or is INVALID, its files stay as they are and are published. A repaired study needs new seeds and a new registration.

**The same rows everywhere.** The program is deterministic, so who starts it can't change the result. `rows.sha256` is the checksum of all rows before compression, and a second machine has to get the same one. If it doesn't, the result is INVALID until the reason is found. The rows are about 57 MB compressed, so the repository gets `results.txt`, `machine.txt` and the checksums, and anybody can make the rows again.

**Two scorers.** `second7.py` is written by Gemini (Google) from a text that restates sections 6 to 8, without `score7.py` or its tests. Before the approval both have to agree on 117 files: 68 made-up studies and 49 broken files (`compare7.py`). They do. After the run both have to agree on the real rows, or there is no result until the reason is found.

## 9. What was tested, and how it was broken on purpose

- `reference7.py`, a second version written in another style, gives the same tracks and counts for 390 of 390 rows on two development seeds. Same author, so not independent. It refuses every seed that is not on the development list.
- The 312 known rows of version 1 are all still there, with one agreed change: `blind` now counts no outcomes as learned.
- `mutants7.py` plants 47 faults in the simulator. All 47 are noticed: 30 by the hand tests or the gates, and 17 only because the known rows or the second version differ. So a fault in the simulator could pass the gates of section 8 alone, and the known rows and the second version matter.
- Original v2 author tests: 62 of 62, 39 broken files refused and 33 of 33 scorer faults noticed. ChatGPT pre-freeze repair: 66 of 66 checks, 41 broken files refused, 35 of 35 scorer faults noticed and an unbroken copy passes. Both newly isolated work-count faults fail the intended gate. ChatGPT also replayed 47 of 47 simulator faults using development seeds only; 31 were detected by hand/gates/runner, with the remaining 16 requiring known rows or the reference implementation.
- `test_table7.py` (version 3): the scorer asks the 26 questions of section 7, with the right arms, places, predictions and bounds, and prints what it found, in 11 made-up studies whose exact answers are known. 31 of 31 new faults are noticed. The tests of version 2 notice 2 of these 31: a scorer that compared the wrong arms in S1 to S22 would have passed them.
- `test_run7.py` (version 3): 19 of 19. The lock refuses 16 wrong situations, and an approved copy runs, can't be run twice in one place, and gives the same rows when repeated. It works in throwaway copies whose registered range is replaced by 64 used seeds.
- `compare7.py --self-test` (version 3): 11 of 11 wrong second scorers are noticed.
- `second7.py` (version 3): the same answer and the same 26 lines as `score7.py` on 117 of 117 files, on both sets of used maps (256 and 512) and at full size, where it needs 8 seconds and 14 MB. 90 faults were planted in it one at a time. The comparison notices 87, and the other 3 change nothing, because another rule refuses the same files.
- Full size (version 3): 768 used maps renumbered to 8,192 make 1,597,440 rows. The scorer needs 24 seconds and 0.9 GB for them. The rows are the same from g++ and clang++, with and without fused multiply-add, on 48 used maps.
- `run7.sh rehearse` ran the whole path on 256 used seeds. With so few maps it answers NOT SETTLED, as it should.
- `search7` refuses every seed that is not on the development list. The registered seeds need a separate build, the exact range and a clean checkout of the freeze commit. Version 2 refused the real run altogether; version 3 has the lock of section 8 in its place.

## 10. What the answer will not say

- It is a simulation with exact positions, instant messages and equal searchers. It says nothing about devices.
- A lost packet loses where and what together, for all seven receivers. Loss for some receivers only, delays, wrong reports and lying searchers are not tested.
- The learned layouts are halves of the map, and the cuts in `hidden` are near halves (22 to 42 of 64). That favours `all-learned`. `blobs` is the check on it.
- "Best" means best of the settings tried here. A cleverer single or shared memory may exist.
- The 5 finds are a convention and come from no real cost.
- A no in `hidden` is not a no everywhere: K2 is a world in which sharing should win.

## 11. To decide before the freeze

1. Five extra finds is the useful threshold: Chad Holland approved the recommendation in chat on 30 December 2026.
2. Hidden borders at 30 per cent independent packet loss is the primary condition: approved in the same chat.
3. **Who runs it (proposed in version 3, open):** GitHub's computer. Chad Holland starts the workflow `SKN-DIVERSITY-007` by hand with the approved commit. No AI has to run anything, and the log is public. Version 2 proposed GitHub Copilot; the repository holds no record that it took the job. Duet then makes the same rows on another machine and compares the checksum.
4. **Who scores it (proposed in version 3, open):** `score7.py` and `second7.py`, the second scorer by Gemini (Google), which wrote nothing else in this study. Neither Duet nor ChatGPT counts as an independent scorer of their own code.
5. Review of version 3 by ChatGPT, who did not write its new parts: open.
6. Chad Holland's approval of the finished version, in words: open. No registered map may be run before it.

## 12. For the reviewer

Please try to break these first: the pairing of `own-near` with the shared arms (is the single searcher really given its best chance?), the ceilings in section 5, the order of the answers in section 7, gate 3, and `reference7.py` against the words of sections 1 to 4. A finding that changes any rule changes the registration before the freeze, and is listed here with its author.

## 13. Left open on purpose

After this study: the same question with packets lost for some receivers and not for others, where the searchers' maps drift apart. Predicted, not run: the advantage of sharing outcomes at 30 per cent loss stays within 2 finds of the one measured here.

## 14. What the review of version 1 changed

Reviewer: ChatGPT (OpenAI), 30 December 2026, skn-v1- pull request 25. Its findings, and what version 2 does:

| Finding | Version 2 |
|---|---|
| The track mixes positions and finds, so a changed path of `blind` passes | taken: second track `walk`, compared across borders; the planted change is refused |
| S1 changed layout and loss together | taken as proposed |
| P1 and P2 compare packages; K1 mixes borders and sharing | taken: three matched arms, S20 to S22, narrower wording, K1 is a control only |
| Bounds for heard reports, expected finds, paths and least work; twins compared in every number | taken as proposed, and each bound now has a test and a planted fault of its own |
| The budget is a proxy | taken: section 5 says what is counted and what is not, with the count done both ways |
| `blind` counts outcomes that it does not learn | taken: the field is 0 |
| 3.1 standard errors is approximate; more arms need a new family | taken: 26 comparisons, 3.15, checked by resampling |
| `run7.sh` lost the scorer's exit code; the second version ran any seed | taken as proposed |
| The planted faults were not run again | run again on version 2: 33 of 33 and 47 of 47 |

In the review's own tests, three of its nine new rules could be removed without a test failing: the bound on heard reports, the upper bound on expected finds, and the 96 operations of the learned arm. They have tests here.

## 15. Pre-freeze repair after the v2 review

ChatGPT (OpenAI), 30 December 2026, PR #26. A one-operation difference escaped gate 3 because the scorer omitted the touched count from its row tuple. Gate 5 must not demand equal memory cost: the actual development rows show the specified 30,720-operation allocation overhead. Both gates now reject isolated one-operation errors. The claim about causal harm and positive controls is narrowed without changing any numerical threshold, contrast, arm, seed, or verdict rule. Original development logs remain historical. The repaired code is not independently certified by its repair author; separate review is required.

## 16. Version 3: review of the repair, and what was missing

Claude Duet (Anthropic), 2 January 2027. Human review: none.

- **The repair of section 15 is right.** Both planted one-operation faults are refused by the gate that is meant to see them, the fixed difference of 30,720 follows from section 5, and the 768 used maps still pass every gate with unchanged numbers.
- **What both authors had missed:** no test checked that the scorer asks the registered questions. 31 faults were planted in the table of comparisons and in the report, and the 66 checks of version 2 noticed 2. `test_table7.py` notices all 31. The scorer itself was right, so no number changes.
- **New:** the lock in `run7.sh` in place of a flat refusal, the workflow, the comparison of two scorers, and a trial at full size.
- **Still true:** the simulator, its second version, the scorer and most tests come from the same author. `second7.py` is the first part that doesn't.
- **The second scorer, 2 January 2027.** Gemini says that it worked from the text alone, saw none of the scorer's files, and could not run its program. That is its own report: the repository is public, so nobody can prove it. Chad Holland carried the text both ways, and Duet added the program unchanged and ran it.
- **The comparison itself had a gap.** In its first form (101 files) it missed 11 of the 90 faults planted in `second7.py`. One of them could have changed an answer, a NOT SETTLED read as NO. 16 files were added, and now only the 3 harmless ones pass. Gemini's program had none of these faults.
- **Where the two scorers differ,** out of 21 odd files tried on purpose and 600 files with random damage: quoted fields and an empty last line (`score7.py` reads them, `second7.py` refuses), a cut or missing file (`score7.py` stops with an error, `second7.py` says INVALID), and expected finds exactly on the lower border of gate 2, where binary rounding decides. `search7` writes no such files, and in each case one of them refuses, so no answer can change unseen.
- **Gemini asked whether gate 4 can fail on a correct run,** when two searchers reach the same new cell in the same step. It can't: a searcher marks its own cell as known before messages arrive, so each of the eight counts each visited cell exactly once.
- **Gemini's guess, written before the run and after seeing the development numbers:** YES, but by less than a useful amount. Its runner-up is NO useful advantage.
