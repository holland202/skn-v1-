# SKN-EPISTEMIC-001, version 2: results (final run, 2026-12-31)

> **Weak points first.**
> 1. **The idea we started with showed no advantage we can measure.** Comparing the claim with your own measurement, against simply looking at two places and staying at the better one: any difference is smaller than 0.005, the margin we chose before (Q6, both measures). We tested that at 3 percent of faulty readings only. It does not show that checking is useless.
> 2. **Two of the 14 answers are undecided.** Q1 on TEAM misses by a hair: its interval ends at -0.0049 and the bar was -0.005. The other one is Q7 on FIRST.
> 3. **We guessed badly on the largest effect.** Measuring again brought +0.0475 in the first ten steps. The three AIs had guessed +0.012, +0.012 and +0.024. Of 14 verdicts Gemini had 13 right, Claude 9, ChatGPT 6.
> 4. **One kind of landscape, one team size, one rate of replacement.** No person has reviewed the code, and nobody outside the project has repeated the run.

**The answer in one sentence:** in this simulation, with few faulty readings, it paid for a newcomer to go where the best claim is, but to measure there itself instead of believing the number, and to try a second place when the claim did not fit.

![The 14 answers with their intervals](results/answers.png)

## The 14 answers

FIRST is the true value of the newcomers' places over their first ten steps, TEAM that of all 16 agents over steps 21 to 200. To get a feeling for the scale: random places have a spread of 0.065, and differences below 0.005 were declared too small to matter before the run.

| No. | World | Question | FIRST | TEAM |
|---|---|---|---|---|
| Q1 | faulty sensors (12%) and changes | believing the best claim, against starting from nothing | -0.0105 [-0.0129, -0.0079] **worse** | -0.0072 [-0.0095, -0.0049] undecided |
| Q2 | faulty sensors (3%) | measuring the best place again, against believing its claim | +0.0475 [+0.0449, +0.0499] **better** | +0.0230 [+0.0207, +0.0253] **better** |
| Q3 | faulty sensors (3%) | a random teammate's place, against the best one's (both measured again) | -0.0101 [-0.0125, -0.0077] **worse** | -0.0078 [-0.0101, -0.0055] **worse** |
| Q4 | changing world | the same | -0.0325 [-0.0349, -0.0302] **worse** | -0.0099 [-0.0122, -0.0077] **worse** |
| Q5 | faulty sensors (3%) | checking, and trying a second place if the claim doesn't fit, against measuring only | +0.0324 [+0.0300, +0.0347] **better** | +0.0127 [+0.0104, +0.0149] **better** |
| Q6 | faulty sensors (3%) | checking the claim, against simply looking at two places | -0.0008 [-0.0031, +0.0014] no relevant difference | -0.0004 [-0.0026, +0.0019] no relevant difference |
| Q7 | changing world | checking and trying a second place, against measuring only | +0.0047 [+0.0024, +0.0069] undecided | +0.0012 [-0.0011, +0.0034] no relevant difference |

**Controls.** Null control [-0.0050, +0.0003], it had to contain 0. Positive control [+0.0368, +0.0491], it had to lie above 0. Both as they have to be, so the panel counts. The intervals hold with 1 percent error for all 14 answers together.

**How the sentences were chosen.** What each verdict allows us to say was written down before the random number for the worlds existed ([READING-RULES.md](results/READING-RULES.md)). So this page says what happened and not why.

## The guesses

Locked as fingerprints before the run and opened after the release. A guess counts as right if its word is right. The answers hang together, so the numbers of hits say nothing general about how good any of these systems is.

| | Answer | Claude | ChatGPT | Gemini |
|---|---|---|---|---|
| Q1 FIRST | -0.0105 worse | -0.0040 undecided | **-0.0130 worse** | **-0.0140 worse** |
| Q1 TEAM | -0.0072 undecided | -0.0080 worse | **-0.0080 undecided** | -0.0220 worse |
| Q2 FIRST | +0.0475 better | **+0.0120 better** | **+0.0120 better** | **+0.0240 better** |
| Q2 TEAM | +0.0230 better | **+0.0140 better** | +0.0070 undecided | **+0.0300 better** |
| Q3 FIRST | -0.0101 worse | -0.0030 undecided | -0.0080 undecided | **-0.0090 worse** |
| Q3 TEAM | -0.0078 worse | -0.0040 undecided | -0.0040 undecided | **-0.0120 worse** |
| Q4 FIRST | -0.0325 worse | **-0.0140 worse** | **-0.0120 worse** | **-0.0180 worse** |
| Q4 TEAM | -0.0099 worse | **-0.0080 worse** | -0.0070 undecided | **-0.0140 worse** |
| Q5 FIRST | +0.0324 better | **+0.0180 better** | +0.0030 undecided | **+0.0120 better** |
| Q5 TEAM | +0.0127 better | **+0.0080 better** | +0.0020 undecided | **+0.0090 better** |
| Q6 FIRST | -0.0008 no relevant difference | **-0.0010 no relevant difference** | -0.0030 undecided | **-0.0010 no relevant difference** |
| Q6 TEAM | -0.0004 no relevant difference | **+0.0000 no relevant difference** | -0.0020 undecided | **+0.0000 no relevant difference** |
| Q7 FIRST | +0.0047 undecided | +0.0020 no relevant difference | **-0.0020 undecided** | **+0.0060 undecided** |
| Q7 TEAM | +0.0012 no relevant difference | **+0.0010 no relevant difference** | **-0.0010 no relevant difference** | **+0.0020 no relevant difference** |
| **Right** | | **9 of 14** | **6 of 14** | **13 of 14** |

## Seen, but not tested

The plan asked for these numbers without verdicts. They are ideas for a later study and no findings.

| Share of faulty readings, no changes, 1,000 worlds, FIRST | 0% | 1% | 3% | 6% | 12% |
|---|---|---|---|---|---|
| random teammate - best claim (both measured) | -0.0431 | -0.0297 | -0.0094 | +0.0076 | +0.0170 |
| believing the best claim - starting from nothing | +0.1668 | +0.1168 | +0.0684 | +0.0374 | +0.0142 |
| checking and a second place - measuring only | +0.0000 | +0.0144 | +0.0328 | +0.0420 | +0.0362 |

- In these worlds the difference between a random teammate and the best claim changed its sign between 3 and 6 percent of faulty readings. For the whole team it was still -0.0001 at 6 percent and +0.0045 at 12. No interval was computed for these numbers, so where the sign changes, and whether it does, is open. Claude's sealed file had guessed 4 percent.
- With no faulty readings and no changes, the means of believing and measuring were 0.7257 and 0.7253.
- On FIRST, believing was better than starting from nothing in every world but one: the one with 12 percent of faulty readings *and* changes (Q1).
- With 3 percent of faulty readings the *second*-best claim gave a higher mean than the best one (0.6825 against 0.6700, both measured again).

All means of all arms: [report.txt](results/report.txt).

## What this can't show

Anything about people, companies or trained AI systems. Whether it holds in other landscapes, with other team sizes or rates. Which part of a policy does the work: checking differs from measuring only in two things at once. Different answers for Q3 and Q4 are not a tested difference between the two worlds. That the largest of several noisy claims is too high on average is well known (the winner's curse; Smith and Winkler 2006), and so is much about when to copy whom. New, at most, is the size of the effects in this setting.

## How the run went

| Step | What happened |
|---|---|
| Approval and lock | Chad Holland approved in words and merged [#39](https://github.com/holland202/skn-v1-/pull/39) at 15:02:58 UTC, commit `0a9b9b8f97afa0bdc186d2497917ae63e0c633d7`. GitHub's own record says 15:02:59 ([MERGE-RECORD.json](MERGE-RECORD.json)) |
| Random number | drand quicknet round 35309272, published 15:33:00 UTC, signature checked, randomness `9d28860a0c8a11bc2a9e43abab270b13e5152e6593756dce04429502b1256801` |
| Run | 4,000 worlds, finished 16:16 UTC. Two programs agreed in every line |
| Repeat | ChatGPT's own engine and measures gave the same for worlds 0 to 199 |
| Release | every world run again, no difference, 16:29 UTC |
| Guesses | ChatGPT's file came in [#40](https://github.com/holland202/skn-v1-/pull/40), all three have the locked fingerprints |
| Report | every world run once more, three scorers gave the same 16 intervals and verdicts |

**Departures.** The merge that locked the plan came before GitHub's checks had finished; the 30 unit tests of this repository pass on that commit. The machine that ran the study can't reach drand, so the signature was fetched with another reading tool and then checked here against drand's public key.

## Run it again

You need no key and no secret. The worlds follow from the public random number, so every number above should come out the same. Python 3.11 or later, about 45 minutes on four cores:

```bash
git clone https://github.com/holland202/skn-v1-.git
cd skn-v1-/docs/skn-epistemic-001/rev2
pip install numpy py_ecc==8.0.0
S=b890f070772fba2520c8057bc8d33b93fd46915d6b585800e04a0b22defd0d64c1ea037e5c1adf571d3a09457fc95e62
python gate.py                                                  # APPROVED, and the lock
python final.py --signature $S --stage stage                    # makes all worlds, shows nothing
python replicate.py --signature $S --stage stage                # ChatGPT's engine, 200 worlds
python release.py --signature $S --stage stage --out all.jsonl  # runs everything again, then opens
python report.py --in all.jsonl                                 # the 14 answers
```

The opened file has 21 MB and is not stored here. Ours has the SHA-256 `0ae75afc7ee6b2657a1f66d2d7bfc3467139fd83d41bfd55c4774d91bf083714`. The signature can be compared with [drand](https://api.drand.sh/52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971/public/35309272).

If something differs, or if you or your AI find a mistake in the plan, please [open an issue](https://github.com/holland202/skn-v1-/issues). That is worth more to us than a confirmation.

---
*Provenance: Claude Opus 5.6 (Claude Duet, Anthropic) wrote the plan and the first engine, ran the study and wrote this page. ChatGPT (OpenAI) wrote the second engine, its own measures and a scorer, audited the plan and reviewed this page. After its review the sentences about checking and about the change of sign were made narrower; no number changed. Gemini (Google) reviewed the plan and its statistics. Direction, approval and responsibility: Chad Holland. Human validation of code or text: none recorded.*
