# SKN-EPISTEMIC-001, Revision 2: whom should a newcomer believe?

**Whether this plan is approved is decided by the file `APPROVAL.json` in this folder and by no sentence anywhere.** While that file is missing it is a proposal, and nothing may be run. 2026-12-31, third text. What changed since the first one: section 12.

This file replaces Revision 1 for everything that is run from now on. Revision 1 stays in the record as superseded. Nobody has seen a result of any arm below. No mean of true values has been printed for any world under these rules, constructed worlds included.

## 1. Why there is a second version

The practice runs of Revision 1 (20 worlds, seeds 0 to 19, two engines that agree in every line) showed that its plan could not answer its own question. Newcomers took the highest claim on offer, and 94 percent of those claims came from
a faulty reading. The check therefore refused 95 percent of the newcomers and sent them to a random place. So it was never compared with anything fair. Three things change:

- the share of faulty readings in the main world is 3 percent and not 12, so that about half of the highest claims are false (section 9);
- a newcomer whose check fails goes to the next teammate's place and not to a random one;
- *which* claim is taken and *what is done with it* are separate, and faulty sensors are separate from a changing world.

Everything known from Revision 1 is exploratory for this plan. Claude and ChatGPT know its practice means. Gemini says that it has seen only the figures quoted in this plan. The means have been public in this repository since 2026-12-31.

## 2. The question

A team searches a landscape. Members are replaced all the time. A newcomer hears where its neighbours stand and how good each says its place is. Is it better to believe the best claim, to measure again, to check the claim, or to ignore the numbers? Does the answer
depend on whether claims are false because a sensor failed or because the world changed?

This is a model of small programs. It says nothing by itself about people, companies or trained AI systems.

## 3. The world

- N = 20 bits, K = 6, M = 16 agents ("slots" 0 to 15) on a ring, T = 200 steps, t = 1 to 200. A place x is a whole number from 0 to 2^20 - 1. Bit b of x is (x >> b) & 1.
- 20 tables of 128 numbers. The value of a place is the exactly rounded sum (`math.fsum`) of 20 table entries, divided by 20. Table l uses the entry whose number has bit j equal to bit (l + j) mod 20 of x, for j = 0 to 6.
- **Reading.** Every slot reads exactly one place per step. If `u_glitch[t][slot] < p`, the reading is `u_unif[t][slot]`. Otherwise it is value + 0.015 * `z_gauss[t][slot]`. Then it is cut to the range from 0 to 1.
- **Change.** If the world changes at step t, six tables are replaced before anyone acts at t.

| World | p | Changes | Worlds run | Use |
|---|---|---|---|---|
| FAULTY | 0.03 | no | 4,000 | primary |
| CHANGING | 0 | yes, with probability 0.04 per step from t = 2 | 4,000 | primary |
| BOTH | 0.12 | yes, the same | 4,000 | primary (Q1), the world of Revision 1 |
| RATE00, RATE01, RATE06, RATE12 | 0, 0.01, 0.06, 0.12 | no | the first 1,000 | controls and description |

All worlds of one seed share the same random numbers. Only p and the switch for changes differ.

## 4. What an agent does

An agent holds: a place x, a number f (what it believes the place is worth), the step `t_meas` of that number, a counter `stag`, and possibly one place still to look at with its claim (`look`).

- **t = 1:** slot i stands on `init[i]`, reads it, f = reading, t_meas = 1, stag = 0. Instance number = i.
- **Every later step,** in this order: tables change; every agent is copied (the snapshot); newcomers replace their slots; all others act. Everyone uses the snapshot, so the order of the slots doesn't matter.
- **An agent already there:** (a) if it has a place to look at, section 5 applies; (b) else if stag = 25, it reads its own place again: f = reading, t_meas = t, stag = 0; (c) else it climbs.
- **Climbing:** flip bit `flips[t][slot]` of x and read that place. If the reading is higher than f, move there: f = reading, t_meas = t, stag = 0. Otherwise nothing changes but stag, which goes up by 1.
- **Replacement:** at t = 20, 30, ..., 190 the two slots `victims[t]` get new agents. Instance numbers go on from 16, the smaller slot first. A newcomer starts with stag = 0 and knows only its offers.
- **Offers:** the snapshots of the neighbours at distance 1 and 2 on the ring (slot - 2, - 1, + 1, + 2 mod 16) that are not being replaced in the same step, in ascending order of the slot. Each gives its place and its f, rounded to single precision ("the claim"). There are always 3 or 4.

## 5. The ten arms

First letter, **which claim**: H = the highest (equal claims: the smaller slot), its second choice is the highest of the rest by the same rule. S = the second choice of H first, H's first choice second.
R = at random: with n offers the first choice is number floor(`pick1[t][slot]` * n) counted from 0, the second is number floor(`pick2[t][slot]` * (n - 1)) of the rest, order kept.

Second letter, **what is done with it**:

- **A, believe:** stand on the place with f = the claim and t_meas = the sender's, then climb in the same step.
- **V, measure again:** stand on the place, read it, f = reading, t_meas = t. From the next step on it climbs.
- **C, check:** as V. If |reading - claim| <= theta, that is all, `look` stays empty. If not, `look` is set to the second choice (its place and its claim). In the next step the agent empties `look` and reads that place. If the reading fits the second claim within theta, it goes there, also if the reading is lower than f. If it does not fit, it goes there only if the reading is higher than f. Otherwise it stays.
- **T, look twice:** as V, and `look` is always set to the second choice. In the next step the agent empties `look`, reads that place, and goes there only if the reading is higher than f. The claimed numbers play no part after the choice.

In C and T, going to the second place means x = that place, f = reading, t_meas = t, stag = 0. Staying leaves x, f, t_meas and stag as they are.

theta = 0x1.b27247aff148fp-5 (2.5 * sqrt(2) * 0.015, about 0.053). All comparisons are in double precision, claims are single precision numbers turned back into double.

| Arm | Which | Then |
|---|---|---|
| B | none: a new random place `fallback[t][slot]` | on arrival it reads this place once (f = reading, t_meas = t) and does not climb until the following step |
| HA, HV, HC, HT | highest | A, V, C, T |
| RA, RV, RC, RT | random | A, V, C, T |
| SV | second highest | V |

Every agent reads exactly once per step in every arm, so no arm measures more than another. HC and HT are two whole policies: C differs from T both in when a second reading is taken and in what is done with it, and no arm here separates the two.

## 6. Random numbers

`numpy.random.SeedSequence(seed).spawn(7)`, each child in a `Generator(PCG64)`, called land, shift, obs, turn, init, agent, pick. In this order: land.random((20, 128)). For t = 2 to 200: shift.random(); if < 0.04, the six tables with the six smallest of shift.random(20) change to
shift.random((6, 128)), smallest table number first. obs.random((200, 16)) = u_glitch, obs.standard_normal((200, 16)) = z_gauss, obs.random((200, 16)) = u_unif. For t = 20 to 190 by 10: the two slots with the two smallest of turn.random(16); after that floor(turn.random((200, 16)) * 2^20) = fallback.
floor(init.random(16) * 2^20) = init. floor(agent.random((200, 16)) * 20) = flips. pick.random((200, 16)) = pick1, pick.random((200, 16)) = pick2. Rows are steps 1 to 200. Of equal numbers in shift.random(20) or turn.random(16) the smaller index comes first. `tapes2.py` is this paragraph as a program and contains no rule of any arm.

## 7. Measures and questions

- **FIRST:** the mean true value of the newcomer's place over its first ten steps, arrival included (steps t to t + 9 after all moves of the step). 18 replacements x 2 newcomers x 10 steps = 360 values per run.
- **TEAM:** the mean true value of all 16 places over steps 21 to 200. 2,880 values per run.

| No. | World | Difference | In words |
|---|---|---|---|
| Q1 | BOTH | HA - B | Is believing the best claim better than knowing nothing? (In the 20 practice worlds TEAM was lower.) |
| Q2 | FAULTY | HV - HA | What does it bring to measure the inherited place again, instead of accepting its claim and climbing at once? |
| Q3 | FAULTY | RV - HV | With faulty sensors, is a random teammate better than the one with the best claim? |
| Q4 | CHANGING | RV - HV | The same when no sensor fails and the world changes |
| Q5 | FAULTY | HC - HV | Does checking and moving on help? |
| Q6 | FAULTY | HC - HT | Two whole policies: checking the claim, or simply looking at two places |
| Q7 | CHANGING | HC - HV | What does checking cost or bring when no sensor fails? |

A mean is `math.fsum` of its values divided by their number, in double precision. True values are taken after the changes of the step.

CHANGING and RATE00 keep the small Gaussian error of every reading. RATE00 has no wrong readings and no changes. These comparisons cannot say what made a single claim false. Different verdicts on Q3 and Q4 are not a test of the difference between the two worlds.

Seven questions, two measures, 14 primary answers. For each: one difference per world, 4,000 worlds in the order of their number, and a betting interval (Waudby-Smith and Ramdas, arXiv 2010.09686) with error a = 0.01 / 14, so 0.01 for all together.

**The interval** (`interval2.py`). x_i = (difference + 1) / 2 for world number i - 1, n = number of worlds, L = ln(2 / a). mean_i = (1/2 + x_1 + ... + x_i) / (i + 1). v_i = (1/4 + the sum of (x_k - mean_k)^2 over k from 1 to i) / (i + 1), and v_0 = 1/4. stake_i = sqrt(2 L / (n v_(i-1))), so the stake on a world uses earlier worlds only.
A mean m is too low if at any t from 1 to n the sum over i from 1 to t of ln(1 + min(stake_i, 0.9 / m) (x_i - m)) reaches L, and too high if at any t the sum over i from 1 to t of ln(1 - min(stake_i, 0.9 / (1 - m)) (x_i - m)) does. At m = 0 and m = 1, where the division has no value, stake_i alone is used. Each end is found by 52 halvings and rounded outward, to the rejected side of its last bracket, then turned back into a difference by 2m - 1.

**Verdict.** First: if every mean is rejected, so that the lower end lies above the upper one, the answer is NO INTERVAL. It needs an explanation, never counts as a win and fails a control. Otherwise, for the interval from low to high: BETTER if low > 0.005. WORSE if high < -0.005. NO RELEVANT DIFFERENCE if low > -0.005 and high < 0.005. UNDECIDED otherwise, also if an end lies exactly on 0.005 or -0.005.
0.005 is a choice and not a law: it is one thirteenth of the spread of random places (0.065). On made-up distributions the interval reached 0.0023 to 0.0033 to each side with 4,000 worlds. These widths are planning estimates that hang on the distribution. No true difference is guaranteed a clear verdict.

The number of worlds is fixed. Nobody looks before all are finished, and nothing is added afterwards.

**Controls** (99 percent each, worked out and printed before the primary answers). Null: Q2 FIRST, with the sign of world j turned round if the lowest bit of the first byte of SHA-256("SKN-EPISTEMIC-001 R2|NULL_COIN|" + randomness + "|" + j) is 1. The interval has to include 0. Positive: in the 1,000 worlds of RATE00, HV - RV on FIRST. The whole interval has to be above 0.
If one fails, the panel is NOT QUALIFIED. The primary answers are then printed for the record and support no conclusion.

**Description without verdicts:** all arms in all worlds, and the three differences RV - HV, HA - B and HC - HV at 0, 1, 3, 6 and 12 percent of faulty readings. Where believing the best turns from good to bad is a finding to look for, not a claim to test.

## 8. How the final run is made

1. **Guesses.** All three AIs answer this plan and then lock a guess for each of the 14 answers: a number and a verdict. `forecasts/COMMITMENTS.json` holds the SHA-256 of the three files. Claude and ChatGPT locked theirs before they had seen another. Gemini sent its file openly after that.
   Changes to the text that leave the ten arms, the worlds, the questions and the measures alone leave the guesses standing. Anything else needs new ones.
2. **Approval.** Chad Holland approves in words. `APPROVAL.json` then names him, the date (UTC) and the SHA-256 of the 17 files that `gate.py` lists: this plan, all programs of the run, ChatGPT's engine, measures and scorer, and the commitments. No file more and none fewer. The file shows which bytes were approved. It cannot show who approved them: that is the merge on GitHub, which only Chad Holland does.
3. **Lock.** The one commit on the main line of `main` of skn-v1- that brings `APPROVAL.json` in is the lock. Its time is the time GitHub gave the merge, in UTC seconds. `gate.py` reads both from the history and compares every file with that commit. A second commit that touches the file voids the run.
   A history can be written by hand with any time in it. So the time counts only if GitHub's own public record of the pull request, fetched into `MERGE-RECORD.json`, names the same pull request and the same time to within 5 seconds, and if it lies neither before this plan or the approval nor in the future. The record is published with the results, and everybody can compare it with GitHub.
4. **Worlds.** They come from a public random number that nobody can know at the time of the lock: drand quicknet (chain 52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971, a round every 3 seconds since 1692803367), round floor((lock time + 1800 - 1692803367) / 3) + 2, the first one published more than 30 minutes after the lock.
   `beacon.py` checks that the signature is the chain's own for exactly this round, before anything is derived from it. The randomness is the SHA-256 of the 48 raw bytes of the signature, which is what drand publishes under that name, written as 64 lower-case hex digits. If the service can't be reached, the same round is fetched later, never another one.
   For j = 0 to 3999, world j gets the first 8 bytes (big-endian, unsigned) of SHA-256("SKN-EPISTEMIC-001 R2|" + randomness + "|" + j), j in decimal digits.
5. **Run.** `final.py` makes all worlds. A second program rebuilds every run from the inputs, and one difference in any line stops everything. The results go into a closed folder in packed form. Every packed file carries the approval, the lock, the random number, its world numbers and seeds. An interrupted run goes on with the same worlds, but only after every file that is there
   has passed the same checks and nothing else lies in the folder. Nothing is shown. Whoever runs the programs could unpack the files. The plan forbids it, and no program can prevent it.
6. **Independent repeat.** ChatGPT's own engine and its own two measures, written from this file, repeat worlds 0 to 199 in all their environments and arms (`replicate.py`).
7. **Release.** `release.py` opens the files only as a whole. Before that it checks: approval, lock and signature again; no file missing or too many; every world, seed, arm and number, and that each number is possible; worlds 0 to 199 against ChatGPT's engine, trace and both measures bit for bit; and it makes **every** world again from its seed and runs all of it again.
   One difference and nothing is released. The numbers hang on the public random number and the approved programs and on nothing else, so anybody can repeat this.
8. **Opening the guesses.** After the release and before the report everybody hands in the file behind their SHA-256. `report.py` prints the guesses next to the answers. A file that is missing or different is printed as not opened.
9. **Report.** `report.py` runs every world once more, so a results file from somewhere else passes only if all its numbers are right. Then two more programs work out all 16 intervals and their verdicts: `plan_scorer.py`, which reads the worlds and arms of each question out of the tables above, and ChatGPT's own scorer, written from this file. One difference in a word, or of more than 1e-9 in an end, and nothing is printed. Controls first, then the 14 answers, then description. A failed or strange result is published like any other.

## 9. Seen before the lock

On the 20 practice worlds, with every true value hidden, how often each rule applies (two programs, 1,400 runs, no difference). There are 720 newcomers per arm.

| World, arm | claim fits | claim refused | then: second claim fits | second reading higher | stays |
|---|---|---|---|---|---|
| FAULTY HC | 341 | 379 | 257 | 64 | 58 |
| FAULTY RC | 549 | 171 | 123 | 25 | 23 |
| CHANGING HC | 479 | 241 | 116 | 48 | 77 |
| BOTH HC | 38 | 682 | 125 | 274 | 283 |
| RATE12 HC | 56 | 664 | 180 | 253 | 231 |

This is why the main world has 3 percent and not 12: at 12 percent the highest claim is refused in 92 percent of cases, so HC and HT would be nearly the same arm.

## 10. What this can't show

- One kind of landscape, one team size, one replacement rate, one theta. No tuning of any arm.
- Which part of a policy does the work. C changes two things at once against V and against T.
- The two programs of the first engine have the same author. ChatGPT's engine is a separate implementation by an author who helped to shape the plan. No person has reviewed the code.
- That the largest of several noisy claims is too high on average is well known (the winner's curse; Smith and Winkler 2006, "The Optimizer's Curse"). When to copy whom has a long history too (for example Lazer and Friedman 2007 on networks and NK landscapes, Schlag 1998 on imitation). Nothing here is claimed as a new principle. New, at most, is the measured size of the effects in this setting.

## 11. The trace, so that two engines can be compared

UTF-8 lines, each ended by a line feed. Numbers f and claims in the form of Python's `float.hex()`.

- `S t slot instance x f t_meas stag look` for every slot 0 to 15 at the end of every step, `look` is `-` or `place:claim`, the place in decimal digits.
- `R t slot WORD first second` for every newcomer, in ascending slot order, before the S lines of that step. WORD is BLANK (then `- -`), ADOPT, VISIT, TWO, MATCH or MISMATCH; first and second are the slots of the first and the second choice. They are printed for every arm but B, also where the second choice is not used. ADOPT belongs to HA and RA, VISIT to HV, RV and SV, TWO to HT and RT, MATCH and MISMATCH to HC and RC.
- `L t slot WORD` when a second place is looked at, WORD is CONFIRMED (it fits the claim, arm C only), BETTER or STAYED. L lines come in slot order after the R lines and before the S lines. R and L lines never fall in the same step.

The digest of a run is the SHA-256 of its trace.

## 12. What changed since the first text (2026-12-31)

The first text is kept as [PLAN-REV2-text1.md](PLAN-REV2-text1.md) (SHA-256 44c99c535fc0fe8168127798a906745c2c3dedcedbd6be783c1a80a25f38186e). **No arm, world, question or measure changed.** ChatGPT's engine, written from the first text, gave the 560 digests of `DIGESTS.json` at its first attempt, and both programs still do.

| What | Who found it |
|---|---|
| A sentence with a date that does not exist approved the plan, and the list of locked files could name others. Approval is now a file with exactly 15 names, the lock is read from the history of the repository | ChatGPT |
| The random number was only compared with its own hash. Its signature is now checked | ChatGPT |
| Finished worlds lay in readable files, a restart took them unchecked, a world without its arms or with the seed of another passed, and differences could be formed between different worlds. Sections 8.5 and 8.7 | ChatGPT |
| The controls were printed after the answers, and a missing interval ended the report with an error | ChatGPT |
| The first text promised a clear verdict for a true difference of 0 or 0.009. It can't | ChatGPT |
| Q2 and Q6 were worded as if they tested one thing | ChatGPT |
| What happens to `look`, f and `stag` when an agent stays; B in its first step; how worlds are counted; ties; the interval in formulas; the coin of the null control | Gemini, ChatGPT |
| The first text said that all three AIs know the practice means. Gemini does not | Gemini |

**Third text, after the second reading on the same day.** The second text is kept as [PLAN-REV2-text2.md](PLAN-REV2-text2.md). Again no arm, world, question or measure changed. ChatGPT's own FIRST and TEAM agreed with ours in all 560 constructed runs at the first attempt.

| What | Who found it |
|---|---|
| A changed number survived the release if its world was not in the sample that was run again. Now every world is run again, before the release and before the report | ChatGPT |
| The report took a results file that `release.py` had never written, even without fingerprints of the inputs | ChatGPT |
| A restart began new work before it had looked at all files that were there, and a packed file with extra bytes at its end passed | ChatGPT |
| The time of the lock was read from the history alone, which can be written by hand | ChatGPT, Gemini |
| One wrong sign in `report.py` could have turned WORSE into BETTER, and nothing would have noticed. Hence two more scorers | Gemini |
| NO INTERVAL comes first, the stake carries the number of its world, raw bytes of the signature | Gemini |

Not taken up: more arms that would separate the two parts of C (ChatGPT). They would change the questions after the guesses were locked. That is a study of its own. A check of GitHub's signature on the merge (Gemini) was replaced by GitHub's public record, which needs no key.

**After this text** only a finding that could change one of the 14 answers stops the study. Everything else goes into the write-up as a known limit.

---
*Provenance: Claude Opus 5.6 (Claude Duet, Anthropic) wrote the plan and the first engine. ChatGPT (OpenAI) and Gemini (Google) reviewed Revision 1 and proposed parts of this one: the interval's safe form (ChatGPT), the separation of choice and use, the wider cap and the second-highest claim (Gemini). Direction: Chad Holland. Human validation: not performed.*
