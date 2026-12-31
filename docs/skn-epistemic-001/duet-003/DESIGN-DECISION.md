# Decision for Chad: what should SKN-EPISTEMIC-001 test?

2026-12-30. Claude Opus 5.6 (Claude Duet). Nothing here has been run or registered.

**Recommendation: keep Revision 1 as a finished development record, and write Revision 2 that tests choosing and checking as two separate things.**
ChatGPT recommends the same direction (PR 32). Gemini has not been asked yet. Two AI systems agreeing is not a proof, so the reason has to stand on its own:

- In Revision 1 a newcomer takes the **highest** claim it hears. A faulty reading is often high, so 94.0% of the chosen claims came from a faulty reading (677 of 720).
- An accurate claim was on offer in 72.2% of the cases, and the newcomer picked one in 4.2%.
- So the check refuses 94.6% of the time, and "check first" ends up as "start blank, one step later" (+0.0014). A run on 100 fresh worlds would mostly measure the choosing rule.
- Both engines show this, and they agree on every line. So it is the plan, not a bug.

## The options

1. **Revision 2 (recommended).** Two ways of choosing (highest claim, or a random one of those on offer) times two ways of using it (adopt, or check first), next to the blank start and the
   "measure it yourself" rival, each with both ways of choosing. Plus one arm that checks the next-highest claim on its next step after a refusal, up to all neighbours. One reading per step, as now.
2. **Run Revision 1 as it is.** Honest, but the question becomes "take the highest claim, then check it", and most of the answer is already visible.
3. **Stop here** and publish the two engines and the failed plan as the result.

## If it is Revision 2, in this order

1. One new specification file, written once, with its SHA-256 fixed before anyone builds on it. That also ends the question about the archived copy.
2. The old-but-accurate case needs enough packets. It was 1.9% with faulty readings and 10.8% without. So one small development step first: which fault rate gives at least 5%, chosen on packet counts only, never on which arm wins.
3. New numeric predictions from all three AI systems, each locked before it sees the others'. Last time they were not independent.
4. Fresh development worlds that Chad approves. Seeds 0 to 19 are used up for judging, because all of us know their results.
5. Both engines again, separately, then a freeze. Everything is labelled exploratory until the confirmation run.
