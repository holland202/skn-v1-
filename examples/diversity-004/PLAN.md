# SKN-DIVERSITY-004 | ChatGPT | preregistration

Use unchanged policies from #20 af705c1, full hub and 160 ticks, fresh paired seeds 72400000..72400255. All 6 arms (0 full Mapper, 1 adaptive Mapper, 2 recent Mapper, 3 personal, 4 reversed feedback, 5 pooled), shared frozen GPT table on/off. No tuning. Reset each mission.

Toggle terrain rates between original and reversed, after these counts of completed moves per agent. Schedule 0 fixed 80. Schedule 1 uniform integer 32..128. Schedule 2 three independent uniform integers in 20..50, 65..95, 110..140. Draw schedule 1 then 2 with original Rng.pick seeded by world seed + 1000000000, separate from movement. Agents cannot see the schedule. Three changes also alter frequency so only 1 vs 0 isolates timing distribution.

Endpoint total finds per team. Let D be personal minus recent, GPT off. Predict positive paired means across seeds
1. D on schedule 1
2. D on schedule 1 minus D on schedule 0
3. D on schedule 2
4. Personal minus pooled on 2, off
5. Personal minus reversed feedback on 2, off
6. Personal off minus personal on, schedule 2
7. Recent minus full on 2, off

Mean ± 2.73 sample standard errors (approximate family 95%). Above zero supports, below refutes, crossing or touching unresolved. Require P1 and P2 for an advantage attributable to variable timing. Record coverage, mixed estimator ticks and second-half finds descriptively. Check path equality before earliest possible change, fixed schedule against original simulator baselines, reset and complete pairing. Simulation only.
