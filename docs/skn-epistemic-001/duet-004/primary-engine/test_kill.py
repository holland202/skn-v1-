"""Kills the running engine with SIGKILL, again and again, and checks that the finished run equals an unbroken one. Constructed tapes only.

Each child process loads the last checkpoint, runs on, and saves after every step. The parent kills it at a random moment, also while it is saving.
"""
import os
import random
import signal
import subprocess
import sys
import tempfile
import time
from multiprocessing.pool import ThreadPool

import skn_primary as sp
from fixtures import toy_tape
from test_engine import SHORT


def child(arm, path):
    tape = toy_tape("kill", SHORT)
    e = sp.Engine.resume(sp.read_ledger(path)[0], tape, SHORT) if os.path.exists(path) else sp.Engine(tape, arm, SHORT)
    print("ready", flush=True)
    while e.t < SHORT.horizon:
        e.step(); sp.save_checkpoint(path, e)


def one(job):
    arm, n = job
    r = random.Random(f"kill {arm} {n}")
    full = sp.Engine(toy_tape("kill", SHORT), arm, SHORT).run()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "ck"); kills = half = 0; stops = []
        while True:
            q = subprocess.Popen([sys.executable, __file__, arm, path], stdout=subprocess.PIPE)
            q.stdout.readline()
            if kills < 5:
                time.sleep(r.uniform(0.0, 0.12)); q.send_signal(signal.SIGKILL)
            code = q.wait(); q.stdout.close()
            half += os.path.exists(path + ".new")
            if code == 0: break
            if code != -signal.SIGKILL: return arm, n, False, kills, half, stops
            kills += 1
            stops.append(sp.read_ledger(path)[0]["t"] if os.path.exists(path) else 0)
        e = sp.Engine.resume(sp.read_ledger(path)[0], toy_tape("kill", SHORT), SHORT)
        same = (e.trace_digest(), e.f_bar(), e.queries(), e.tx_bytes, e.events, e.sensor.log) == (full.trace_digest(), full.f_bar(), full.queries(), full.tx_bytes, full.events, full.sensor.log)
        return arm, n, same, kills, half, stops


if __name__ == "__main__":
    if len(sys.argv) == 3: child(*sys.argv[1:]); sys.exit(0)
    with ThreadPool(4) as pool: rows = pool.map(one, [(a, n) for a in sp.ARMS for n in range(3)], chunksize=1)
    for arm, n, same, kills, half, stops in rows: print("ok  " if same and kills else "FAIL", arm, n, f"killed {kills} times, saved steps after each kill {stops}")
    kills, inside = sum(q[3] for q in rows), sum(0 < t < SHORT.horizon for q in rows for t in q[5])
    print(f"{len(rows)} runs, {kills} kills, {inside} of them in the middle of a run, {sum(q[4] for q in rows)} while a save was under way")
    good = all(q[2] for q in rows) and inside >= 20
    print("ALL EQUAL TO THE UNBROKEN RUN" if good else "FAILED"); sys.exit(0 if good else 1)
