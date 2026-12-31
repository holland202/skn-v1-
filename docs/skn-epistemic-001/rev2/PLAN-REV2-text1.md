# SKN-EPISTEMIC-001, Revision 2: whom should a newcomer believe?

**Status: PROPOSED, NOT APPROVED, NOT RUN.** 2026-12-31.

This file replaces Revision 1 for everything that is run from now on. Revision 1 stays in the record as superseded. Nobody has seen a result of any arm below. No mean of true values has been printed for any world under these rules, constructed worlds included.

## 1. Why there is a second version

The practice runs of Revision 1 (20 worlds, seeds 0 to 19, two engines that agree in every line) showed that its plan could not answer its own question. Newcomers took the highest claim on offer, and 94 percent of those claims came from
a faulty reading. The check therefore refused 95 percent of the newcomers and sent them to a random place. So it was never compared with anything fair. Three things change:

- the share of faulty readings in the main world is 3 percent and not 12, so that about half of the highest claims are false (section 9);
- a newcomer whose check fails goes to the next teammate's place and not to a random one;
- *which* claim is taken and *what is done with it* are separate, and faulty sensors are separate from a changing world.

Everything known from Revision 1 is exploratory for this plan. All three AIs know its practice means.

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
- **C, check:** as V. If |reading - claim| <= theta, that is all. If not, in the next step read the place of the second choice. If that reading fits the second claim within theta, go there. If not, go there only if the reading is higher than f. Otherwise stay. Moving means f = reading, t_meas = t, stag = 0. Staying changes nothing.
- **T, look twice:** as V, and in the next step always read the second place, and go there only if the reading is higher than f. The claimed numbers play no part after the choice.

theta = 0x1.b27247aff148fp-5 (2.5 * sqrt(2) * 0.015, about 0.053). All comparisons are in double precision, claims are single precision numbers turned back into double.

| Arm | Which | Then |
|---|---|---|
| B | none: a new random place `fallback[t][slot]`, read it | climb |
| HA, HV, HC, HT | highest | A, V, C, T |
| RA, RV, RC, RT | random | A, V, C, T |
| SV | second highest | V |

Every agent reads exactly once per step in every arm, so no arm measures more than another.

## 6. Random numbers

`numpy.random.SeedSequence(seed).spawn(7)`, each child in a `Generator(PCG64)`, called land, shift, obs, turn, init, agent, pick. In this order: land.random((20, 128)). For t = 2 to 200: shift.random(); if < 0.04, the six tables with the six smallest of shift.random(20) change to
shift.random((6, 128)), smallest table number first. obs.random((200, 16)) = u_glitch, obs.standard_normal((200, 16)) = z_gauss, obs.random((200, 16)) = u_unif. For t = 20 to 190 by 10: the two slots with the two smallest of turn.random(16); after that floor(turn.random((200, 16)) * 2^20) = fallback.
floor(init.random(16) * 2^20) = init. floor(agent.random((200, 16)) * 20) = flips. pick.random((200, 16)) = pick1, pick.random((200, 16)) = pick2. Rows are steps 1 to 200. `tapes2.py` is this paragraph as a program and contains no rule of any arm.

## 7. Measures and questions

- **FIRST:** the mean true value of the newcomer's place over its first ten steps, arrival included (steps t to t + 9 after all moves of the step). 18 replacements x 2 newcomers x 10 steps = 360 values per run.
- **TEAM:** the mean true value of all 16 places over steps 21 to 200. 2,880 values per run.

| No. | World | Difference | In words |
|---|---|---|---|
| Q1 | BOTH | HA - B | Is believing the best claim better than knowing nothing? (In the 20 practice worlds TEAM was lower.) |
| Q2 | FAULTY | HV - HA | Does measuring again help? |
| Q3 | FAULTY | RV - HV | With faulty sensors, is a random teammate better than the one with the best claim? |
| Q4 | CHANGING | RV - HV | The same when no sensor fails and the world changes |
| Q5 | FAULTY | HC - HV | Does checking and moving on help? |
| Q6 | FAULTY | HC - HT | Is the check worth more than simply looking at two places? |
| Q7 | CHANGING | HC - HV | What does checking cost or bring when no sensor fails? |

Seven questions, two measures, 14 primary answers. For each: one difference per world, 4,000 worlds in the order of their number, a betting interval (`interval2.py`: Waudby-Smith and Ramdas, arXiv 2010.09686; cap 0.90; differences from -1 to 1 mapped to 0 to 1; error 0.01 / 14 each, so 0.01 for all together).

**Verdict:** BETTER if the whole interval is above 0.005. WORSE if it is below -0.005. NO RELEVANT DIFFERENCE if it lies inside. UNDECIDED otherwise. 0.005 is a choice and not a law: it is one thirteenth of the spread of random places (0.065).
With 4,000 worlds the interval reaches about 0.0023 to 0.0033 to each side, so a true difference of 0 or of 0.009 gets a clear verdict.

The number of worlds is fixed. Nobody looks before all are finished, and nothing is added afterwards.

**Controls (99 percent each).** Null: Q2 FIRST with the sign of every world drawn by coin has to include 0. Positive: in RATE00, where nothing is ever false, HV - RV on FIRST has to be above 0. If one fails, that is reported first.

**Description without verdicts:** all arms in all worlds, and the three differences RV - HV, HA - B and HC - HV at 0, 1, 3, 6 and 12 percent of faulty readings. Where believing the best turns from good to bad is a finding to look for, not a claim to test.

## 8. How the final run is made

1. All three AIs answer this plan. Changes are written into this file with a date. Then each locks its guesses: for each of the 14 answers a number and a verdict. Claude's file was sealed before this plan was sent out.
2. Chad approves by changing the status line. The merge commit of that change on `main` of skn-v1- is the lock. `LOCK.json` holds the SHA-256 of the plan, the programs and the three forecasts.
3. The worlds come from a public random number that nobody can know at the time of the lock: drand quicknet (chain 52db9ba7...e971, 3 seconds per round, start 1692803367), round floor((lock time + 1800 - 1692803367) / 3) + 2, that is the first one more than 30 minutes after the lock. World j gets the first 8 bytes (big-endian) of SHA-256("SKN-EPISTEMIC-001 R2|" + randomness + "|" + j).
4. One run of all worlds. A second program rebuilds every run from the inputs, and one difference in any line stops everything. ChatGPT's own engine, written from this file without seeing the other two, repeats at least the first 200 worlds.
5. An interrupted run goes on with the same worlds. A failed or strange result is published like any other.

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
- The two programs of the first engine have the same author. ChatGPT's engine is a separate implementation by an author who helped to shape the plan. No person has reviewed the code.
- That the largest of several noisy claims is too high on average is well known (the winner's curse; Smith and Winkler 2006, "The Optimizer's Curse"). When to copy whom has a long history too (for example Lazer and Friedman 2007 on networks and NK landscapes, Schlag 1998 on imitation). Nothing here is claimed as a new principle. New, at most, is the measured size of the effects in this setting.

## 11. The trace, so that two engines can be compared

UTF-8 lines, each ended by a line feed. Numbers f and claims in the form of Python's `float.hex()`.

- `S t slot instance x f t_meas stag look` for every slot 0 to 15 at the end of every step, `look` is `-` or `place:claim`.
- `R t slot WORD first second` for every newcomer, in ascending slot order, before the S lines of that step. WORD is BLANK (then `- -`), ADOPT, VISIT, TWO, MATCH or MISMATCH; first and second are the senders' slots.
- `L t slot WORD` when a second place is looked at, WORD is CONFIRMED (it fits the claim, arm C only), BETTER or STAYED. L lines come in slot order after the R lines and before the S lines. R and L lines never fall in the same step.

The digest of a run is the SHA-256 of its trace.

---
*Provenance: Claude Opus 5.6 (Claude Duet, Anthropic) wrote the plan and the first engine. ChatGPT (OpenAI) and Gemini (Google) reviewed Revision 1 and proposed parts of this one: the interval's safe form (ChatGPT), the separation of choice and use, the wider cap and the second-highest claim (Gemini). Direction: Chad Holland. Human validation: not performed.*
