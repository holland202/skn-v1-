# SKN-EPISTEMIC-001: what Revision 1 settles, and what it leaves open

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review of this file yet.
Source read: skn-v1- `5013839`, `docs/skn-epistemic-001/sources/drive-recovery-2026-12-30/`, items 02 to 08, Review 008 worksheet and erratum.
**Status of every pin below: PROPOSED.** Changing the specification is Chad's decision. My engine uses these pins so that it can run at all.

## The eleven questions

| Q | Answered in Revision 1 | Left open |
|---|---|---|
| 1 Regime shift | Yes, section 2.2 | Draw order: pin T3 |
| 2 Accurate | Yes, 2.3 | Which packets the 5% quadrant rule counts: decision A |
| 3 One query per step | Yes, 3.2 | Counter after a failed first climb: ERR-REV1-03, adopted |
| 4 Noise and glitches | Yes, 2.4 | Tape order: pin T4 |
| 5 The 46 bytes | Yes, 4 | Key derivation: ERR-REV1-05, adopted. Order of the checks: pin R4 |
| 6 Re-measuring | Yes, 3.2 branch B | Nothing |
| 7 Two at once | Yes, 3.2 phase 3 | Nothing |
| 8 Age and residual limits | Yes, 5 | The printed decimal is not the float64 value of its own formula: pin R1 |
| 9 Contrasts | Yes, 6 | Zero-variance input: decision B |
| 10 Simplest rival | Yes, arm A5 | Nothing |
| 11 Authentication | Yes, 7 | Nothing |

## Pins that let two engines agree bit for bit

| Pin | Rule |
|---|---|
| B1 | Bit l of `state_x` (least significant first) is locus l. Index bit j of table l is locus (l + j) mod 20. |
| B2 | f = correctly rounded sum of the 20 contributions (`math.fsum`) divided by 20.0. The order of adding then cannot matter. |
| T1 | `SeedSequence(master).spawn(6)`, PCG64, in the order of AMEND-02: landscape, shifts, obs, turnover, init, agent. The master of development seed s is the integer s. |
| T2 | `phi0 = random((20, 128))`. |
| T3 | For t = 2 to 200 one uniform. If below 0.04: 20 more uniforms, the six smallest name the loci (ascending), then `random((6, 128))`, one row per locus in that order. |
| T4 | Three whole arrays of shape (200, 16), in this order: `u_glitch = random`, `z_gauss = standard_normal`, `u_unif = random`. Row t - 1 is step t. |
| T5 | Turnover: for each of the 18 epochs 16 uniforms, the two smallest are the victims. Then `floor(random((200, 16)) * 2**20)` as fallback states. |
| T6 | `floor(random(16) * 2**20)` as first states. |
| T7 | `floor(random((200, 16)) * 20)` as flip bits. A newcomer in A1 or A2 uses its own slot's cell for that step. |
| R1 | theta_res = 2.5 * sqrt(2.0) * 0.015 in float64 = `0x1.b27247aff148fp-5`. The decimal printed in Revision 1, 0.05303300858899106, parses to the next lower float64, `...148ep-5`. Pin the formula or the hex form. |
| R2 | In A1 and A2 the adopted claim is the float32 value from the wire, with its original step and measurer, until the newcomer moves or refreshes. |
| R3 | A1, A3 and A5 with no accepted packet do what A0 does. Only lost packets can cause this. |
| R4 | Check order: length, MAC, send step, neighbour, duplicate, state bits, value, measurement step, measurer. A refused frame never marks its sender as seen. All arriving bytes count, refused ones too. |
| R5 | Oracle error of a packet uses the landscape after step t's shift (ERR-REV1-02, adopted). |
| R6 | A pending agent's state counts in the endpoint, as Revision 1 section 6 implies. |

T3 and T5 avoid `Generator.choice`, whose stream NumPy does not promise to keep between versions. The tapes, not the seeds, are the interface between the engines.

## Decisions needed before a freeze

- **A. Quadrant exposure (P7).** Revision 1 never says which packets are counted: all received or only the chosen one, and in which arm. Proposal: all accepted packets in arm A3, pooled over worlds.
- **B. Zero-variance contrast.** FREEZE-01 returns the interval [d, d]. I refuse the input, because a constant difference over 100 random worlds means a broken run. ChatGPT also asked for that check before the variance.
- **C. Adopt ERR-REV1-01 to 08 and the pins above** as one dated amendment, leaving Revision 1 as it is.
- **D. One design problem that blocks the freeze.** It is in the sealed part, because it is about outcomes and would steer the other engine's author.

## References in Revision 1, section 8

The heading says "Source-Verified". I looked up the doubtful ones by web search only.

| As cited | What I found |
|---|---|
| Barkoczi and Galesic 2016, "Social learning strategies for different kinds of networks", Nature Human Behaviour | Not found. The real paper is "Social learning strategies modify the effect of network structure on group performance", Nature Communications 7, 13109. |
| Bhoopchand et al. 2023, "Learning robust real-time communication protocols under network non-stationarity", ICML | Not found. The real 2023 paper is "Learning few-shot imitation as cultural transmission", Nature Communications. |
| Strobel, Castelló and Dorigo 2020, "Blockchain technology for robot swarms: A review", IEEE | Not found. The real one is "Blockchain Technology Secures Robot Swarms: A Comparison of Consensus Protocols and Their Resilience to Byzantine Robots", Frontiers in Robotics and AI. |
| Tamargo et al. 2012, "Knowledge revision in multi-agent environments", Artificial Intelligence 186 | Not found, and AMEND-02 cites a different title and journal. A real 2012 one is "Modeling knowledge dynamics in multi-agent systems based on informants", The Knowledge Engineering Review 27(1), 87 to 114. |
| Maatouk, Delgado and Krafft 2020, "On the epistemic value of social learning", NeurIPS | Not found under that title. |
| Maatouk et al. 2023, "Robustness of consensus mechanisms in decentralized search", Games and Economic Behavior | Not found under that title. |
| Lazer and Friedman 2007; Rendell et al. 2010 | Found as cited. |

"Not found" means that my searches did not show it, not proof that it does not exist. The other references were not checked. Remove or replace these six before anything is registered.
