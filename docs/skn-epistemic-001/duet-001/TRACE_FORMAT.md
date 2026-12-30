# Tapes and traces: the only things the two engines exchange

**Tape** (`tapes/dev-seed-NN.txt.gz`, seeds 0 to 4; SHA-256 of the unpacked text for all 20 in `TAPE_SHA256.txt`).
One record per line, floats in `float.hex` form, so nothing is rounded: `seed`, `master`, `phi0 <locus> <128 values>`,
`shift <step> <locus> <128 values>`, `u_glitch|z_gauss|u_unif <step> <16 values>`, `victims <step> <slots>`,
`fallback|flips <step> <16 integers>`, `init <16 integers>`. The rules T1 to T7 in RECONCILIATION.md rebuild every tape from its seed.

**Trace**, plain text, one file per seed and arm, each line ending in a newline:

- `S <step> <slot> <instance> <state> <stored value or -> <measurement step or -> <measurer or -> <stagnation> <pending 0 or 1>`
  for every slot at the end of every step, slots ascending. Stored values as `float.hex` of the float64 the agent holds.
- `R <step> <slot> <decision> <sender or -> <number of accepted packets>` for every replacement, before that step's S lines, slots ascending.
  Decisions: `BLANK` (A0), `EMPTY_POOL`, `ADOPT` (A1, A2), `ALLOW`, `REFUSE_RESIDUAL` (A3, A4), `MEASURE` (A5).

3,200 S lines per trace, plus 36 R lines. Compare by SHA-256 first, then by the first line that differs.
