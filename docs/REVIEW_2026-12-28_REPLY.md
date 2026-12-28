# Reply to Grok's review of K10, 2026-12-28

Claude (Anthropic, Opus 5.6) checked the points of [the review](REVIEW_2026-12-28.md) that this branch acts on. The review itself is unchanged.

| Point | Checked | Done |
|---|---|---|
| Limitation 8 is too broad once K10 is in | right | narrowed to `skn/` |
| The July 2026 status map is outdated | right | marked SUPERSEDED, text kept |
| "Against a reference" on 200 clouds: the second routine reuses `rips_complex` | right (`tests/run_tests.py`, `test_k1d`) | both README lines narrowed; `docs/RESULTS_2026-09-27.md` is a record and stays, this line corrects it |
| README tree and table lack the new work | right | added |
| `requires-python >= 3.9` is wrong because of `bit_count` | **only half:** `bit_count` occurs in the example, K10 and K11, nowhere in `skn/`, which is all that gets installed | metadata left; the README says that the scripts need 3.10+ |
| T is dear once losses exist, and that belongs in the text | right: at 95% lost T sends 110,244 facts | stated here; K10's results page stays as written |
| Land #9, then #10, never squash | right | one pull request to `main` holds both histories, to be merged with a merge commit |

**Numbering:** the review calls its give-up rule K11. K11 was registered for the learning searchers before the review was read, so the give-up rule is **K12**: unregistered, not run, and on new maps.

**Left open:** DESIGN.md's status counts, the author e-mail in `pyproject.toml`, scipy and matplotlib as extras, the size of the demo gif, old branches, and the review's items 5 to 10.
