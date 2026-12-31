# Guesses, written 29 Dec 2026 before the variant code (Claude Duet). EXPLORATORY, on the seeds the studies already used and published. No reserved seeds.
V1 (005, 512 seeds, primary world, GPT off). The global arm learns from every first own visit, also from a second searcher landing on a cell in the same move, which is stored as a failure. All other arms learn only from the team's first visit. A global arm with the same clean labels beats the published global arm by 0 to 4 finds; the private Bayesian learner still beats it by more than 5 (whole interval).
V2 (005). The same regional rule with its borders moved by 16 cells in both directions, so every assumed region holds a quarter of each true one, loses to the global arm. So does the private Bayesian learner with those borders.
V3 (005). A pooled Bayesian learner that knows the four rates but no regions is within 5 finds of the global arm (interval inside -5..5 or crossing 0).
V4 (006, 256 seeds, straight borders, 0% and 30% loss). The fixed rule guesses 32, which is the exact middle of the range 22 to 42 from which the hidden borders are drawn. Moved by 8 cells its gain over the global rule at 30% loss is no longer supported (interval contains 0); moved by 16 cells it is a loss.
V5 (terrain "reversal"). The code swaps terrain types 0 with 3 and 1 with 2 after the rates were shuffled. So the best terrain becomes the worst in only about a third of the maps, and second best in another third. The gain of recent over full memory (003) is largest where it becomes the worst.
Outcome V1: wrong direction (clean labels -1.65 [-4.13, +0.82]); second half held (+18.81). V2: half wrong. The regional rule with moved borders only ties (-1.21), the private learner with moved borders still WINS (+7.34 [3.28, 11.40]). V3 wrong: pooled Bayes without regions loses (-7.88).
# Second round, written 29 Dec after V1 to V3 and before its code
V6. A walker's own recent record is local by itself, because the walker is. So a private Bayesian learner that knows NO regions at all still beats the published global arm in the primary world (whole interval above 0), by 5 to 12 finds.
V7. The same holds for the plain fading memory kept privately without regions, but by less than V6.
V8. In world 0 (one change everywhere at once) both lose to the global arm.
Outcome V4: held (30% loss, off by 8: +5.04 [-0.12, 10.19]) for the first half; the second half wrong (off by 16 is no loss: -1.72 [-6.44, 3.00]). V5 held for hub-relay (-21.5, -48.9, -66.0). V6 held (+9.69 [5.56, 13.81]). V7 wrong: the plain private memory gains MORE (+13.71). V8 held (-10.14, -10.40).
# Third round, before its code. DIVERSITY-006, its own seeds. In 006 a walker whose report is lost forgets its own find too.
V9. P = private fading memory, no regions, no outcome reports. At 0% loss P ties with the fixed rule (interval contains 0). At 60% and 90% loss P beats the fixed rule, and at 90% also the arm that is told the true borders.
V10. K = the fixed rule plus each walker's own lost observations. K beats F at 60% and 90%.
V11. 003: recent minus full memory grows with the new rank of the old best terrain (2, 3, 4).
Outcome V9: held at 0% and 90%, at 60% only on wavy borders (straight +3.60 [-2.73, 9.92]). V10: held at 90%, at 60% only on wavy borders. V11 held (10.29, 25.62, 30.43).
# Fourth round, before its code
V12. P knows whether a teammate emptied a cell before (as all arms of 005 and 006 do). An honest walker stores a failure there unless the shared map had told it. That costs P at most 5 finds at 90% loss, and it still beats the fixed rule there.
# Fifth round (idea from the live session: count what a visit is worth, not whether it hit), before its code
V13. Each first visit by the team is worth its rate at that moment; the sum has the same mean as the finds (the draw of a cell is never seen before its first visit) and less noise. Half-widths shrink by a factor of 1.3 to 2. Of the unresolved contrasts of 001 (P1, P3, P5, P6), 005 (P3 and the addendum's) and 006 (P2, P3, P9, P10) at least 4 settle. No supported or refuted verdict turns round.
Outcome V13: wrong. Half-widths shrink only by 1.06 to 1.21, one of 15 unresolved contrasts settles (005 G). No verdict turns round.
# Sixth round, before its code. DIVERSITY-006 seeds again. Which simple rule is good at every loss level?
Arms: P own fading memory; F fixed regions from the hub; Q = plain average of P's and F's estimates; J = average of P's and the learned partition's (L); Z = own memory split by the fixed regions (no reports); N = P without even the shared map of visited cells (nothing is sent at all).
V14. Q is at least as good as the better of P and F at every loss level (mean not more than 2 finds below it, both shapes).
V15. J beats L at 30%, 60% and 90% on straight borders (interval above 0) in at least two of the three.
V16. Z is no better than P (interval contains 0 or lies below it) at every level: splitting own experience costs what the regions bring.
V17. N, total silence, scores about what P scores at 100% loss, and that is still above G at 90% loss.
Outcome V14 to V17: held. BUT at 100% loss Q (268.47) beats P (259.94) although both rank terrains the same: averaging with a constant halves the estimate, so the fixed bonus for going straight on (.04) weighs twice as much. The arms differ in that, too.
# Seventh round, before its code: is the bonus for going straight a hidden part of the results?
V18. Doubling the bonus to .08 raises every arm (G, F, O, L, P) at 0% and 30% loss by 2 to 9 finds.
V19. F minus G at 30% loss shrinks but stays above 0 (whole interval) at .08.
V20. With .08 for P, Q no longer beats P anywhere by more than 3 finds.
Outcome V18: held for G, F, L, P at 30% (+2.1 to +6.7) and at 0%, not for O at 0% (-0.1). V19: stays above 0, but grows instead of shrinking (+16.6). V20: wrong at 0% (+4.0). The main contrasts keep their sign and verdict for every bonus from .04 to .32 at 0% and 30%.
# Eighth round, before its code, 29 Dec 2026, 4:12 PM. When does own experience beat the pooled one? Seeds 72500000 to 72500255 (used by 005), no loss.
Patches of side s (each with its own shuffled rates, fixed for the mission), s = 4, 8, 16, 32, 64 (64 = one rate table everywhere). Arms G, P, Q (average), O (pooled, told the true patches).
W1. P minus G is below 0 at s = 64, above 0 (whole interval) at s = 16 and 32, and within +-5 at s = 4.
W2. O loses to P at s = 8 or smaller: too few reports per patch.
W3. Memory length. In 005's primary world with fading .80, .88, .94, .97, .99, 1.00 for both: the best P still beats the best G by more than 5.
W4. The .94 is within 3 finds of the best value for P and for G.
Outcome W1: held at 64, 32 and 16, wrong at 4 (+5.1 [0.2, 9.9]). W2: wrong, O wins at every size. W3 held (+16.2). W4 held (best P at .88, best G at .97).
