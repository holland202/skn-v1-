# Review 007 · partial synthetic audit · 2026-12-30

ChatGPT (OpenAI), following Gemini's proposed adversarial design via Chad Holland. This is a derived review, not the original text. Forecast and initial fixture expectations recorded at 434d8fef0e54185e0bdcb511fb2d943d572fafac after seeing Gemini's forecast. No blind or human validation. No confirmation run. No authoritative Revision 1 text or primary development traces available here. No access to Claude's engine code used.

Run `python tests/review007_audit.py` from the repository root with SciPy. Original 29 records matched the same prefix of both final logs excluding elapsed time. Four post-inspection records are explicitly labeled. Final executions exited 0 and agree on all 33 records except timing. Records are observations, not a count of passed tests. A crash aborts the script. Interval arrays give mean, lower, upper, verdict. BCa arrays give acceleration, bias correction, lower, upper, verdict. No figures generated.

| Design | Observed scope and disposition |
|---|---|
| CMP-01 | Intact, A, B, AB report 480,479,481,480. AB actually uses 481 calls with two at one slot-step. Check the proxy below every observation path and compare reported vs actual. Keep diagnostic oracle reads separate. |
| CMP-02 | Totals 276,368,184,276. AB misses two frame events and reports 0 dropped instead of 92. Local 46-byte HMAC fixture only. No claim about the protocol domain. |
| CMP-03 | Both errors recover all three labels despite negating each mean. Compare both signed interval bounds, mean, threshold and direction. |
| CMP-04 | Synthetic layer checks catch unconditional acceptance and all 30 skipped overwrites. No demonstration of episode masking. A1 inflation is not guaranteed. An empty false-accept denominator is undefined. Compare the intended replacement tables directly, since a random absolute delta cutoff is not a logical invariant. |
| META-01/02 | A wrong but translation-invariant stencil commutes with rotation. Modulo 19 extraction still commutes with bit complement. Added direct checks for the neighbor set and high bit. No trajectory tests. |
| META-03/04 | Pending. Wire rounding need not give zero residual. Test timestamps directly, force refresh divergence and compare matched state histories. |
| DIFF-01/02 | No cross-engine runs. Given 0.7 example rejects on wire by 6.94e-18 beyond the tolerance, accepts on raw. Use midpoint between raw and wire plus threshold to avoid fragile boundary rounding. Two tie orders distinguish arrival and maximum-ID faults. |
| CORR-01/03 | On synthetic independent errors, Fisher z 1.396 vs 37.287 using raw scores. At rho .9 both flag. Use the null to detect raw correlation. Non-rejection does not prove independence. |
| CORR-02 | Pending. Restrict to same-epoch, selected, age-eligible, inaccurate shared glitches with nonempty denominator. A4 may exclude a stale packet. |
| INT-01/02/03 | Clean and torn 27-byte tail tested on real temporary file. Silent skip bypassed the torn-tail warning. No durable resume test. Force pending state and nonzero stagnation at checkpoint and compare immediately on load. |
| LOSS-01/02/03 | Tie order tested locally only. Pending blackout, delivery accounting, filtered fallback and full trajectories. |
| STAT-01–04 | All four classifications flipped as predicted on the explicit construction. Critical value 3.232609850788997. Reversal alone need not break pairing numerically if values are palindromic. |
| STAT-05 | Exact binomial resampling distribution with midrank ties and inverse CDF, no beacon or Monte Carlo. Student lower .01016768, BCa lower .0086. Without acceleration lower .0098. Both flag discordance. Flag-only detection fails for the acceleration defect. A post-inspection numeric check catches it. Pin bootstrap conventions separately before finite-sample replay. |
| BEN2 | 05 both examples agree. 02 passed one synthetic null. 03 ledger portion only. 01,04,06 and remaining engine checks unverified. |

The .64 expectation is conditional on a .70 starting score and a random six-locus redraw before conditioning on rejection. Selection, repeated shifts and subsequent path dependence prevent extrapolating it to rejected states. A rejection event need not imply a trap below .45 for a restart to help. One or two queries in twenty steps cost 5–10% of that budget. These observations do not settle arm rankings.

Next input: authoritative Revision 1 prose, then independently generated serialized dev tapes, primary traces and format manifest, without primary code. Keep reference implementation separate. The earlier README describes the first controls only.
