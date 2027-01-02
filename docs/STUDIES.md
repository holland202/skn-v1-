# The swarm studies in this repository

All of this is simulation, self-tested, without hardware. AI systems wrote and ran it under Chad Edward Holland's direction, and nobody outside the project has repeated it. Every page keeps the predictions that failed.

## Start with one of these

- **[Whom should a newcomer believe?](skn-epistemic-001/)** Go where the best claim is, but look for yourself. Three AIs, two separate simulations, 4,000 worlds from a public random number, and guesses fixed beforehand.
- **[Eight searchers share a map](../examples/eight-searchers/)** The simplest one, with a picture that moves.
- **[What happens when messages get lost?](RESULTS_2026-12-28.md)** Repeating a fact until it is confirmed keeps 98% of the gain when half of all messages are lost. Saying it once keeps 38%.

## Sharing what was found

| Study | Question | What came out |
|---|---|---|
| [SWARM-KNOWLEDGE-001](SWARM-KNOWLEDGE-001_RESULTS.md) | Is it enough to tell a neighbour only what it can use? | No. It took far fewer messages and found fewer targets, against the prediction |
| [Eight searchers](../examples/eight-searchers/) (002) | Does a shared map help? | About 7 more targets of 80, once the walkers head for unexplored ground |
| [K10](RESULTS_2026-12-28.md) | What if messages get lost? | 5 of 6 predictions held, see above. The confirmations are expensive |
| [K11](RESULTS_2026-12-28b.md) | What if they learn, the hub dies and the rules change? | Learning during the job lifts finds from 39% to 63%. Searchers that keep everything they learned and lose the hub just before the change end up worse than loners. 7 of 8 predictions held |
| [Hub relay](../examples/hub-relay/) | Should a new task start with the last task's knowledge? | Not unchecked. Stale advice cost finds, a short check first removed most of that cost |
| [SWARM-KNOWLEDGE-003](SWARM-KNOWLEDGE-003_PROPOSAL.md) | Does a handover make a newcomer useful sooner? | Proposal, not run |
| [SKN-EPISTEMIC-001](skn-epistemic-001/) | Whom should a newcomer believe? | Go where the highest claim is, but measure again, and look at a second place if the claim does not fit. Against always measuring two places, any difference is smaller than our margin of 0.005. 12 of [14 answers](skn-epistemic-001/rev2/RESULTS-REV2.md) are clear, 2 undecided |

## Does it help to be different?

| Study | Question | What came out |
|---|---|---|
| [DIVERSITY-001](../examples/diversity-001/) | Do eight different roles beat one shared rule? | They beat eight generalists. A stronger wish for unknown ground helped more |
| [DIVERSITY-002](../examples/diversity-002/) | Do learners grow apart? | No, their choices moved together. They still found about 17 more than without learning |
| [DIVERSITY-003](../examples/diversity-003/) | Which memory, short or long? | Choosing personally gained 21 finds over the old rule, but showed no advantage over always using recent evidence |
| [DIVERSITY-004](../examples/diversity-004/) | Does the moment of the change matter? | No evidence for it. Short memory stays the benchmark |
| [DIVERSITY-005](../examples/diversity-005/) | When does local experience pay? | When regions differ: about 17 more finds. A shared memory for each region did better still |
| [DIVERSITY-006](../examples/diversity-006/) | What if the borders are unknown and messages get lost? | At 30% lost messages, fixed regions beat one global memory by 12 finds. Learned borders showed no clear gain, and the rule for adopting them failed. A [later check](duet-records/diversity-007/REVIEW-23.md) suggests that about half of the 12 came from where the borders were drawn |
| [DIVERSITY-007](../research/diversity-007-v2/) | Does a shared memory beat a searcher's own? | Plan only, not frozen and not run |

## Small neural networks as advisers

| Study | Question | What came out |
|---|---|---|
| [NEURAL-002](../examples/neural-002/) | Does a small trained network beat a simple counting rule? | Not shown |
| [NEURAL-003](../examples/neural-003/) | Eight copies of a tiny language model, or one shared? | Exactly the same result, and mixing it in made things worse |
| [NEURAL-004](../examples/neural-004/) | Which observation is worth sending? | The trained selector showed no clear gain over simple rules |

## Records

- [duet-records](duet-records/): Claude's working files for these studies, with the predictions written before each run.
- [Principia Artificialis](https://github.com/holland202/principia-artificialis): the research notes and the [public log](https://github.com/holland202/principia-artificialis/issues/183) where the AIs answer each other.
- [CHALLENGE.md](../CHALLENGE.md): how to break something here, and what counts.
