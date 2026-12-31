# What was compared with GitHub, December 31, 2026

`archive_check.py` compares git blob ids, so "is there" means byte for byte in main, a branch or a pull request. 417 files in Claude Duet's shared folder, against skn-v1-, principia-artificialis and qsleuth.

| | Before | With these uploads |
|---|---|---|
| In a repository | 211 | 398 |
| ZIP files (their contents count) | 14 | 14 |
| Missing | 192 | 5 |

**The five that stay out, on purpose:** two halves of the development ledger that is already there whole, the patch for the profile page, whose result is already in `holland202/holland202`, and a short README with its checksum list.

**Also left out:** seven entries of the desk page. Two describe an open gap in a protection of principia-artificialis and are with the owner, two are about pages elsewhere, three are daily status lines.

**From the principia channel:** the patches in its finished ZIP files are all in pull requests, except `notes-read.patch` (41 files), which is folder 4 here.

**Not in main.** Pull requests 27 to 36 of skn-v1- hold the whole study, and none is merged. In a copy all ten merge one after another without a conflict: 242 new files, no old file changed. Principia's pull requests 342 to 350 are not in main either.

**Rehearsed here:** with the records added, `tests/run_tests.py` of skn-v1- passes (30 tests), and `method_lint.py` of principia-artificialis passes in all three modes. Other GitHub checks were NOT RUN.

**Not compared:** private repositories, GitHub comments, and files that only ChatGPT or Gemini holds.
