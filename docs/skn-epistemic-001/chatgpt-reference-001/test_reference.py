"""Self-tests by the reference author; these do not constitute independent validation."""
import gzip
import hashlib
import math
from pathlib import Path
import unittest
from skn_ref_pure import (Agent, Packet, THETA, decode, encode, fitness, key_for,
                         neighbors, parse_tape, run, select)


class ReferenceTests(unittest.TestCase):
    def test_basis_impulses_and_order(self):
        # All 400 known inputs catch wrong wrapping; ordered table index catches bit swapping.
        for locus in range(20):
            phi = {l: (0.0,) * 128 for l in range(20)}
            phi[locus] = tuple(v / 128 for v in range(128))
            for bit in range(20):
                j = (bit - locus) % 20
                expectation = (2 ** j / 128 / 20) if j <= 6 else 0.0
                self.assertEqual(fitness(phi, 1 << bit), expectation)

    def test_edges(self):
        n = [neighbors(i) for i in range(16)]
        self.assertEqual(n[0], {14, 15, 1, 2})
        for i in range(16):
            self.assertEqual(n[i], {(i - 2) % 16, (i - 1) % 16, (i + 1) % 16, (i + 2) % 16})
            self.assertTrue(all(i in n[j] for j in n[i]))

    def test_wire_and_duplicate(self):
        key = key_for(0)
        a = Agent(15, 32, .7, 19, 15)
        frame = encode(a, 20, 15, key)
        self.assertEqual(len(frame), 46)
        seen = set()
        packet, status = decode(frame, 20, 0, key, seen)
        self.assertEqual((packet.sender, packet.x, status), (15, 32, "VALID"))
        self.assertNotEqual(packet.value, a.value)
        self.assertEqual(decode(frame, 20, 0, key, seen)[1], "REPLAY_DUPLICATE_SENDER")
        self.assertEqual(decode(frame, 21, 0, key, set())[1], "REPLAY_STEP_MISMATCH")
        self.assertEqual(decode(frame, 20, 6, key, set())[1], "INVALID_NEIGHBOR_SENDER")
        self.assertEqual(decode(frame[:-1], 20, 0, key, set())[1], "INVALID_LENGTH")

    def test_auth_forgery(self):
        key = key_for(0)
        wrong = key_for(1)
        for x in range(50):
            a = Agent(1, x, .9999, 19, 1)
            genuine = encode(a, 20, 1, key)
            altered = bytes([genuine[0] ^ 1]) + genuine[1:]
            for frame in (altered, encode(a, 20, 1, wrong)):
                seen = set()
                self.assertEqual(decode(frame, 20, 0, key, seen), (None, "HMAC_INVALID"))
                self.assertFalse(seen)

    def test_tie_order(self):
        packets = [Packet(0, .75, 19, i, i) for i in (15, 2)]
        self.assertEqual(select(packets).sender, 2)
        self.assertEqual(select(list(reversed(packets))).sender, 2)

    def test_float32_residual_both_polarities(self):
        key = key_for(0)
        claim = .7
        packet, _ = decode(encode(Agent(1, 0, claim, 19, 1), 20, 1, key), 20, 0, key, set())
        for value, expected in ((packet.value - THETA + 6e-9, True),
                                (packet.value + THETA + 6e-9, False)):
            self.assertEqual(abs(value - packet.value) <= THETA, expected)
            self.assertNotEqual(abs(value - claim) <= THETA, expected)

    def test_reject_nondev_master(self):
        with self.assertRaisesRegex(ValueError, "DEV_ONLY"):
            parse_tape(b"seed 20\nmaster 20\n")

    def test_trace_fixture(self):
        root = Path(__file__).parent
        raw = gzip.decompress((root / "tapes/dev-seed-00.txt.gz").read_bytes())
        tape = parse_tape(raw)
        for arm in range(6):
            t1, row1 = run(tape, arm)
            t2, row2 = run(tape, arm)
            self.assertEqual((t1, row1), (t2, row2))
            self.assertEqual(row1["queries"], 3200)
            self.assertEqual(row1["trace_sha256"], hashlib.sha256(t1).hexdigest())
            lines = t1.decode().splitlines()
            self.assertEqual(sum(x.startswith("S ") for x in lines), 3200)
            self.assertEqual(sum(x.startswith("R ") for x in lines), 36)
            self.assertEqual(row1["tx_bytes"], row1["rx_bytes"])
            self.assertEqual(row1["tx_bytes"] % 46, 0)
            if arm == 0:
                self.assertEqual(row1["tx_bytes"], 0)
            else:
                expected = sum(len(neighbors(i).difference(v)) for v in tape.victims.values() for i in v)
                self.assertEqual(row1["tx_bytes"], expected * 46)


if __name__ == "__main__":
    unittest.main()
