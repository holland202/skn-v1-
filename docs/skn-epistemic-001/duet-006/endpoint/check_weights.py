"""How much does each step count in the reported mean? Asked of both engines through their normal entry points, without looking inside.

    python check_weights.py ENGINE_FOLDER PATH/skn_ref_pure.py
World k is worth 1 everywhere at step k and 0 at all other steps, so the reported mean IS the weight of step k. It has to be 1/180 for steps 21 to 200 and 0 for steps 1 to 20.
200 worlds, six arms, two engines. A control breaks each engine once.
"""
import sys
from multiprocessing import Pool
sys.path.insert(0, sys.argv[1])
import test_gemini_at as g
from skn_tapes import Tape
src = open(sys.argv[2]).read()


def load(text):
    m = type(sys)("ref"); sys.modules["ref"] = m; exec(compile(text, "skn_ref_pure.py", "exec"), m.__dict__); return m


ref = load(src)
broken_ref = load(src.replace("        if t >= 21:\n", "        if t >= 19 and t not in (198, 199):\n")); sys.modules["ref"] = ref
one, zero = [1.0] * 128, [0.0] * 128
VICTIMS = {t: sorted({(t // 10 * 3) % 16, (t // 10 * 3 + 7) % 16}) for t in range(20, 200, 10)}


class Broken(g.Base):
    def f_bar(self): return sum(self.step_sums[21:]) / (179 * 16)


def weight(job):
    who, k, arm = job
    start, moves = (one if k == 1 else zero), {}
    if k > 1: moves[k] = one
    if k < 200: moves[k + 1] = zero
    if who in ("Duet", "Duet, broken"):
        grid = lambda v: [[v] * 16 for _ in range(200)]
        tape = Tape("weights", [list(start) for _ in range(20)], {t: (list(range(20)), [list(v) for _ in range(20)]) for t, v in moves.items()}, grid(0.99), grid(0.0), grid(0.5),
                    VICTIMS, grid(500), [1000 + s for s in range(16)], grid(3), master=1)
        return (g.Base if who == "Duet" else Broken)(tape, f"A{arm}", g.CFG).run().f_bar()
    grid = lambda v: {t: (v,) * 16 for t in range(1, 201)}
    m = ref if who == "ChatGPT" else broken_ref
    tape = m.Tape(0, 1, {l: tuple(start) for l in range(20)}, {t: {l: tuple(v) for l in range(20)} for t, v in moves.items()}, grid(0.99), grid(0.0), grid(0.5),
                  {t: tuple(v) for t, v in VICTIMS.items()}, grid(500), grid(3), tuple(1000 + s for s in range(16)))
    return m.run(tape, arm)[1]["mean_fitness"]


if __name__ == "__main__":
    wrong_total = 0
    with Pool() as pool:
        for who, arms in (("Duet", range(6)), ("ChatGPT", range(6)), ("Duet, broken", [0]), ("ChatGPT, broken", [0])):
            jobs = [(who, k, a) for a in arms for k in range(1, 201)]
            bad = [(k, a, w) for (_, k, a), w in zip(jobs, pool.map(weight, jobs, chunksize=10)) if w != (1 / 180 if k > 20 else 0.0)]
            print(f"{who}: {len(jobs)} worlds, wrong weights {len(bad)}", sorted({k for k, _, _ in bad})[:6] if bad else "")
            wrong_total += bool(bad) != ("broken" in who)
    sys.exit(wrong_total)
