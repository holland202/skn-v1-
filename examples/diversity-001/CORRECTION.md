# Scoring correction, before the first verdict
Run at 70cd858c5c7b5a36b267348b014cfb5044f87712 produced 56,320 rows. The simulator returned 0. score.py exited 1 in replay() before scoring.

    File "score.py", line 82, in replay
        assert (count,len(seen),sent,format(sig,'x'))==(rec.finds,rec.unique,rec.up,rec.path)
    AssertionError

rec is a pandas Series. rec.unique refers to a bound method. Use rec["unique"] to access the stored count. With that single change the 6,400-move replay check passed on the original files. No change to simulation, inference, predictions, seeds, thresholds or comparisons. Rerun and compare these original SHA-256 values before reporting results.

    2011dfda9a64c221aa7fde16503cbd8b17d2e82605d5246a88181c2718eca544  raw.csv
    a9efdbfab421e97ce6373d3958299345344c0f428d1d1ca81d466f58c3e6d073  trace.csv
    89552e9cb944856a3a644dd36615c863c2908f1cdff4d89cc314367daeb82d24  world.csv

First run: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, x86_64, OpenMP threads 4. Simulator elapsed seconds 2.351, user CPU seconds 9.187, Linux peak RSS KiB 76616.
