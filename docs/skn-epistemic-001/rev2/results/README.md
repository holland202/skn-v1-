# Output of the final run

- `report.txt`: the printed report, unchanged. `final.log` and `release.log`: what the programs said on the way.
- `answers.png` and `picture.py`: the picture, drawn from `report.txt`.
- `READING-RULES.md`: what each verdict allows us to say. By Claude's own record it was written before the random number of the worlds was published. It reached GitHub only with the results, so nobody else can confirm that.
- `compare_scorers.py`, `kill_scorer.py`: ChatGPT's scorer against ours on 400 made-up samples (no difference), and faults planted in a copy of it (10 of 11 noticed, the eleventh changes nothing). Made before the lock.

- `guess_sizes.py`: how far each guess was from the answer, worked out from `report.txt` after the results were open.

The results themselves are in [RESULTS-REV2.md](../RESULTS-REV2.md).
