import random
cells = list(range(1600))

def xy(x, y):
    return x % 40 + 40 * (y % 40)
nbr = [[xy(z % 40 + a, z // 40 + b) for a, b in [(0, 1), (1, 0), (0, -1), (-1, 0)]] for z in cells]

def run(seed, mode, loss, frames=None):
    r = random.Random(seed)
    req = [-1] * 800 + [0] * 400 + [1] * 400
    r.shuffle(req)
    pos = r.sample([z for z in cells if req[z] < 0], 8)
    if seed < 10000:
        targets = set(r.sample(cells, 80))
    else:
        centers = r.sample(cells, 8)
        targets = set()
        while len(targets) < 80:
            z = r.choice(centers)
            targets.add(xy(z % 40 + round(r.gauss(0, 2)), z // 40 + round(r.gauss(0, 2))))
    know = [set() for _ in pos]
    blocked = [set() for _ in pos]
    gap = [set() for _ in pos]
    first = {}
    sent = repeat = fail = 0
    rng = random.Random(70000 + seed)
    live = range(8)
    # Bit ranges: visited, blocked for class 0, blocked for class 1.
    masks = [0] * 8
    batches = 0
    trace = []
    if frames is not None:
        frames.append((pos[:], targets, set()))
    for t in range(160):
        if t == 80:
            lost = {z for z, i in first.items() if i < 2}
            retained = len(lost & set.union(*know[2:]))
            if loss:
                live = range(2, 8)
        events = []
        for i in range(8):
            u = rng.random()
            if i not in live:
                continue
            options = nbr[pos[i]]
            ranks = [-1 if z in blocked[i] else 0 if z in know[i] else 2 if z in gap[i] else 1 for z in options]
            best = max(ranks)
            ties = [z for z, v in zip(options, ranks) if v == best]
            z = ties[int(u * len(ties))]
            if mode in 'STU' and best == 0:
                # Route through known cells only when local exploration stalls.
                queue = [(v, v) for v in ties]
                seen = {pos[i], *ties}
                queue = queue[queue.index((z, z)):] + queue[:queue.index((z, z))]
                for v, step in queue:
                    if v not in know[i]:
                        z = step
                        break
                    for w in nbr[v]:
                        if w not in seen and w not in blocked[i]:
                            seen.add(w)
                            queue.append((w, step))
            trace.append(z)
            bad = req[z] not in (-1, i % 2)
            if bad:
                blocked[i].add(z)
                fail += 1
            else:
                pos[i] = z
                know[i].add(z)
                repeat += z in first
                first.setdefault(z, i)
            bit = 1 << z + (1600 * (1 + i % 2) if bad else 0)
            masks[i] |= bit
            if mode == 'D':
                events.append((i, z, bad))
        if mode == 'D':
            for i, z, bad in events:
                for j in live:
                    if i == j:
                        continue
                    sent += 1
                    batches += 1
                    if not bad:
                        know[j].add(z)
                    elif i % 2 != j % 2:
                        gap[j].add(z)
                    else:
                        blocked[j].add(z)
        elif mode in 'FRTU':
            # Snapshot: an update can travel only one hop per tick.
            old = masks[:]
            for k, j in enumerate(live):
                peers = [live[k - 1], live[(k + 1) % len(live)]] if mode in 'RT' else live
                for i in peers:
                    delta = old[i] & ~old[j]
                    if not delta:
                        continue
                    batches += 1
                    sent += delta.bit_count()
                    fresh = delta & ~masks[j]
                    masks[j] |= delta
                    while fresh:
                        bit = fresh & -fresh
                        fresh -= bit
                        kind, z = divmod(bit.bit_length() - 1, 1600)
                        if not kind:
                            know[j].add(z)
                        elif kind - 1 == j % 2:
                            blocked[j].add(z)
                        else:
                            gap[j].add(z)
        if frames is not None:
            frames.append((pos[:], targets, set(first)))
    assert len(first) + repeat + fail == (1120 if loss else 1280)
    assert all((know[i] <= first.keys() for i in live))
    return ([len(targets.intersection(first)), len(first), sum((len(know[i]) for i in live)) / len(live), repeat, fail, sent, len(lost), retained, batches], trace)


def replay():
    """First uniform map, no failures. Record actual positions, not attempted moves."""
    frames = []
    row, _ = run(128, 'T', False, frames)
    assert row[:2] == [37, 752] and len(frames) == 161
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 690" width="600" height="690">',
           '<title>Eight searchers • ring sharing • seed 128</title>',
           '<rect width="600" height="690" fill="#09182a"/>',
           '<g font-family="sans-serif" fill="#edf6ff">',
           '<text x="40" y="42" font-size="27" font-weight="bold">Eight searchers  /  Ring relay</text>',
           '<text x="40" y="74" font-size="17">160 steps   ·   80 targets   ·   No central planner</text>',
           '<rect x="40" y="98" width="520" height="520" fill="#122d44"/>']
    def point(z):
        return 46 + 13*(z%40), 104 + 13*(z//40)
    def path(cells):
        return ''.join('M%d %dh.1' % point(z) for z in sorted(cells))
    def layer(cells, color, size, tick):
        if cells:
            svg.append(f'<path d="{path(cells)}" stroke="{color}" stroke-width="{size}" stroke-linecap="round" visibility="hidden"><set attributeName="visibility" to="visible" begin="{tick/10}s" fill="freeze"/></path>')
    targets = frames[0][1]
    svg.append(f'<path d="{path(targets)}" stroke="#859cb2" stroke-width="5" stroke-linecap="round"/>')
    previous = set()
    for tick, (_, _, visited) in enumerate(frames):
        new = visited - previous
        layer(new-targets, '#327382', 7, tick)
        layer(new & targets, '#ffbf49', 10, tick)
        previous = visited
    for i in range(8):
        coords = ['%d %d' % point(f[0][i]) for f in frames]
        color = ['#64f6de', '#ff93b8'][i%2]
        values = ';'.join(coords)
        svg.append(f'<g transform="translate({coords[0]})"><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{values}" dur="16.1s" fill="freeze"/><circle r="10" fill="{color}" stroke="#09182a"/><text y="5" text-anchor="middle" fill="#09182a" font-size="14">{i+1}</text></g>')
    svg.append('<text x="40" y="650" font-size="18" fill="#ffbf49">Gold: found</text><text x="180" y="650" font-size="18">Gray: hidden     Teal: explored</text></g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    import sys
    from statistics import mean
    if sys.argv[1:] == ['--svg']:
        sys.stdout.write(replay())
    elif not sys.argv[1:]:
        for loss in (0, 1):
            for mode in 'ADFRSTU':
                rows = [run(seed, mode, loss)[0] for start in (128, 10128)
                        for seed in range(start, start+128)]
                print(loss, mode, *(f'{mean(col):.2f}' for col in zip(*rows)))
    else:
        sys.exit('Usage: python search.py [--svg]')
