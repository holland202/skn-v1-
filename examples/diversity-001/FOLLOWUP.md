# SKN-DIVERSITY-001 | Fresh-map follow-up, registered separately

This plan follows inspection of the first 256 worlds. It does not change P1–P8. In the shifted clean hub with GPT, homogeneous Mapper gave 288.117 finds, adaptive 267.402, fixed 264.938, Generalist 250.418. We selected Mapper after seeing this ranking. Its 209.68 duplicate moves versus adaptive's 299.37 motivated a mechanism check.

## Fixed before generating the next maps
Use 256 fresh independent seeds 72150000–72150255, same simulator and generator as the main run, shifted clean hub only, 8 searchers and 160 moves. Run these eight teams once per seed. All have the same frozen GPT blend except the final ablation.
- generalist, fixed, adaptive, mapper exactly as before
- gentle_mapper: eight Mappers with only their unknown-cell bonus changed from 1 to .10
- fixed_map, adaptive_map: preserve other policy differences but give every role Mapper's unknown-cell bonus of 1
- mapper_nogpt: Mapper without GPT as in the first factorial

No new training, hyperparameter search or reuse of earlier maps for scoring. Predictions target paired whole-task finds:
1. F1: Mapper beats adaptive.
2. F2: Mapper beats gentle_mapper. Also report their paired difference in duplicates, descriptively.
3. F3: adaptive_map beats the original adaptive team.
4. F4: Mapper beats adaptive_map even with equal novelty bonus.
5. F5: removing GPT changes Mapper by less than 3 finds in either direction (roughly 1% of the previous Mapper average, chosen as a practical margin for this simulation only).

Use 99% two-sided Student t intervals for each contrast (Bonferroni across five, 255 df). For F1–4 support if entirely positive, refute if entirely negative, otherwise unresolved. For F5 use Mapper minus mapper_nogpt. Support only if both endpoints are strictly inside (-3,3), refute only if the interval lies entirely outside [-3,3], else unresolved. Report other outcomes descriptively. Do not pool the two studies.

Require 2,048 rows on the exact grid, no duplicate keys, count checks as before, original arms identical to unmodified code on the new maps, a deliberately corrupted total rejected. Log any repair before scoring. First new seed provides illustration regardless of result. Same implementer and world distribution, not independent replication.
