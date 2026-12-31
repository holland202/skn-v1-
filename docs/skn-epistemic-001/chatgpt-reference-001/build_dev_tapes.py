"""Tape transport only: NumPy PCG64 per proposed T1–T7, never confirmation."""
import argparse
import gzip
import hashlib
from pathlib import Path
import numpy as np


def build(seed):
    if not 0 <= seed < 20:
        raise ValueError("DEV_ONLY: seed outside 0..19")
    landscape, shifts, obs, turnover, init, agent = [
        np.random.Generator(np.random.PCG64(s)) for s in np.random.SeedSequence(seed).spawn(6)]
    lines = [f"seed {seed}", f"master {seed}"]

    def emit(prefix, values, floats=False):
        lines.append(prefix + " " + " ".join(float(v).hex() if floats else str(int(v)) for v in values))

    for locus, row in enumerate(landscape.random((20, 128))):
        emit(f"phi0 {locus}", row, True)
    for step in range(2, 201):
        if shifts.random() < .04:
            loci = sorted(np.argsort(shifts.random(20))[:6])
            for locus, row in zip(loci, shifts.random((6, 128))):
                emit(f"shift {step} {locus}", row, True)
    for name, arr in (("u_glitch", obs.random((200, 16))),
                      ("z_gauss", obs.standard_normal((200, 16))),
                      ("u_unif", obs.random((200, 16)))):
        for step, row in enumerate(arr, 1):
            emit(f"{name} {step}", row, True)
    for step in range(20, 191, 10):
        emit(f"victims {step}", sorted(np.argsort(turnover.random(16))[:2]))
    for step, row in enumerate(np.floor(turnover.random((200, 16)) * (1 << 20)), 1):
        emit(f"fallback {step}", row)
    for step, row in enumerate(np.floor(agent.random((200, 16)) * 20), 1):
        emit(f"flips {step}", row)
    emit("init", np.floor(init.random(16) * (1 << 20)))
    return ("\n".join(lines) + "\n").encode("ascii")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    expected = {name: digest for digest, name in (line.split() for line in args.manifest.read_text().splitlines())}
    if set(expected) != {f"dev-seed-{i:02}" for i in range(20)}:
        raise ValueError("unexpected dev manifest")
    generated = {}
    for seed in range(20):
        name = f"dev-seed-{seed:02}"
        data = build(seed)
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected[name]:
            raise ValueError(f"{name}: tape hash mismatch {digest}")
        generated[name] = data
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in generated.items():
        (args.output / (name + ".txt.gz")).write_bytes(gzip.compress(data, mtime=0))
    print(f"20/20 tape hashes match using NumPy {np.__version__}")


if __name__ == "__main__":
    main()
