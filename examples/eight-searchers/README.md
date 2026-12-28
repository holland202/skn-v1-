# Eight searchers: share a map, not a destination

This standalone simulation borrows the [ring and full neighbor lists](../../skn/simulation.py)
and [simultaneous neighbor updates](../../skn/swarm.py) from SKN as design ideas.
SKN's pose consensus brings nodes together. Here walkers should spread out,
so they merge observations instead of averaging positions. No SKN controller,
radio, learning model or hardware runs in this example.

![Eight walkers exploring a 40 by 40 field](replay.svg)

**[Open replay](replay.svg)** — if the preview is static, download the SVG and open
it locally in a browser. Reload to restart. First uniform map (seed 128), ring
with frontier routing: 37 of 80 targets, 752 cells visited. Gray targets are
visible to the viewer only. The two walker colors denote access classes.
Opposite map edges connect. Multiple walkers can occupy the same cell.

## What changed?

On each step a walker prefers a compatible gap reported by another class,
then an unknown cell. When only repeats are available, frontier routing takes
one step on a shortest known path toward unexplored ground. The ring sends
only missing observations to two neighbors per round. It shares visits and
class restrictions, not a beacon directing everyone to a find.

SWARM-KNOWLEDGE-002, exploratory means out of 80 targets. Each column uses
128 uniform and 128 clustered maps, with matched starts and tie draws.
Eight walkers take 160 turns; in the loss condition two stop after turn 80.

| Mode | Movement and sharing | Intact | Two removed |
|---|---|---:|---:|
| A | Local, silent | 32.23 | 29.14 |
| D | Local, broadcast every observation | 33.65 | 30.35 |
| F | Local, broadcast differences | 33.65 | 30.35 |
| R | Local, ring | 33.45 | 30.29 |
| S | Frontier, silent | 34.31 | 31.22 |
| T | Frontier, ring | 41.30 | 37.09 |
| U | Frontier, broadcast differences | 41.50 | 37.50 |

Hold movement fixed: T minus S averaged +6.99 targets intact and +5.87 after loss.
With local movement alone, R minus A was only +1.22 intact. The ring did not
beat U. It used fewer sender–recipient batches (2,557 vs 7,672 intact) but
delivered **more** individual facts (8,560 vs 7,672) due to relaying.
Reliable links, free peer inventory comparison and automatic ring repair
are assumptions. This is not evidence of bandwidth or energy savings.
Next test: charge for inventory exchange and delay or drop updates.

The first part of that test has been run: [K10](../../docs/RESULTS_2026-12-28.md) drops messages and forbids the
look into a neighbour's memory. Delays are still open.

## Separate evidence: what should walkers share?

The earlier [SWARM-SHARE-001 study](https://github.com/holland202/principia-artificialis/blob/8be29fba0ba33d7a532a2e62f4905b1419c20e53/docs/SWARM-SHARE-001_RESULTS.md)
used different movement and maps. Holding stride movement fixed, percentages
of targets found over 2,048 maps per layout were:

| Layout | Alone | Visits | Finds | Both |
|---|---:|---:|---:|---:|
| Patches | 78.80 | 79.38 | 76.41 | 80.90 |
| Scattered | 53.03 | 55.78 | 46.50 | 53.20 |

Visits helped in both layouts; attraction to finds alone hurt in both.
The earlier 65 vs 73 demonstration changed movement and communication
together. It is not the replay above or a communication-only comparison.

## Reproduce

From this directory with Python 3.11+ (standard library only):

    python search.py
    python search.py --svg > local.svg

Output: loss flag, mode, then means for targets, distinct cells, visited
locations known per active walker, repeat moves, blocked attempts, fact
deliveries, locations first visited by the first two walkers before halfway,
those locations known to another walker at halfway, and nonempty batches.
Starting positions do not count as inspections. No device or network required.
