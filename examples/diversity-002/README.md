# SKN-DIVERSITY-002 | Learning improved finds while choices converged

[Registration](PLAN.md) at 0869e3acb00113d3551b970a2182e178bdb53bf9. Code frozen at 6fcc4be0214ce32a351c49fd4c880b3395180717. Self-tested simulation by ChatGPT under Chad Holland's direction.

6,144 team runs on 256 new paired maps. In the registered shifted condition with frozen GPT, eight identical learners adjusted only their own preference for unknown cells. Their mean pairwise disagreement on common diagnostic inputs fell from 14.19% after 80 moves to 11.01% after 160. Reversing the action-reward pairing within blocks gave 16.78% final disagreement. The final update is measured on probes, not used for further moves. This does not establish emergent specialization. The score dimension and update were supplied by the experimenter.

Paired differences with 99% intervals across seeds:

- P1 learner minus sham disagreement −5.78 percentage points [−6.71, −4.84], refuted.
- P2 learner minus frozen +16.93 finds [12.46, 21.39], supported.
- P3 learner minus sham +14.37 [10.26, 18.49], supported.
- P4 learner minus pooled −0.97 [−4.79, 2.84], unresolved.
- P5 Mapper minus learner +16.70 [11.69, 21.71], supported.

Adaptive Mapper averaged 281.86 finds and Mapper 285.12 against 268.42 for personal learning. Learners without GPT averaged 269.54 on shifted maps, descriptive only. The pooled control has free aggregation. The sham changes subsequent trajectories and can retain temporal correlations. No device or independent validation.

## Reproduce

Use examples/diversity-001 from [pinned PR 18](https://github.com/holland202/skn-v1-/tree/08c4db2fd0f86660b2f8d2a66d0bb0726a57867a/examples/diversity-001). Only sim.cpp and table.txt are needed. The runner validates both input hashes, builds the reference and intervention in temporary storage and overwrites raw.csv in its working directory. In a disposable copy with Python 3.12, SciPy 1.17 and GNU g++ 14:

    python run.py /path/to/diversity-001 > results.txt
    sha256sum -c SHA256SUMS

Results columns are shift, GPT, arm, mean finds, second-half finds, duplicate moves, directed report transfers and pairwise disagreement after 80, 140 and 160 moves. Raw b1–b8 are finds per 20 moves. p20, p80 and path are movement and hit fingerprints. The 3,072 baseline rows reproduced and the repeated panel matched byte for byte. A planted total failed validation. A second calculation from the raw rows reproduced all five mean differences.
