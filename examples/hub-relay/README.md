# SWARM-HUB-RELAY-001 · Should a new task inherit the last task's map knowledge?

Eight simulated searchers reset their working memory each task. The hub still shares
current observations. What changes is whether it also sends the previous task's
resource counts by terrain type. This is a standalone simulation, not SKN flight
code, a hardware test or a change to the controller.

| Prior information | Resource rates reverse | Rates stay stable |
|---|---:|---:|
| None (empty) | 749.89 | 742.36 |
| Always include (full) | 700.69 | 746.69 |
| Check first (gate) | 749.25 | 745.66 |

Mean total finds across four 80-step missions per run. Each column uses 64 paired
seeds (45000–45063) on fresh 100×100 wrapping grids. In the reversal condition
terrain yields reverse at mission 3. The gate waits eight steps, then accepts the
previous counts for the rest of the task only if both samples rank the same terrain
first by smoothed yield. This tests agreement, not the truth of every report.

## Predictions from the local plan

Paired differences with approximate 95% intervals (1.96 standard errors,
no multiplicity correction). Local plan only, not an external preregistration.

- Full beats empty, stable totals: +4.33 [−2.22, +10.88], unresolved.
- Gate beats full, reversal mission 3: +45.92 [+39.28, +52.56], supported.
- Gate beats empty, reversal totals: −0.64 [−4.14, +2.86], unresolved.

The gate reduced the cost of stale advice. It did not establish an advantage
over sending only current observations. Reset by default is a reasonable baseline.
A future test could vary how often the environment changes.

## Reproduce

From this directory, with Python 3.12.16 (standard library only), run in a
clean subdirectory because the simulator overwrites raw.csv in its working directory:

    mkdir check && cd check
    python ../relay.py > results.txt
    cmp raw.csv ../raw.csv
    cmp results.txt ../results.txt

384 runs. False = reversal, True = stable. Columns after policy are missions
1–4 and total. Contrast indices 2 and 4 mean mission 3 and total respectively.
One walker is replaced in mission 2; isolated shadow probes do not affect scores.
Hub communication stops in the last 40 steps of mission 4, with neighbor fallback.
This timing differs from earlier reset pilots, so compare policies within this study.
The simulation models buffered observations in memory, not durable archival,
verified delivery, packet costs or a production reset protocol.
