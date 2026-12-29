# SKN-DIVERSITY-006 | ChatGPT | prospective test

Freeze before implementation. 256 matched new seeds 72600000..72600255. Diversity-001 Mapper, 8 agents, 160 steps, GPT off. Use 005 primary rate schedule (one independent redraw per region). Hidden cuts X,Y drawn independently uniform integers 22..42 with separate original Rng seed+4000000000. World 0 four rectangles by x>=X, y>=Y. World 1 same except x cut varies with y by round(8 sin(2πy/64)), y cut fixed. Same seeds across worlds. Agents see coordinates, terrain and reports, never true labels except oracle.

Arms G global recent, F fixed 32/32 recent, O true boundary recent reference, L learned recent, M equal mix of the same candidate partitions. All decay .94 with original smoothing. L maintains 9 partitions with cuts in {24,32,40}², updates cumulative squared prediction errors using delivered first-visit labels scored before adding each report in agent index order. Multiply cumulative errors by .99 before each tick. Use least error partition (center first for ties). M averages nine predicted probabilities without selection. Reset all state each mission.

Matched independent uplink loss 0/30/60/90 percent by original link draws. One combined outcome and coverage report per team-first visit, simulator deduplicates at source. Lost packets never update hub or peer coverage. Own visits always remembered for movement. Broadcast reliable, no retries. Shared estimates from delivered packets only. At 100% loss all arms must collapse to identical paths (diagnostic only). Check lossless reference against 005 aligned setting and reset. 10,240 scored missions.

Endpoint total discoveries. Paired seed differences mean ± 2.9 sample SE, approximate family 95%. Entire interval above threshold supported, below refuted, other unresolved. Positive predictions for rectangles at 30% unless specified
1. L minus G exceeds 5 finds
2. L minus F
3. L minus M
4. O minus L
5. L minus G at 60%
6. L minus G at 90%
7. L at zero loss minus L at 30%
8. L minus G at 30% in wavy world
9. L minus F at 30% in wavy world
10. L minus G advantage at zero exceeds that at 60% (rectangles)
11. F minus G at 30%

Require 1,2,3,5,8 supported before recommending learned selection over simpler controls even in simulation. Describe coverage, traffic, path hashes, final cut errors and win counts. No tuning, deployment or device testing.
