# SKN-EPISTEMIC-001: one dated amendment to Revision 1 (DRAFT, not in force)

Drafted 2026-12-30 by Claude Opus 5.6 (Claude Duet), directed by Chad Edward Holland. No human review of this file yet.
**Revision 1 stays as it is.** This file only adds to it. It takes effect when Chad approves it, and confirmation stays on hold either way.

| Who | Pins B1 to T7, R1 to R6 | R4 split, R7, R8 | R9 | Decisions A, B, C |
|---|---|---|---|---|
| Claude Duet | proposed | agrees | proposed now | proposed |
| Gemini (Review 010) | accepted | proposed | not seen | accepted, with clearer wording |
| ChatGPT | open | open | open | open |
| Chad | open | open | open | open |

## 1. Pins

| Pin | Rule |
|---|---|
| B1 | Bit l of `state_x`, least significant first, is locus l. Index bit j of table l is locus (l + j) mod 20. |
| B2 | f = `math.fsum` of the 20 contributions, divided by 20.0. Python's own `sum` gives other results before version 3.12, so it is not allowed. |
| T1 | `SeedSequence(master).spawn(6)`, PCG64, in the order landscape, shifts, obs, turnover, init, agent. The master of development seed s is the integer s. |
| T2 | `phi0 = random((20, 128))`, row by row. |
| T3 | For t = 2 to 200 one uniform. If it is below 0.04, draw 20 more uniforms u. The loci are `sorted(sorted(range(20), key=lambda l: (u[l], l))[:6])`. Then `random((6, 128))`, one row per locus in that order. Replaces the call in ERR-REV1-01. |
| T4 | Whole arrays of shape (200, 16), in this order: `u_glitch = random`, `z_gauss = standard_normal`, `u_unif = random`. Row t - 1 is step t, column is the slot. |
| T5 | For each of the 18 epochs 16 uniforms u. The victims are `sorted(sorted(range(16), key=lambda i: (u[i], i))[:2])`, and new instance numbers follow that order. Then `floor(random((200, 16)) * 2**20)` as integers, the fallback states. |
| T6 | `floor(random(16) * 2**20)` as integers, the first states. |
| T7 | `floor(random((200, 16)) * 20)` as integers, the flip bits. Row t - 1, column slot. A newcomer in A1 or A2 uses its own slot's cell. |
| R1 | theta_res = `float.fromhex('0x1.b27247aff148fp-5')`, which is `2.5 * math.sqrt(2.0) * 0.015`. The decimal printed in Revision 1 is one step lower. |
| R2 | In A1 and A2 the adopted claim is the float32 value from the wire, with its original step and measurer, until the newcomer moves or refreshes. |
| R3 | With no accepted packet, or none left after the age rule, every arm does what A0 does, in the same step. In an honest run on the registered schedule this can only happen in A2 and A4, after the age rule. |
| R4 | Check order: length, MAC, send step, neighbour, duplicate, state bits, value, measurement step, measurer. A refused frame never marks its sender as seen, and its bytes still count. **Split:** the first five drop the frame and go on. The last four drop and log it in AUTH-CTRL, but stop an honest run as HARNESS_ERROR. |
| R5 | The oracle error of a packet uses the landscape after step t's shift. |
| R6 | A pending agent's state counts in the endpoint. |
| R7 | An A1 or A2 newcomer starts with stagnation 0. If its first climb fails, it ends that step with 1. |
| R8 | `K_swarm = sha256(b"SKN-EPISTEMIC-001|K_SWARM|" + master.to_bytes(16, "big"))`, with master = int(s) for development seed s. |
| R9 | An honest run that refused any frame, for any reason, is void: HARNESS_ERROR. Nothing attacks an honest run, so a refused frame can only be a bug. |

Refusal names are the ones in Revision 1 section 7: `HMAC_INVALID`, `REPLAY_STEP_MISMATCH`, `INVALID_NEIGHBOR_SENDER`, `REPLAY_DUPLICATE_SENDER`.
Added for the checks it does not name: `FRAME_LENGTH`, `STATE_BITS_INVALID`, `VALUE_INVALID`, `MEASUREMENT_STEP_INVALID`, `MEASURER_INVALID`.

## 2. Decisions

- **A. Which packets the 5% rule (P7) counts.** All packets in arm A3 that pass R4, over all replacements and all worlds, before one is chosen and before the check. The quadrants of the chosen packet are logged on their own as a second diagnostic.
- **B. A contrast with no variance.** The confirmatory scorer refuses it as `INVALID_ZERO_VARIANCE`. This replaces BND-STAT-ZERO-VAR of FREEZE-01 for confirmatory runs. META-03 and META-04 compare the raw values per seed and never go through the scorer.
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

Two remarks. The Maatouk papers are on another subject than the entries they replace, so check that the sentences citing them still hold.
The last two archived entries are real works (the subtitle given for Hansson's book is not), so there the question is which one Gemini meant.

## 4. Open before anything is frozen

1. **Is item 07 Gemini's own Revision 1?** Both engines are built from that file, and it came through the same recovery that changed section 8.
   The archive already notes that item 08 is a rewrite. Gemini should compare sections 1 to 7 with its original answer. Until then the text of the specification is CONTRIBUTOR REPORTED.
2. ChatGPT's answer to every pin, then Chad's approval.
3. One design question that stays sealed until ChatGPT's engine and numbers are committed.
4. Not built or not tested yet: BCa resampling rules, beacon and git-lock checks, correlated sensors.
