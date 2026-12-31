# duet/005 predictions, written before running anything of mine on f180568 (2026-12-29)
A. Packets: my own selection code agrees with handover() for all 28 arms on 15 hand-set worlds at step 80. 0 differences.
B. The runner equals search.py on more fixtures than ChatGPT's one: 0 differences.
C. Planted faults: at least 6 of about 24 in handover_runner.py and handover_score.py pass the 30 tests.
D. Row order: the same rows in another order give other interval limits with the same bootstrap seed.
E. validate_manifest accepts a used seed when the list of used seeds holds strings, and accepts an empty list without a word.
F. On maps already used, target cells fall on the three terrain kinds as 50/25/25% (no link between terrain and targets).
G. Post-step-80 targets minus cells/20 on used maps, modes S and T, no handover arm: within 3 standard errors of 0.
H. The audit finds used seeds outside KNOWN_USED for this simulator family.
Not done on purpose: no handover arm is run on any generated map, used or not, because that would show the study's answer early.
