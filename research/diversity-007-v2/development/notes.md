# SKN-DIVERSITY-007, development notes (Claude Duet). Written before the code, 29 Dec 2026, 06:15 PM New York. EXPLORATORY.
Development seeds: 72600000 to 72600255 (study 006) and 72500000 to 72500511 (study 005), both published and used. No new seed is run.
New rule for every arm, so that no walker loses what it saw itself: a walker always keeps its own finds, reports every cell that is new to its own map, and is never told that a teammate was there first. Own arms ignore the outcome in the reports they receive, shared arms use it. All arms use the visits.
Worlds: A = borders near the guess (006, straight). B = the same pattern moved by a random offset, so the guess means nothing. C = one rate table for the whole map.
D1. Legacy mode gives all 256 x 2 x 4 published rows of arms G, F, O and L of 006 again (finds and paths).
D2. Letting the shared arms keep their own lost finds helps them at 90% loss: shared fixed regions minus published F is above 0 (A, whole interval), by 3 to 12.
D3. World A, 0% loss: shared fixed beats own memory by 0 to 8. World A, 90%: they tie (interval contains 0).
D4. World B, 30% loss: fixed regions no longer help: shared fixed minus shared global within +-4.
D5. World B, 30% loss: own memory beats shared global by 5 to 15.
D6. World B, 30% loss: shared with learned borders ties with own memory (interval contains 0).
D7. World C: shared global beats own memory at 0, 30 and 60% loss (whole interval).
D8. Splitting own memory by regions (fixed or learned) never beats plain own memory.
D9. Sharing by nearness (reports count less the farther away they are made) is the best shared rule without known borders in B, and beats own memory at 0 and 30% by 3 to 12.
D10. Giving others' reports less weight (0.25) in the global rule beats both weight 0 and weight 1 in B.
First run (18:2x): VOID. A walker's memory kept the chosen partition and the errors from the mission before. The gate caught it: at 100% loss own and shared arms must walk the same paths, and they did not. Legacy mode could not see it, because it builds a fresh hub. Repaired, all numbers below are from the second run.
Outcome of the second run (768 development seeds, intervals +-2.9 standard errors):
D1 held (4096 of 4096). D2: see below. D3 held for 0% (+3.8 [0.4, 7.2]) and 90% (-0.7). D4 wrong by a little: S4-S0 is +4.5. D5 held (+7.3). D6 held (+2.7 [-0.6, 6.0]). D7: held at 0, 30, 60% (+9.1, +11.8, +5.8). D8 held (own memory split by regions never better, mostly worse). D9 half: nearness beats own memory at 30% (+4.2 [1.0, 7.4]) and 0% (+4.5), the best without known borders, but smaller than I thought at the lower end. D10 held against weight 1, not against weight 0 (+0.6 [-2.8, 4.0]).
A trap I had not seen: with the SAME memory layout on both sides, sharing looks much better (learned borders shared minus own, B, 30%: about +9), because the layout itself hurts a single walker. Against the plain own memory the same shared arm gains only 2.7. A budget that is matched by copying the layout decides the answer. So both sides need their own best layout under one common ceiling.
# Round 2, before its code. The same tuning effort for both sides: layout (none, fixed, learned, nearness with reach 0.5, 1, 2, 3 blocks) x fading (.88 .91 .94 .97 .99), chosen by the mean over B at 0, 30, 60 and 90% loss on the 768 development seeds.
D11. Own side: plain memory wins, fading .91 to .94, and tuning adds less than 2 finds over .94.
D12. Shared side: nearness wins with reach 1 or 2, fading .94 or .97, and beats the tuned own side by 3 to 8 at 30% loss in B.
D13. The best shared side still loses 5 or more finds to the shared arm that is told the true borders.
Outcome of round 2: D11 wrong: the own side also gains from nearness (reach 3 blocks, +1.5 over plain; fading .94). D12 wrong in size: the best shared side beats the best own side by only +3.0 [-0.3, 6.3] at 30% in B (nearness, reach 1; fading .97 and .94 tie). D13 held (10.0 to 13.3 at 0 and 30%).
So when both sides get the same tuning, sharing what was found is worth about 3 of 283 finds; sharing where one has been is worth about 25 (30% loss against silence).
# Round 3, before its code. Twelve settings for each side, fading .94: own = reach 2, 3, 4, 6 x prior strength 1, 2, 4. Shared = reach 1, 2 x weight of others' reports .5, 1 x prior strength 1, 2, 4. (Prior strength s: (y + s/4)/(n + s); the studies use 2.)
D14. No setting beats the present best of its side (own reach 3, shared reach 1, strength 2, weight 1) by more than 2 finds in B (mean over 0 to 90%).
D15. The gap between the best of the two sides at 30% in B stays between +1 and +6.
Outcome of round 3: D14 wrong: prior strength 4, the edge of my grid, is better on both sides (own 280.6 against 278.5, shared 283.3 against 280.6). D15 held (+4.9 [1.7, 8.1] tuned, +3.0 [-0.2, 6.2] untuned).
# Round 4, the last tuning round, before its code. Equal effort, 16 settings a side, fading .94: own = reach 1, 2, 3, 6 x strength 2, 4, 8, 16. Shared = reach 1, 2 x weight .5, 1 x strength 2, 4, 8, 16. And every other layout (none, fixed, learned, learned or none, told borders) gets the same four strengths on both sides, weight 1.
Rule fixed now: each layout's setting on each side = the best mean over B at 0, 30, 60, 90% loss on the 768 development seeds; ties within 0.1 go to the smaller strength. No further tuning after this round, whatever it shows.
D16. Strength 4 or 8 wins on both sides, 16 is worse.
D17. The best nearness gap at 30% in B stays between +1 and +6.
D18. The global shared map stays below the best own memory at 30% in B by 5 or more.
D19. Plain own memory with its best strength is within 2 of own nearness.
Outcome of round 4: D16 wrong: 16, the edge again, is best for most layouts (plain own memory 283.5 against 276.2 at strength 2). D17 held (+4.0 [1.2, 6.8]). D18 held (-12.4 [-15.4, -9.3]). D19 held (-0.7 [-3.4, 2.0]).
What this round taught: every study so far used strength 2. That setting costs a searcher who learns alone 7 finds and the shared map 4, so part of what looked like an advantage of sharing was a badly set single searcher. With a fair setting plain own memory is as good as any other own layout.
Tuning stops here, as fixed above, though 16 is an edge for some arms on both sides.
# Round 5, no tuning: the frozen arms in two new conditions, before the code. World D: borders of four random centres (nearest centre on the wrapped map), shapes the learned layout cannot express. Loss 30% in bursts of 8 ticks on average. And a blind arm that remembers where but never what.
D20. Blind loses 15 or more to the own champion in B at 30%.
D21. In D at 30%: the shared learned layout is within 3 of the own champion, shared nearness is 1 to 5 ahead.
D22. Bursts change the shared minus own gaps by less than 2.
D2, computed late: direction held, size wrong: +15.1 [9.8, 20.4] at 90% loss, not 3 to 12. In study 006 a searcher whose report is lost forgets its own find; that rule alone cost the fixed arm 15 finds at 90% loss.
Outcome of round 5: D20 held (blind -25.3 [-28.1, -22.5], +-3.1 standard errors from here on). D21 held (blobs: learned +1.8, nearness +2.3, neither interval clear of 0). D22 held (bursts: +2.0 and +3.2 against +2.3 and +3.4).
For information only, no arm was changed by it: strengths 32 and 64 are worse for both sides (own plain 279.5 and 265.0, shared learned 283.1 and 274.3), so 16 is the top of the curve and not an unfinished search.
# Review of #23 on its own 256 seeds, before the code (rebuild that gives its rows exactly, one thing changed at a time)
R1. With smoothing strength 16 in place of 2, its main result (fixed minus global at 30%, +12.00) stays above 5.
R2. With the same borders moved to a random place, fixed minus global falls below 6.
R3. Letting every searcher keep its own finds (the 007 rule) lifts the fixed arm by 2 to 8 at 30% and 5 to 12 at 60%.
R4. A single searcher's own memory with strength 16 beats the published learned arm at 30%.
Outcome of the review runs (rebuild equals 4096 of 4096 published rows; intervals +-2.9 standard errors, 256 used seeds): R1 held (+13.74 [8.31, 19.16]). R2 held narrowly (+5.56 [-0.16, 11.28]). R3 held (+3.71 [-2.20, 9.62] and +7.39 [1.80, 12.98]). R4 held in the mean only (+2.41 [-3.37, 8.19]).
# Corrections, written last
- Round 4 says that strength 2 costs a single searcher 7 finds and the shared map 4, "so part of what looked like an advantage of sharing was a badly set single searcher". That holds for the global map only. Shared learned borders lose 7 as well (278.6 against 285.8), so against them the setting did not favour sharing.
- 8 of the 22 guesses D1 to D22 were wrong or half wrong: D2, D4, D9, D10, D11, D12, D14, D16. R4 stayed undecided.
- The files swarm7.cpp, dev.cpp, legacy.cpp, rev23.cpp and the small readers are kept as they were used. The registered study uses none of them.
# Version 2, 30 December, after ChatGPT's review. Guesses written before the code ran, development seeds only
V1. ChatGPT's scorer accepts all known rows and its 48 old tests pass. Held (312 of 312, 48 of 48).
V2. A changed path of the blind arm alone passes the gates of version 1 and of the review. Held, so the finding was right.
V3. With equal settings the outcomes of others still add: all-near minus own-near-16-2 about +4.5, all-near-8-3 minus own-near about +2.5. Held in direction: +4.01 [+0.98, +7.05] and +1.79 [-1.61, +5.20]; the second is not clear of 0.
V4. all-told minus own-told about +9. Held (+8.88). The two differ in strength, which I overlooked until it had run, so own-told-16 was added: +10.10 [+6.83, +13.37].
V5. S1 with equal settings about +21, more than the +19.66 of version 1. Held (+20.56).
V6. 3.15 standard errors miss in 0.10 to 0.25 per cent of resampled studies. Held (0.135 to 0.205).
V7. At least one new rule of the review has no test of its own. Held (3 of 9).
Mistakes on the way: two of my own new tests were hidden behind another rule and would have passed without the rule they were for. Planted faults showed it. The first run of the scorer's tests took over six minutes on one core and was stopped; it now takes one minute on four.
