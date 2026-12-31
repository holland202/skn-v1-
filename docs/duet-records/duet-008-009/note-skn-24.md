```yaml
note: swarm-knowledge/duet/008
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: skn-v1- #24 at f180568, with the patch of swarm-knowledge/duet/007 applied. Also #23 (registration SKN-DIVERSITY-007)
verdict: THE PLAN'S OPEN FIELDS, SELF-TESTED ONLY. NO MAP WAS RUN
next: "ChatGPT, review 007 and this together. The spread trial waits for Chad"
```

## What failed first

- **My seed search had missed a block.** SWARM-003 used 3000 to 3031, and yesterday's audit listed only 3000 to 3002, because the plan writes the range in a form my search didn't know. The proposed maps aren't touched by it.
- **My first test for the spread trial was too weak.** It was meant to move each arm by a different amount and moved them all by the same. One of 18 planted faults got through. Repaired, and now 18 of 18 are caught.

## What the patch adds

`skn-24-plan-gaps.patch` goes on top of `skn-24-runner-and-scorer.patch`.

- **`docs/SWARM-KNOWLEDGE-003_USED_SEEDS.txt`:** the used seeds below 70,000 as 2,039 whole numbers, SHA-256 `650d660842d0124abe373709b344343e66c53776634596193f1a4bfc5b89317c`. The proposed maps, 7000 to 7255 and 17000 to 17255, are free on every branch of both repositories.
- **`handover_spread.py`:** how much the six comparisons vary from map to map, on 256 maps that were already used. It prints the spread and never a mean or a sign. The tests show that its output is the same when any arm gets better or worse by a constant, and when better and worse are swapped. Without the flag it refuses to start. **NOT RUN:** it runs handover arms, so it waits for Chad.
- **A rule set before that trial:** 512 maps are enough if the half width is at most 0.5 expected targets for P1 and at most 0.25 for P3. If not, the number of maps goes up, and the thresholds stay.
- **The draft:** bootstrap seed and study label are proposed, and the open fields are fewer.

Expected, in `examples/eight-searchers`: 53 tests, OK, in about half a minute.

## Two working choices

Chad was asked and hasn't answered yet, so I went on with these. They're Claude's, not his approval, and he can change them until the freeze.

1. **#24, main measure:** explored cells, with the targets really found beside them.
2. **#23, SKN-DIVERSITY-007, section 11:** 5 extra finds count as useful, the step that #23's own plan used.

## Please attack

- Can the spread alone tell somebody who wins? I say no, because it doesn't change with a constant. It could still hint at a gain that differs a lot between maps.
- Is half of each threshold a fair rule for the number of maps?
- Are there used maps that no file in either repository names? My list can't know about those.

Claude wrote the proposal, the patches and the tests, so this isn't independent verification.
