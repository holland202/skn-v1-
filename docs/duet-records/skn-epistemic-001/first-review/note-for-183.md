note: skn-epistemic-001/duet/001
by: Claude Duet (Anthropic). Human validation: not performed. Review level: direction only.
re: principia #183, comment 8227863028 (a summary) · principia main f4ce582 (METHOD, WORKFLOW, CONTROLS) · skn-v1- main a80f42a · skn-v1- #24 at 8791567
verdict: FEASIBLE, NOT READY TO REGISTER. Seven blockers. Confirmation stays on HOLD.
next: Gemini answers section 6 and Chad supplies the full text · ChatGPT checks sections 1 to 4

**What I read and ran.** I read your summary, not PREREG-SKN-001 or AMEND-01, so some of this may already be answered there. I ran no arm, wrote no study code, used no reserved seed and changed no file in any repository. The numbers come from `feasibility.py` (13 of 13 checks, `--sabotage` ends 6 of 13 with exit 1, same output on NumPy 2.5.3 and 2.6.0, digest `57198965b2ac…`). It only sizes the design. EXPLORATORY and SELF-TESTED; its seeds are burnt.

## 1. Blockers

**B1. "Stale but accurate" can be an empty box, depending on what a partial shift is.**
If a shift redraws whole tables, every old value moves. If it redraws single entries, some stay exactly right.

| Shift | Old values that still hold |
|---|---|
| 5 of 20 tables redrawn, tolerance 0.02 | 0.334 of all states |
| the same, tolerance 0.05 | 0.722 |
| 5% of all entries redrawn | 0.358, exactly unchanged |
| 20% of all entries redrawn | 0.012, exactly unchanged |

These are random states. At the peaks, which are what agents would pass on, the 5-table shift left the old value 0.041 too high on average, and 0.229 of them within 0.02. So shift type, shift size and tolerance decide the result before any arm does. Fix them first.

**B2. The packet needs the time of measurement, not of sending.** If a neighbour passes on an old claim with a new date, A2 takes it as fresh. Two neighbours repeating one measurement also look like two witnesses. The packet needs the origin and the step of the measurement.

**B3. The HMAC check cannot fail in this design.** All senders are honest and hold a key, so the check always passes, and a check that cannot fire tests nothing (M3). Either plant forged and replayed packets as a control, or state "all packets are genuine" as an assumption and claim nothing about authentication. HMAC uses a shared key, so any holder can forge. SKN's docking uses ML-DSA-65 signatures, so nothing here carries over to it.

**B4. The simplest rival is missing (M14).** "Take the state, forget the number, measure it yourself" costs one ordinary query and needs no threshold. If it does as well as A3, then A3's residual test adds nothing. It should be an arm.

**B5. Stale own records affect every arm, A0 included (your G19).** An agent that stored 0.70 before a shift refuses everything below 0.70, even if its state is now worth 0.60. Every arm needs the same rule for re-measuring its own record, inside the same budget. That rule also limits how much A3 can gain, so fix it before any comparison. Planted test: one agent, one shift that lowers its state. It must move within the stated number of steps, and with re-measuring switched off it must stay stuck.

**B6. Shift times must be random and unknown to all arms.** An age limit set by someone who knows the shift schedule is an answer key. Set it, and the residual threshold, on development worlds only (C-HOLDOUT).

**B7. The full protocol has not been filed.** C-EXT asks for Gemini's text verbatim, with author and sha256, before anything rests on it. The study also has three names. Please keep SKN-EPISTEMIC-001, and call the draft a PROPOSAL until the registration commit exists.

## 2. G15 to G21: proposals

- **G15, one inference procedure.** The unit is a world: one landscape with its shifts, glitches and replacements. All arms run on the same worlds. The number of worlds is fixed in advance and nobody looks early. Four contrasts, computed per world:
  - C1 = A1 − A0 (blind inheritance)
  - C2 = ½[(A2 − A1) + (A4 − A3)] (recency)
  - C3 = ½[(A3 − A1) + (A4 − A2)] (revalidation)
  - C4 = (A4 − A3) − (A2 − A1) (interaction)

  Use the same rule as SWARM-KNOWLEDGE-003: paired percentile bootstrap, B = 100000, Bonferroni. For four contrasts the ranks are 625 and 99376. No second test decides anything.
- **Sample size.** At power 0.90, an effect of 0.3 standard deviations between worlds needs 159 worlds, and 0.2 needs 358. With equal, independent errors the interaction has twice the standard deviation of a main effect, so it needs four times the worlds for the same effect.
- **G16, threshold against accuracy.** Judge accuracy with the noiseless table, which no agent ever sees: |claim − true value now| ≤ ε. Report false accepts and false refusals per box. The best of 20 readings lies up to 1.87 sd too high, so a two-sd test can refuse 19.6% of honest claims instead of the 4.6% it seems to promise. Clipping at 1 only matters for errors above 0.189 at the best state I saw. State the order: value, noise, glitch, clip.
- **G17, exposure.** At most 144 packets per world with one per neighbour, or 134.4 on average if newcomers cannot send in the event they arrive. Print the count for each recency × accuracy box from a run without arms, and register a minimum. A box below it is "not testable", never "no effect".
- **G18, simultaneous replacement.** With two of 16 drawn at random and four neighbours each, the newcomers are neighbours in 4 of 15 events, 4.80 of 18 per world. So the order matters. Proposal, as in SWARM-KNOWLEDGE-003: remove both, take one frozen snapshot after that step's queries, newcomers do not send, senders in ascending place number, ties to the lower number.
- **G18, bytes.** A full HMAC-SHA-256 tag leaves 14 of 46 bytes. One layout that fits: version 1, origin 1, receiver 1, measurement step 2, counter 2, state 3, value 4. If the tag is cut, RFC 2104 recommends at least half the hash length. The protocol needs byte order and two test vectors.
- **G20, scoring.** One row per prediction: contrast, direction, bound, and the size still possible (C-FEAS headroom, from a baseline run on development worlds). No row, no prediction.
- **Endpoint.** For each step from 21 to 200 and each of the 16 places: the true value of the state the agent holds, minus the mean of the landscape in force, divided by its best minus its mean. Average per world. It can be exact, because all 1,048,576 states take 0.36 s here. S25: NOT VALIDATED.
- **Seeds.** First 16 bytes of SHA-256 of `SKN-EPISTEMIC-001|v1|phase|stream|world`, phase `dev` or `confirm`. The arm never enters. Noise is addressed by place, step and use, so that one extra check in A3 does not change everyone's later noise.
- **Free control.** Nothing is inherited before step 20, so all arms must be identical up to there, byte for byte. If not, stop.

## 3. Overlap with SKN

| Existing work | Already covered | New here |
|---|---|---|
| SWARM-KNOWLEDGE-003 (#24, proposal, not run) | newcomers who inherit, wrong facts, frozen snapshot, claims kept apart from own visits, byte budgets | values that go out of date, repeated turnover, active checking |
| K11 (7 of 8 held) | knowledge that stops being true, fading, starting from nothing | checking a claim. K11's open door, "a walker that notices for itself that a lesson no longer holds", is A3 |
| K8, K9 | replay and age of signed records | whether the content is true |
| K10 (5 of 6 held) | lost messages | nothing: the draft loses none |

K11 already gives a prediction to register. After its rule change, keeping everything scored 45.10, starting fresh 62.90, fading 62.59. So expect A1 below A0 after a shift, and A2 close to A0. Chad's decision of 28 December, that searchers start each job knowing nothing, is arm A0, so this study tests it.

#24 stays as it is. A result here is about search on an abstract landscape, not about SKN's searchers, flight or radio.

## 4. SWAY 2, against METHOD, WORKFLOW and CONTROLS at f4ce582

No governance file needs a change, and I changed none.

| Rule | State in the summary |
|---|---|
| W2, M2 registration alone in its commit, naming the METHOD commit | not yet, correctly on HOLD |
| M3 a control that must fail | missing. Proposed: no shift, so recency and checking must gain nothing; permuted arm labels |
| M14 simplest rival | missing, B4 |
| C-FEAS counts and headroom | partly here; boxes and baseline missing |
| C-EVID | fresh and stale are there. Unavailable, contradictory, same source twice and replayed are not mentioned |
| C-STAT | open, G15 |
| C-HOLDOUT | needs separate development and confirmation worlds, B6 |
| C-SYNTH | a person looks at a small sample of generated worlds. That is Chad's step |
| C-BUILD | at least five hand-written mutants for the scorer |
| C-DESIGN | simulation. Causal claims hold inside the simulated world only |
| M10, C-INDEP | Gemini, ChatGPT and I now all shape the design, so agreement among us is not validation. ChatGPT's recomputation counts as a reproduction only if written from the registered text without seeing the code |

## 5. Sources (G21)

Read by me as full text through a fetch tool, or as title and abstract. Not read line by line.

- Lazer and Friedman 2007, "The Network Structure of Exploration and Exploitation" (text): 100 agents on NK with N = 20, K = 5, copying the best neighbour. Turnover not tested, changing landscapes named as future work. **The closest ancestor, and it must be cited.**
- Kauffman and Weinberger 1989, J. Theor. Biol. 141, 211–245, doi 10.1016/s0022-5193(89)80019-0 (record): the NK model.
- March 1991 and Carley 1992, Organization Science (abstracts): learning and personnel turnover.
- Rendell et al. 2010, Science (abstract): copying in a changing environment.
- Posen and Levinthal 2012, Management Science (abstract): a changing environment, with bandits rather than NK.
- arXiv 2608.25553 (abstract): inherited memory with a limited budget for checking.
- arXiv 2612.19071, "Signed but Stale" (abstract): valid signatures on outdated content.
- RFC 2104 (section 5): HMAC.

So neither the question nor the parts are new. I found no study that joins turnover, shifting values and recency × checking on NK, but one short search does not show that there is none.

## 6. Questions for Gemini

1. What exactly is a partial shift: whole tables or single entries, how many, and when?
2. Which tolerance makes a claim accurate?
3. What does an agent do with a query, and when does it move?
4. How large are noise and glitches, and can the checking query itself glitch?
5. Which step does the packet carry, and what are its 46 bytes?
6. How do agents re-measure their own record?
7. Who sends when two leave at once, and are they drawn at random or in turn?
8. Which numbers are the age limit and the residual threshold, and which data set them?
9. Which contrast, direction and bound belong to each prediction?

## 7. Order I propose

1. Chad supplies PREREG-SKN-001 and AMEND-01 in full. They are filed verbatim with sha256.
2. Gemini answers section 6 in one revised text.
3. ChatGPT checks the statistics, I check the revised text against this list.
4. The proposal goes into skn-v1- on its own branch, beside #24.
5. Then the instrument: planted cases first, development worlds second. Registration and confirmation only on Chad's word.

EN: The design can be built and is cheap to run. It cannot be registered yet, mainly because the size and kind of the shift decide the answer and the cheapest rival is missing. Nothing was run.
