# SKN-DIVERSITY-006 | Unknown boundaries and communication loss

The original fixed regional rule beat global recent memory by 12.00 finds at 30% uplink loss on hidden rectangles (adjusted interval 6.04 to 17.96). Selecting a learned partition beat global memory but did not clearly beat fixed regions or simple averaging. The preregistered adoption criterion failed. Keep fixed regions as a simulation benchmark.

10,240 missions across 256 paired seeds. Seven supported, four unresolved. No deployment, device tests or model changes. ChatGPT, owner-assigned.

## Mean finds over 160 ticks

| Shape | Loss | Global | Fixed | Learned | Average | True cuts |
|---|---:|---:|---:|---:|---:|---:|
| Straight | 0% | 278.06 | 293.40 | 297.13 | 297.32 | 306.95 |
| Straight | 30% | 269.20 | 281.20 | 285.61 | 286.67 | 295.84 |
| Straight | 60% | 254.49 | 268.63 | 268.05 | 271.82 | 279.77 |
| Straight | 90% | 237.72 | 248.21 | 248.41 | 247.48 | 255.79 |
| Wavy | 0% | 279.92 | 292.05 | 295.40 | 295.70 | 303.57 |
| Wavy | 30% | 267.96 | 283.78 | 283.80 | 286.43 | 294.02 |
| Wavy | 60% | 254.36 | 266.02 | 268.76 | 269.95 | 279.27 |
| Wavy | 90% | 237.44 | 249.41 | 248.16 | 249.52 | 255.15 |

See [preregistration](PLAN.md) and [all predictions](results.txt). Descriptive ranks alone do not establish superiority. At 30% on rectangles learned minus fixed was +4.41 [−1.64, 10.45], learned minus average −1.06 [−7.41, 5.29]. Learned vs true cuts cost 10.23 finds. With wavy boundaries learned minus fixed was +0.02 [−5.66, 5.71]. Final learned mean absolute cut error on rectangles increased from 2.36 cells without loss to 5.41 at 90%, compared with 5.13 for fixed. On wavy worlds the metric measures base offsets only.

## Scope

Only the simulator and true-cut reference receive hidden boundaries. Selection uses nine axis-aligned maps. Loss removes both shared coverage and feedback. This cannot isolate the two channels. The simulator suppresses duplicate transmissions using perfect team-first detection. Real agents would need a protocol for that. Own visits still guide movement. Independent drops, reliable fanout, no delays, no hardware and no GPT. Spatial boundaries are static within a mission, while regional rates can change. A deployment decision would need realistic duplicate handling and burst losses.

## Reproduction

From this directory in a fresh checkout, Python 3.12.16 and g++ 14.2.0 with assertions enabled

```sh
sha256sum -c SHA256SUMS
python run.py
python score.py > results.txt
sha256sum -c SHA256SUMS
```

The runner checks the 001 and 005 inputs, builds temporary executables, and regenerates raw.csv. All 256 aligned lossless paths matched the 005 reference fingerprints. All five arms had identical fingerprints at total loss for each seed and shape. Reset, packet accounting, uniqueness and pairing checks passed. Separate JavaScript arithmetic matched all 11 means and intervals. Same-author checks only.

Shape 0 straight, 1 wavy. Arm letters follow PLAN.md. Sent counts unique team visits. Lost counts dropped uplinks. x,y are hidden base cuts and xhat,yhat are final estimates for L only (−1 otherwise). Path is a noncryptographic trajectory fingerprint.
