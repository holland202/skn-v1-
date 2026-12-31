"""Development only. Constructed component checks, no swarm engine or seeds."""
from math import sqrt
from struct import pack, unpack


def require(ok, case):
    if not ok:
        raise AssertionError(case)


def neighbors(i, offsets):
    return {(i + k) % 16 for k in offsets}


def index(x, locus, modulus):
    # Explicit fixture convention: local bit zero is the focal locus.
    return sum(((x >> ((locus + k) % modulus)) & 1) << k for k in range(7))


def main():
    for offsets in [(-2, -1, 1, 2), (-2, -1, 1, 3)]:
        rotation = all(neighbors((i + 5) % 16, offsets) ==
                       {(j + 5) % 16 for j in neighbors(i, offsets)}
                       for i in range(16))
        correct = all(neighbors(i, offsets) ==
                      {j for j in range(16) if (i - j) % 16 in {1, 2, 14, 15}}
                      for i in range(16))
        require(rotation and correct == (offsets[-1] == 2), 'META-01')
        print('META-01', offsets, 'rotation', rotation, 'adjacency', correct)

    for modulus in [20, 19]:
        complement = all(index(x ^ 0xfffff, i, modulus) == (index(x, i, modulus) ^ 127)
                         for x in [0, 0x55555, 0x80000, 1] for i in range(20))
        correct = index(1 << 19, 19, modulus) == 1 and index(1, 19, modulus) == 2
        require(complement and correct == (modulus == 20), 'META-02')
        print('META-02', modulus, 'complement', complement, 'wrap', correct)

    raw = 0.7
    wire, = unpack('>f', pack('>f', raw))
    threshold = 2.5 * sqrt(2) * 0.015
    for sign in [-1, 1]:
        sensor = (wire + raw) / 2 + sign * threshold
        accept_wire = abs(sensor - wire) <= threshold
        accept_raw = abs(sensor - raw) <= threshold
        require(accept_wire == (sign < 0) and accept_wire != accept_raw, 'DIFF-02A')
        print('DIFF-02A', sensor, 'wire', accept_wire, 'pre-wire', accept_raw)


if __name__ == '__main__':
    main()
