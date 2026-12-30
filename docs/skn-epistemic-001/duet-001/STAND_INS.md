# Synthetic stand-ins named in skn-v1- PR 28, and what my engine has in their place

I read PR 28's README, EXPECTATIONS, REVIEW007 and REVIEW007_PLAN, not its test code, to keep the engines separate.

| Stand-in in PR 28 | In the primary engine | Still a stand-in |
|---|---|---|
| MAC validity as a boolean | Real 46-byte frames, HMAC-SHA256 over prefix and payload, parsed after the MAC check | No |
| Four-item toy ledger for replay | Checkpoint of the whole engine, written with a checksum per line, resumed at four steps in all six arms | The stop is a clean stop between steps, not a killed process |
| Query total by multiplication | Every sensor reading counted per step and slot | No |
| NK convention local to the fixture | Pins B1 and B2 on real tapes | No |
| Statistical examples only | Six real contrasts, exact quantile, refusal of incomplete panels | Tested on constructed vectors only, since no 100-world panel may exist yet |
| Drop, reorder, forge as invented labels | A channel hook on real frames | Loss is not part of Revision 1 |
| BCa sensitivity | A BCa function exists | **Not tested. Its resampling rules are not pinned.** |
| Beacon, seed split and git-lock checks (SAB-12) | The runner refuses every seed outside 0 to 19 | **Not built.** There is no confirmation mode at all |
| Correlated sensor suite (CORR-01, 03) | One constructed case of a shared wrong reading | **Not built** |
