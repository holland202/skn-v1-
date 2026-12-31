"""The public random number of the final run: is this really round R of drand quicknet? Written from the drand scheme bls-unchained-g1-rfc9380.
Pure arithmetic, no network. Needs py_ecc for the pairing (Ethereum Foundation, tested with 8.0.0).

    python3 beacon.py ROUND SIGNATURE        prints the randomness, or stops

What is pinned here: the chain's public key. That it belongs to the chain is checked below: the chain's name is the SHA-256 of its period, start, key and first seed."""
import functools
import hashlib
import struct
import sys

CHAIN = "52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971"
KEY = ("83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d1064510d1fec758c921cc22b0e17e63aaf4bcb"
       "5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a")
FIRST_SEED, PERIOD, START = "f477d5c89f21a17c863a7f937c6a6d15859414d2be09cd448d4279af331c5d3e", 3, 1692803367
DST = b"BLS_SIG_BLS12381G1_XMD:SHA-256_SSWU_RO_NUL_"


def chain_name():
    return hashlib.sha256(struct.pack(">I", PERIOD) + struct.pack(">q", START) + bytes.fromhex(KEY) + bytes.fromhex(FIRST_SEED) + b"quicknet").hexdigest()


def round_after(lock_time, wait=1800):
    """The first round that is published more than `wait` seconds after the lock (UTC seconds). Round 1 came out at START."""
    if type(lock_time) is not int or lock_time <= START: raise ValueError("LOCK_TIME")
    return (lock_time + wait - START) // PERIOD + 2


def published(number): return START + (number - 1) * PERIOD


@functools.lru_cache(maxsize=8, typed=True)
def randomness(number, signature):
    """The randomness of this round if the signature is the chain's own signature of this round. ValueError otherwise."""
    from py_ecc.bls.hash_to_curve import hash_to_G1
    from py_ecc.bls.point_compression import decompress_G1, decompress_G2
    from py_ecc.optimized_bls12_381 import G2, curve_order, is_inf, multiply, neg, pairing, FQ12, final_exponentiate
    if chain_name() != CHAIN: raise ValueError("BEACON_KEY: the pinned key is not the key of this chain")
    if type(number) is not int or number < 1 or type(signature) is not str or len(signature) != 96 or signature != signature.lower(): raise ValueError("BEACON_FORM")
    raw = bytes.fromhex(signature); key = bytes.fromhex(KEY)
    sig = decompress_G1(int.from_bytes(raw, "big")); public = decompress_G2((int.from_bytes(key[:48], "big"), int.from_bytes(key[48:], "big")))
    if is_inf(sig) or not is_inf(multiply(sig, curve_order)): raise ValueError("BEACON_POINT")
    message = hashlib.sha256(struct.pack(">Q", number)).digest(); point = hash_to_G1(message, DST, hashlib.sha256)
    if final_exponentiate(pairing(G2, sig, final_exponentiate=False) * pairing(public, neg(point), final_exponentiate=False)) != FQ12.one(): raise ValueError("BEACON_SIGNATURE: not the chain's signature of this round")
    return hashlib.sha256(raw).hexdigest()


if __name__ == "__main__": print(randomness(int(sys.argv[1]), sys.argv[2]))
