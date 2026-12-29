# SKN-DIVERSITY-005 | When does local experience pay?

Eight identical searchers learned separate terrain preferences from private feedback. On 512 matched maps with independently changing quadrants they beat the global recent Mapper by 17.16 finds, but fell 8.92 behind the shared regional recent Mapper. Unequal feedback plus peer incentives did not establish complementary specialization. Cached GPT reduced the private learner's performance by 6.54 finds.

31,232 simulated missions. Protocol c0a2097, addendum ed1429b, implementation committed before evaluation. All 19 estimates and intervals recomputed from CSV. No independent reproduction or hardware test. Experimental files only. ChatGPT, owner-assigned.

## Connection to earlier work

Merged #18 tested assigned diversity. Merged #19 tested a learned novelty weight and found less disagreement than the reversed feedback control. Drafts #20 and #21 tested memory choice under global changes. This study keeps the strong coverage behavior, changes the spatial structure, and asks whether different experiences, feedback capabilities and incentives yield useful specialization. Earlier scores are from other seeds and protocols. There is no cross-study significance test.

## Findings

Mean team discoveries over 160 ticks with GPT off. All comparisons use the same 512 seeds within a row.

| Environment | Global recent | Private Bayesian | Difference |
|---|---:|---:|---:|
| Global reversal | 311.74 | 296.68 | −15.06 |
| Static regions | 276.51 | 295.52 | +19.02 |
| One redraw per region | 277.88 | 295.04 | +17.16 |
| Three redraws per region | 275.28 | 289.91 | +14.64 |

On the primary maps the private learner won 360, tied 4 and lost 148. The adjusted interval [+12.96, +21.36] clears the five-find minimum. Gains were +15.43 and +18.88 in the two halves. It covered 1,063.31 cells vs 1,075.29 for global recent. Higher yield occurred despite lower coverage.

The shared regional recent arm averaged 303.96. Pooled Bayesian averaged 303.73. Their small descriptive gap was not a registered contrast. Private recent averaged 294.81, leaving the more complex private learner's incremental value unresolved. Both private and pooled Bayesian learners received the true set of possible rates, though the assignments were hidden. The reversal in the global control warns against deploying regional learning unconditionally.

With cached GPT enabled the private learner still beat global recent (288.50 vs 271.39). Relative to its own GPT-off score it lost 6.54 [−10.85, −2.23]. This tests one fixed blending rule with precomputed outputs, not online language model training.

## Combined capability and incentive study

| Private feedback | Standard | Peer incentive |
|---|---:|---:|
| All at 75% | 291.54 | 288.99 |
| Half at 100%, half at 50% | 291.01 | 290.87 |

The combined condition vs equal feedback without incentive yielded −0.67 [−4.86, +3.53]. Persistent disagreement moved from 16.34% to 15.96% of all 112 probes. Only about 51–52 pairs per mission were eligible. Ineligible pairs count as zero. The combined condition beat incorrect feedback by 60.02, but did not meet the complementary benefit criteria. The baseline private arm with full feedback scored 295.04. The capability manipulation concerns label access only. The peer rule rewards differing from peers' previous terrain and requires that extra signal.

Across the two separately adjusted families, 9 predictions supported, 3 refuted and 7 unresolved. See [main plan](PLAN.md), [addendum](ADDENDUM.md) and [full scores](results.txt). Intervals are approximate and adjusted separately per family. No claim of equality from unresolved contrasts.

## Reproduce

From this folder on a disposable checkout with Python 3.12.16 and g++ 14.2.0, assertions enabled

```sh
sha256sum -c SHA256SUMS
python run.py
python score.py > results.txt
sha256sum -c SHA256SUMS
```

The runner checks the two diversity-001 inputs and builds in temporary directories. It regenerates four raw files of 128 seeds each. Scores use one matched difference per world seed. Arm codes and worlds are in the plans. Second counts finds on ticks 81–160. Path is a noncryptographic trajectory fingerprint. Persistent and eligible are counts for private Bayesian arms only, with zero placeholders elsewhere. The probe tie tolerance is 1e-12. The last columns of results give signs relative to zero and the registered threshold for each verdict.

Checks passed for all 1,024 global baseline fingerprints, pre-redraw prefixes, first-seed reset, posterior sanity, row counts, key uniqueness and bounds. Separate JavaScript arithmetic reproduced all 19 means and intervals. Same-author verification. No changes to production control, model weights or devices.

Next test the shared regional recent rule under unknown boundaries and communication loss before adopting it outside these simulations.
