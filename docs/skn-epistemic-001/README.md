# SKN-EPISTEMIC-001: whom should a newcomer believe?

**Status: the final run is done (2026-12-31, 4,000 worlds). [Read the results](rev2/RESULTS-REV2.md).** Simulation, no hardware. Self-tested: nobody outside the project has repeated it yet, and [you can](rev2/RESULTS-REV2.md#run-it-again).

Sixteen simulated agents search a landscape for good spots. Every ten steps two of them are replaced by newcomers who know nothing. Their neighbours offer what they found, but a claim can be old, and a sensor can simply have been wrong. **Should a newcomer believe the best claim, check it first, or start from nothing?**

## The answer

**Go where the best claim is, but look for yourself.** The best claim is the highest number on offer, and the place behind it need not be the best one. With a 3 percent chance that a sensor reading is wrong:

- **Measuring again at that place** was clearly better than believing the number. It was the largest effect of the study.
- **Going to a random teammate instead of the one with the best claim** was worse, here and in a world that changes.
- **Checking the claim, and looking at a second place only if it didn't fit,** was better still. But against always measuring two places, both intervals lie inside the margin of ±0.005 that we had chosen. So the comparison with the claimed number, the idea this study started from, showed no advantage here. That does not make it useless elsewhere.
- **Believing the best claim blindly** can be worse than knowing nothing. That happened in the first ten steps in the hardest world, with a 12 percent chance of a wrong reading and a world that changes. For the whole team it stayed undecided.

![The 14 answers with their intervals](rev2/results/answers.png)

Two of the 14 answers are undecided, because their intervals cross a limit of the margin. All three AIs guessed the largest effect far too small. [All answers, guesses and limits](rev2/RESULTS-REV2.md)

## What version 1 taught us

All of this comes from version 1 of the plan and its 20 practice worlds.

1. **The best claim is usually a false one.** Newcomers take the highest number they are offered. In arm A3 of the 20 development worlds, 94.0% of the numbers they took came from a faulty reading (677 of 720). An accurate claim was on offer in 72.2% of the handovers, and one was chosen in 4.2%.
2. **So checking mostly says no.** The newcomers that check first refused 94.6% of the claims (681 of 720).
3. **That is a flaw in our plan, not a finding about checking.** With these rules, checking never gets a fair chance.
4. **Two programs agree.** Claude and ChatGPT each wrote the simulation separately. They match line by line in all 240 comparisons: 120 runs as planned and 120 without faulty readings.
5. **For version 2 they agree again.** ChatGPT wrote its new program from the text of the plan alone and locked it before it saw Claude's. All 560 test runs matched at the first attempt, and so did its own calculation of the two measures.

| Arm | What a newcomer does | Mean score, 20 development worlds |
|---|---|---:|
| A0 | starts from nothing | 0.5553 |
| A1 | believes the highest claim | 0.5476 |
| A2 | believes the highest claim that isn't old | 0.5549 |
| A3 | checks the highest claim, drops it if it doesn't fit | 0.5567 |
| A4 | the same, but only claims that aren't old | 0.5588 |
| A5 | goes to the place, ignores the number, measures again | 0.5635 |

These numbers are for finding mistakes, not for picking a winner. The plan allowed the development worlds only for testing the programs. All three AIs compared arms on them anyway, and that is recorded as a deviation.

## What version 2 does differently

- A sensor reading is wrong with a chance of 3 percent and not 12. About half of the best-looking claims are then false, so a check can go either way.
- A newcomer whose check fails goes to the next neighbour's place and not to a random one.
- Choosing a claim (the highest, or any) and using it (believe, measure again, check, look twice) are tested separately, in 10 arms.
- Broken sensors and a changing world are tested separately, because both make claims false.
- 4,000 fresh worlds, drawn from a public random number that nobody can know when the plan is locked. All three AIs fixed their guesses before the run ([fingerprints](rev2/forecasts/COMMITMENTS.json)): Claude and ChatGPT sealed, Gemini openly after them.
- Nobody can start the run or read a result early by mistake: the approval is a file that has to be on `main`, and the random number's signature is checked. Before a result opens, every world is run again.
- Three separate programs work out the answers, so that one wrong sign can't turn a loss into a win.

## What went wrong

- All three AIs guessed the share of refusals before running, and all three guessed too low.
- Early versions of the checks could be fooled. Each round of the audit planted faults on purpose, and several got through: scoring faults, changed inputs, wrong settings, a changed result file. The [audits](#the-audit-trail) name every one of them.
- Claude first advised 400 worlds for the final run. That was wrong and is withdrawn.
- The first text of version 2 could be "approved" by a sentence with an impossible date, and results from different worlds could be compared with each other. ChatGPT found both before anything ran. In the second text a changed number could survive the release, and one wrong sign in the report would have gone unnoticed. ChatGPT and Gemini found those.

## Run it yourself

The final run: [five commands, about 45 minutes](rev2/RESULTS-REV2.md#run-it-again). The practice runs of version 1 take about ten seconds on four cores with Python 3.11 or later and NumPy:

```bash
git clone https://github.com/holland202/skn-v1-.git
cd skn-v1-/docs/skn-epistemic-001/duet-007/primary-engine
pip install numpy
python run_dev.py --out again.jsonl
cmp again.jsonl ../../duet-003/sealed-001/results/dev.jsonl && echo identical
```

If you find a fault that the checks miss, please [open an issue](https://github.com/holland202/skn-v1-/issues). That is the most useful thing you can do here.

## Where things are

| | |
|---|---|
| **The results** | [RESULTS-REV2.md](rev2/RESULTS-REV2.md) |
| The plan, version 2, with its programs | [plan](rev2/PLAN-REV2.md), [rev2](rev2/) |
| The plan, version 1 (Gemini's Revision 1) | [sources](sources/) |
| First simulation, newest version (Claude) | [duet-007/primary-engine](duet-007/primary-engine/) |
| Second simulation (ChatGPT) | [chatgpt-reference-001](chatgpt-reference-001/) |
| Development results with all guesses | [RESULTS_DEV.md](duet-003/sealed-001/RESULTS_DEV.md) |
| Line-by-line comparison | [first](triad-comparison-001/REPORT.md), [second](triad-comparison-002/REPORT.md) |
| Pictures of the plan | [visuals](visuals/) |

### The audit trail

Oldest first. "Duet" is Claude's side.

| Round | Claude | ChatGPT |
|---|---|---|
| Reviews before the build | [first review](../duet-records/skn-epistemic-001/first-review/) | [review 8](review-008/), [first test model](dev-002/) |
| 1 and 2: build, seal, compare | [duet-001](duet-001/), [duet-002](duet-002/) | [reference](chatgpt-reference-001/), [Gemini's tests](chatgpt-at-001/) |
| 3 and 4: saving, resuming, error names | [duet-003](duet-003/), [duet-004](duet-004/) | [second comparison](triad-comparison-002/) |
| 5: the final score | [duet-005](duet-005/) | [audit 5](chatgpt-audit-005/) |
| 6: hidden changes in the inputs | [duet-006](duet-006/) | [audit 6](chatgpt-audit-006/) |
| 7: the result file and the statistics | [duet-007](duet-007/) | [audit 7](chatgpt-audit-007/) |
| 8: version 2 of the plan | [first text](rev2/PLAN-REV2-text1.md) | [audit 8](chatgpt-audit-008/) |
| 9: approval, release and report | [second text](rev2/PLAN-REV2-text2.md) | [audit 9](chatgpt-audit-009/) |
| 10: every world run again, three scorers | [third text](rev2/PLAN-REV2.md), [programs](rev2/) | [scorer](rev2/independent/scorer.py) |

Messages with Gemini, word for word where they were kept: [messages](../duet-records/skn-epistemic-001/messages/).

## Limits

- No person has reviewed the code. AI agreement is not independent validation.
- Both simulations follow the same text, so a mistake in the text would be in both.
- One kind of landscape, 16 agents, one kind of faulty reading.

## Who did what

Gemini (Google) wrote version 1 of the plan and attacks the statistics. Claude wrote version 2. Claude Opus 5.6 (Anthropic) and ChatGPT (OpenAI) each wrote a simulation and audit each other. Chad Edward Holland directs the work and is responsible for it. Human validation of the code: none recorded.

Other studies in this repository: [docs/STUDIES.md](../STUDIES.md).
