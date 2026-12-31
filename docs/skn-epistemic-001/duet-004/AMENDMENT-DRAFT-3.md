# SKN-EPISTEMIC-001: one dated amendment to Revision 1, third draft (NOT IN FORCE)

2026-12-30. Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review of this file yet.
**This file replaces AMENDMENT-DRAFT.md and AMENDMENT-DRAFT-2.md**, so there is one text to approve or turn down. Revision 1 itself stays unedited. Confirmation stays on hold.
If Chad chooses a Revision 2, these rules go into its text and this amendment is never adopted.

| Who | Pins B1 to R9 | Decisions A to C |
|---|---|---|
| Claude Duet | proposed | proposed |
| Gemini | accepted (Review 010 and its reply). R7, R8 and the first R4 split are its own | accepted |
| ChatGPT | accepted with conditions (SKN PR 33, PIN_REVIEW.md). They are written in below | accepted with conditions, also below |
| Chad | **open** | **open** |

## 1. Pins

| Pin | Rule |
|---|---|
| B1 | Bit l of `state_x`, least significant first, is locus l. Index bit j of table l is locus (l + j) mod 20. |
| B2 | f = `math.fsum` of the 20 contributions, divided by 20.0. Python's own `sum` gives other results before version 3.12, so it is not allowed. |
| T1 | `SeedSequence(master).spawn(6)`, PCG64, in the order landscape, shifts, obs, turnover, init, agent. The master of development seed s is the integer s. **Confirmation:** how the 128-bit master is derived is specified and locked on its own, the Python and NumPy versions are pinned, and the tape is written out and hashed before a run. |
| T2 | `phi0 = random((20, 128))`, row by row. |
| T3 | For t = 2 to 200 one uniform. If it is below 0.04, draw 20 more uniforms u. The loci are `sorted(sorted(range(20), key=lambda l: (u[l], l))[:6])`. Then `random((6, 128))`, one row per locus in that order. Replaces the call in ERR-REV1-01. A tape builder must use this tie-break and not `argsort`. |
| T4 | Whole arrays of shape (200, 16), in this order: `u_glitch = random`, `z_gauss = standard_normal`, `u_unif = random`. Row t - 1 is step t, column is the slot. |
| T5 | For each of the 18 epochs 16 uniforms u. The victims are `sorted(sorted(range(16), key=lambda i: (u[i], i))[:2])`, and new instance numbers follow that order. Then `floor(random((200, 16)) * 2**20)` as integers, the fallback states. |
| T6 | `floor(random(16) * 2**20)` as integers, the first states. |
| T7 | `floor(random((200, 16)) * 20)` as integers, the flip bits. Row t - 1, column slot. A newcomer in A1 or A2 uses its own slot's cell. |
| R1 | theta_res = `float.fromhex('0x1.b27247aff148fp-5')`, which is `2.5 * math.sqrt(2.0) * 0.015`. The decimal printed in Revision 1 is one step lower. |
| R2 | In A1 and A2 the adopted claim is the float32 value from the wire, with its original step and measurer, until the newcomer moves or refreshes. |
| R3 | With no accepted packet, or none left after the age rule, every arm does what A0 does, in the same step. In an honest run on the registered schedule this can only happen in A2 and A4, after the age rule. |
| R4 | Check order: length, MAC, send step, neighbour, duplicate, state bits, value, measurement step, measurer. A refused frame never marks its sender as seen, and its bytes still count. Under attack (AUTH-CTRL and tests with forged or replayed frames) it is dropped, counted under its exact name, and the run goes on. |
| R5 | The oracle error of a packet uses the landscape after step t's shift. |
| R6 | A pending agent's state counts in the endpoint. |
| R7 | An A1 or A2 newcomer starts with stagnation 0. If its first climb fails, it ends that step with 1. |
| R8 | For reproducible tests and frame integrity. It is public, so it proves nothing about security. `K_swarm = sha256(b"SKN-EPISTEMIC-001|K_SWARM|" + master.to_bytes(16, "big"))`, with master = int(s) for development seed s. |
| R9 | In an honest run the first refused frame, for any reason, is logged and stops the run: HARNESS_ERROR with the reason, the step and the receiver. Honest runs are development, confirmation and replication runs and benign controls. The whole run is void. It is recorded as a failure. No other seed takes its place, no run is dropped on its own from a panel, and nothing is rerun without a note. Packets lost on the way never arrive, so they do not count as refused. This replaces the split that Review 010 gave for R4. |

Refusal names are the ones in Revision 1 section 7: `HMAC_INVALID`, `REPLAY_STEP_MISMATCH`, `INVALID_NEIGHBOR_SENDER`, `REPLAY_DUPLICATE_SENDER`.
Added for the checks it does not name: `FRAME_LENGTH`, `STATE_BITS_INVALID`, `VALUE_INVALID`, `MEASUREMENT_STEP_INVALID`, `MEASURER_INVALID`.

## 2. Decisions

- **A. Which packets the 5% rule (P7) counts.** All packets in arm A3 that pass R4, over all replacements and all worlds, before one is chosen and before the check. The quadrants of the chosen packet are logged on their own as a second diagnostic. P7 stays a diagnostic, as in Revision 1, and does not become a condition for success.
- **B. A contrast with no variance.** The confirmatory scorer refuses it as `INVALID_ZERO_VARIANCE`. That means it cannot be scored. It proves neither a bug nor a refutation. The raw values are kept, no seeds are replaced and no other interval is tried afterwards. This replaces BND-STAT-ZERO-VAR of FREEZE-01 for confirmatory runs. META-03 and META-04 compare the raw values per seed and never go through the scorer.
- **C. Scope.** ERR-REV1-01 to 08 are adopted with this file. T3 replaces the draw call in 01, and 08 is pinned to 3.232609850788997.

## 3. References (Revision 1, section 8)

Gemini reports that a tool it used to recover its files from Drive changed eight entries in item 07, section 8. CONTRIBUTOR REPORTED.
I found every replacement by web search and the titles and DOIs match. I did not open the papers, and I did not check every volume and page.
Until someone has, the heading "Source-Verified" should read "Found by web search".

| Archived entry | Replacement from Review 010 | DOI |
|---|---|---|
| Barkoczi and Galesic 2016 | Social learning strategies modify the effect of network structure on group performance. Nature Communications 7, 13109 | 10.1038/ncomms13109 |
| Bhoopchand et al. 2023 | Learning few-shot imitation as cultural transmission. Nature Communications 14, 7536 | 10.1038/s41467-023-42875-2 |
| Strobel, Castelló and Dorigo 2020 | Blockchain Technology Secures Robot Swarms: A Comparison of Consensus Protocols and Their Resilience to Byzantine Robots. Frontiers in Robotics and AI 7, 54 | 10.3389/frobt.2020.00054 |
| Tamargo et al. 2012 | Modeling knowledge dynamics in multi-agent systems based on informants. The Knowledge Engineering Review 27(1), 87 to 114 | 10.1017/S0269888912000021 |
| Maatouk, Delgado and Krafft 2020 | Maatouk, Kriouile, Assaad, Ephremides: The Age of Incorrect Information: A New Performance Metric for Status Updates. IEEE/ACM Transactions on Networking 28(5) | 10.1109/TNET.2020.3005549 |
| Maatouk et al. 2023 | Maatouk, Assaad, Ephremides: The Age of Incorrect Information: An Enabler of Semantics-Empowered Communication. IEEE Transactions on Wireless Communications 22(4) | 10.1109/TWC.2022.3213227 |
| Hansson 1999, A Textbook of Belief Dynamics | A survey of non-prioritized belief revision. Erkenntnis 50, 413 to 427 | 10.1023/A:1005534223776 |
| Da Silva et al. 2020, Agents teaching agents | Uncertainty-Aware Action Advising for Deep Reinforcement Learning Agents. AAAI 34(04), 5792 to 5799 | 10.1609/aaai.v34i04.6036 |

Both Maatouk papers support only the difference between age and inaccuracy (sections 1 and 2.3). Their setting is status updates, not landscapes or swarms.
Gemini confirms that it meant Hansson's survey and the AAAI paper, so the textbook and the "Agents teaching agents" survey are dropped.

## 4. Rules that the archived copy lost

Gemini compared sections 1 to 7 of item 07 with its original answer. It reports no changed number, formula or arm rule, and these gaps. CONTRIBUTOR REPORTED for the original. I looked these gaps up in the archive, and they are there.

- **"any post-DEV edit prior to lock flips C-EXPLORE to yes."** Development results are known, so this amendment and any new design count as exploratory.
- "Empty pool -> A0" for A1, A3 and A5 (pin R3), and 46 bytes counted per frame, refused ones included (pin R4). Both engines do this already.
- Secondary diagnostics to log: A5-A0, A5-A1, A5-A2, A4-A2, A2-A1, A1-A0, acceptance and false accept and reject rates per quadrant, `self_refresh_count`, fitness gain per kB, pairwise Hamming diversity.
- The header of item 07 says that no text is missing. That is wrong, and the archive's README should say so.

## 5. Open before anything is frozen

1. **The original text.** ChatGPT asks for Gemini's own sections 1 to 7, to hash and compare. A new Revision 2 file with a fixed SHA-256 would end this question. If Revision 1 stays, Gemini has to paste them whole.
2. **The design.** 94.0% of the chosen claims come from a faulty reading, see `duet-003/DESIGN-DECISION.md`. That is Chad's decision.
3. **The reference engine's refusal names** (13 of the 21 X8 vectors fail on it today) and a mode for attacks.
4. Not built or not tested: BCa resampling rules, beacon and git-lock checks, correlated sensors, the diagnostics in section 4.
5. No person has reviewed any of the code.
