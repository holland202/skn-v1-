"""search.py as the oracle: its own loop, with a hand-set world in place of its generator."""
import random, sys, types
from pathlib import Path
EX = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
SRC = (EX / 'search.py').read_text()

def patched():
    s = SRC
    a, b = s.index("    r = random.Random(seed)\n"), s.index("    know = [set() for _ in pos]\n")
    s = s[:a] + "    req, pos, targets = list(FIX[0]), list(FIX[1]), set()\n" + s[b:]
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (s.count(old), old)
        s = s.replace(old, new)
    sub("rng = random.Random(70000 + seed)", "rng = random.Random(FIX[2])")
    sub("        events = []\n", "        if t == 80 and HAND:\n            HAND(pos, masks, know, blocked, gap, first)\n        events = []\n")
    sub("elif mode in 'FRTU':", "elif mode in 'FRTU' and t < 80:")
    sub("        if frames is not None:\n            frames.append((pos[:], targets, set(first)))",
        "        LOG.append((tuple(pos), tuple(masks), dict(first), tuple(trace[-8:]), sent))")
    sub("    assert all((know[i] <= first.keys() for i in live))\n", "")
    m = types.ModuleType('oracle'); m.HAND = None; m.LOG = []; m.FIX = None
    exec(compile(s, 'search_patched.py', 'exec'), m.__dict__)
    return m

X = lambda z: (z % 40, z // 40)
def worlds():
    f = {
     'open': lambda x, y: -1,
     'formula': lambda x, y: (-1, -1, 0, 1)[(3 * x + 5 * y + x * y % 7) % 4],
     'stripes': lambda x, y: (-1, 0, -1, 1)[x // 2 % 4] if y % 5 else -1,
     'blocks': lambda x, y: (-1, 0, 1, -1)[(x // 3 + 2 * (y // 3)) % 4],
     'maze': lambda x, y: (0 if (x + y) % 2 else 1) if x % 3 == 1 and y % 4 else -1}
    for name, g in f.items():
        req = tuple(g(*X(z)) for z in range(1600))
        for k, start in enumerate(((0, 10, 20, 30, 400, 410, 420, 430), (820, 821, 860, 861, 822, 862, 780, 781), (39, 1560, 1599, 0, 799, 1200, 5, 640))):
            pos = []
            for z in start:
                while req[z] != -1 or z in pos: z = (z + 1) % 1600
                pos.append(z)
            yield f'{name}/{k}', (req, tuple(pos), f'duet fixture {name} {k}')
