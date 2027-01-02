#!/usr/bin/env python3
# Written by Gemini (Google) for SKN-DIVERSITY-007 from specification text alone.
# Standard library only; requires Python 3.9+.

import array
from decimal import Decimal
import gzip
import math
import re
import sys

HEADER = (
    "borders,condition,arm,seed,finds,expected,unique,sent,lost,"
    "heard,learned,numbers,touched,path,walk"
)

PLACES = {
    ("hidden", "0"): 0,
    ("hidden", "30"): 1,
    ("hidden", "burst30"): 2,
    ("hidden", "60"): 3,
    ("hidden", "90"): 4,
    ("hidden", "100"): 5,
    ("guess", "30"): 6,
    ("guess", "100"): 7,
    ("single", "0"): 8,
    ("single", "30"): 9,
    ("single", "100"): 10,
    ("blobs", "30"): 11,
    ("blobs", "100"): 12,
}

# arm -> (arm_idx, expected_numbers, kind, u)
# kind: 0 = blind, 1 = own, 2 = shared
ARMS = {
    "blind": (0, 0, 0, 0),
    "own-plain": (1, 8, 1, 2),
    "own-plain-2": (2, 8, 1, 2),
    "own-near": (3, 512, 1, 2),
    "own-fixed": (4, 32, 1, 2),
    "own-learned": (5, 528, 1, 96),
    "own-told": (6, 32, 1, 2),
    "own-near-16-2": (7, 512, 1, 2),
    "own-told-16": (8, 32, 1, 2),
    "all-one": (9, 8, 2, 2),
    "all-fixed": (10, 32, 2, 2),
    "all-learned": (11, 528, 2, 96),
    "all-near": (12, 512, 2, 2),
    "all-told": (13, 32, 2, 2),
    "all-near-8-3": (14, 512, 2, 2),
}

NUM_PLACES = 13
NUM_ARMS = 15
COMBOS_PER_SEED = NUM_PLACES * NUM_ARMS  # 195
UINT64_LIMIT = 1 << 64
MAX_TOUCHED = 1_700_000
DENSE_COUNT_LIMIT = 100_000

DEC_002 = Decimal("0.02")
DEC_055 = Decimal("0.55")
DEC_TOL = Decimal("0.000001")

# Rule 4m condition-100 paired arms: arm_idx -> pair_id
M_PAIR_BY_ARM = {
    ARMS["own-plain"][0]: 0,
    ARMS["all-one"][0]: 0,
    ARMS["own-fixed"][0]: 1,
    ARMS["all-fixed"][0]: 1,
    ARMS["own-learned"][0]: 2,
    ARMS["all-learned"][0]: 2,
    ARMS["own-near-16-2"][0]: 3,
    ARMS["all-near"][0]: 3,
    ARMS["own-near"][0]: 4,
    ARMS["all-near-8-3"][0]: 4,
    ARMS["own-told-16"][0]: 5,
    ARMS["all-told"][0]: 5,
}

# Rule 4n borders for blind in condition 30
BLIND30_BORDERS = frozenset(("hidden", "guess", "blobs"))

# Section 5 comparisons: (name, place_a, arm_a, place_b, arm_b, pred_kind, bound)
COMPARISONS = (
    ("P1", ("hidden", "30"), "all-near", ("hidden", "30"), "own-near", "above", 0.0),
    ("P2", ("hidden", "30"), "all-learned", ("hidden", "30"), "own-near", "above", 0.0),
    ("K1", ("hidden", "30"), "all-told", ("hidden", "30"), "own-near", "above", 5.0),
    ("K2", ("single", "0"), "all-one", ("single", "0"), "own-near", "above", 0.0),
    ("S1", ("hidden", "30"), "own-near", ("hidden", "100"), "own-near", "above", 5.0),
    ("S2", ("hidden", "30"), "own-near", ("hidden", "30"), "blind", "above", 5.0),
    ("S3", ("hidden", "30"), "all-one", ("hidden", "30"), "own-near", "below", 0.0),
    ("S4", ("hidden", "30"), "all-fixed", ("hidden", "30"), "own-near", "below", 0.0),
    ("S5", ("guess", "30"), "all-fixed", ("guess", "30"), "own-near", "above", 0.0),
    ("S6", ("hidden", "30"), "all-learned", ("hidden", "30"), "all-fixed", "above", 0.0),
    ("S7", ("hidden", "30"), "all-learned", ("hidden", "30"), "own-learned", "above", 0.0),
    ("S8", ("hidden", "0"), "all-near", ("hidden", "0"), "own-near", "above", 0.0),
    ("S9", ("hidden", "0"), "all-learned", ("hidden", "0"), "own-near", "above", 0.0),
    ("S10", ("hidden", "60"), "all-near", ("hidden", "60"), "own-near", "above", 0.0),
    ("S11", ("hidden", "60"), "all-learned", ("hidden", "60"), "own-near", "above", 0.0),
    ("S12", ("hidden", "90"), "all-near", ("hidden", "90"), "own-near", "below", 5.0),
    ("S13", ("hidden", "90"), "all-learned", ("hidden", "90"), "own-near", "below", 5.0),
    ("S14", ("hidden", "burst30"), "all-near", ("hidden", "burst30"), "own-near", "above", 0.0),
    ("S15", ("hidden", "burst30"), "all-learned", ("hidden", "burst30"), "own-near", "above", 0.0),
    ("S16", ("blobs", "30"), "all-near", ("blobs", "30"), "own-near", "above", 0.0),
    ("S17", ("blobs", "30"), "all-learned", ("blobs", "30"), "own-near", "above", 0.0),
    ("S18", ("hidden", "30"), "own-plain", ("hidden", "30"), "own-near", "within", 3.0),
    ("S19", ("hidden", "30"), "own-plain", ("hidden", "30"), "own-plain-2", "above", 2.0),
    ("S20", ("hidden", "30"), "all-near", ("hidden", "30"), "own-near-16-2", "above", 0.0),
    ("S21", ("hidden", "30"), "all-near-8-3", ("hidden", "30"), "own-near", "above", 0.0),
    ("S22", ("hidden", "30"), "all-told", ("hidden", "30"), "own-told-16", "above", 5.0),
)

COMPARISONS_IDX = tuple(
    (
        name,
        (PLACES[place_a], ARMS[arm_a][0]),
        (PLACES[place_b], ARMS[arm_b][0]),
        pred_kind,
        bound,
    )
    for name, place_a, arm_a, place_b, arm_b, pred_kind, bound in COMPARISONS
)

NEEDED_SERIES = frozenset(
    key for _, key_a, key_b, _, _ in COMPARISONS_IDX for key in (key_a, key_b)
)

RE_EXPECTED = re.compile(r"^[0-9]+(?:\.[0-9]+)?\Z")


def _is_whole(s: str) -> bool:
    return s.isascii() and s.isdigit() and (len(s) == 1 or s[0] != "0")


def _norm_expected(s: str) -> str:
    if "." in s:
        ip, fp = s.split(".")
        ip = ip.lstrip("0") or "0"
        fp = fp.rstrip("0")
        return f"{ip}.{fp}" if fp else ip
    return s.lstrip("0") or "0"


def _expected_in_range(expected_s: str, unique: int) -> bool:
    lo = 0.02 * unique - 1e-6
    hi = 0.55 * unique + 1e-6
    exp_f = float(expected_s)
    if exp_f < lo - 1e-9 or exp_f > hi + 1e-9:
        return False
    if lo + 1e-9 < exp_f < hi - 1e-9:
        return True
    # Exact decimal check near either boundary to avoid IEEE-754 rounding error.
    u_dec = Decimal(unique)
    lo_d = u_dec * DEC_002 - DEC_TOL
    hi_d = u_dec * DEC_055 + DEC_TOL
    exp_d = Decimal(expected_s)
    return lo_d <= exp_d <= hi_d


def _open_study_file(path: str):
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", newline=None)
    return open(path, "rt", encoding="utf-8", newline=None)


def _load_and_validate(first: int, count: int, file_paths: list):
    use_dense = count <= DENSE_COUNT_LIMIT
    if use_dense:
        seen_bits = bytearray((COMBOS_PER_SEED * count + 7) >> 3)
        seen_set = None
        finds_store = {key: array.array("H", [0]) * count for key in NEEDED_SERIES}
    else:
        seen_bits = None
        seen_set = set()
        finds_store = {key: {} for key in NEEDED_SERIES}

    m_pending = {}
    n_pending = {}
    o_pending = {}

    row_count = 0
    total_required = COMBOS_PER_SEED * count

    places_get = PLACES.get
    arms_get = ARMS.get
    m_pair_get = M_PAIR_BY_ARM.get
    finds_get = finds_store.get
    expected_match = RE_EXPECTED.match
    is_whole = _is_whole

    for path in file_paths:
        with _open_study_file(path) as fh:
            header_line = fh.readline()
            if not header_line:
                return None
            if header_line.endswith("\n"):
                header_line = header_line[:-1]
            if header_line != HEADER:
                return None

            for raw_line in fh:
                line = raw_line[:-1] if raw_line.endswith("\n") else raw_line
                parts = line.split(",")
                if len(parts) != 15:
                    return None

                (
                    borders,
                    cond,
                    arm,
                    seed_s,
                    finds_s,
                    expected_s,
                    unique_s,
                    sent_s,
                    lost_s,
                    heard_s,
                    learned_s,
                    numbers_s,
                    touched_s,
                    path_s,
                    walk_s,
                ) = parts

                # 4c: valid place and arm
                place_idx = places_get((borders, cond))
                if place_idx is None:
                    return None
                arm_info = arms_get(arm)
                if arm_info is None:
                    return None
                arm_idx, expected_numbers, kind, u_coeff = arm_info

                # 4b: strict formatting of whole numbers and expected
                if not (
                    is_whole(seed_s)
                    and is_whole(finds_s)
                    and is_whole(unique_s)
                    and is_whole(sent_s)
                    and is_whole(lost_s)
                    and is_whole(heard_s)
                    and is_whole(learned_s)
                    and is_whole(numbers_s)
                    and is_whole(touched_s)
                    and is_whole(path_s)
                    and is_whole(walk_s)
                    and expected_match(expected_s) is not None
                ):
                    return None

                seed = int(seed_s)
                seed_idx = seed - first
                if seed_idx < 0 or seed_idx >= count:
                    return None

                # 4c: uniqueness of (place, arm, seed)
                slot = seed_idx * COMBOS_PER_SEED + place_idx * NUM_ARMS + arm_idx
                if use_dense:
                    byte_idx = slot >> 3
                    mask = 1 << (slot & 7)
                    if seen_bits[byte_idx] & mask:
                        return None
                    seen_bits[byte_idx] |= mask
                else:
                    if slot in seen_set:
                        return None
                    seen_set.add(slot)
                row_count += 1

                finds = int(finds_s)
                unique = int(unique_s)
                sent = int(sent_s)
                lost = int(lost_s)
                heard = int(heard_s)
                learned = int(learned_s)
                numbers = int(numbers_s)
                touched = int(touched_s)
                path_val = int(path_s)
                walk_val = int(walk_s)

                # 4d
                if not (finds <= unique <= sent <= 1280 and lost <= sent):
                    return None

                # 4e
                if heard > 7 * (sent - lost):
                    return None

                # 4f
                if not _expected_in_range(expected_s, unique):
                    return None

                # 4g
                if path_val >= UINT64_LIMIT or walk_val >= UINT64_LIMIT:
                    return None

                # 4h
                if kind == 0:
                    if learned != 0:
                        return None
                elif kind == 1:
                    if learned != sent:
                        return None
                else:
                    if learned != sent + heard:
                        return None

                # 4i
                if numbers != expected_numbers:
                    return None

                # 4j
                if kind == 0:
                    if touched != 0:
                        return None
                else:
                    min_touched = numbers * 1280 + u_coeff * learned
                    if touched < min_touched or touched > MAX_TOUCHED:
                        return None

                # 4k
                if cond == "100":
                    if lost != sent or heard != 0:
                        return None

                # 4l
                if cond == "0":
                    if lost != 0 or sent + heard != 8 * unique:
                        return None

                # 4m: condition 100 paired arms across all borders
                if cond == "100":
                    pair_id = m_pair_get(arm_idx)
                    if pair_id is not None:
                        sig = (
                            finds,
                            _norm_expected(expected_s),
                            unique,
                            sent,
                            lost,
                            heard,
                            learned,
                            touched,
                            path_val,
                            walk_val,
                        )
                        key = (place_idx, pair_id, seed_idx)
                        prev = m_pending.pop(key, None)
                        if prev is None:
                            m_pending[key] = sig
                        elif prev != sig:
                            return None

                # 4n: blind in condition 30 across hidden, guess, blobs
                if cond == "30" and kind == 0 and borders in BLIND30_BORDERS:
                    sig = (unique, sent, lost, heard, learned, walk_val)
                    entry = n_pending.get(seed_idx)
                    if entry is None:
                        n_pending[seed_idx] = (sig, 2)
                    else:
                        prev_sig, rem = entry
                        if prev_sig != sig:
                            return None
                        if rem == 1:
                            del n_pending[seed_idx]
                        else:
                            n_pending[seed_idx] = (prev_sig, rem - 1)

                # 4o: single border all-one vs all-told across all conditions
                if borders == "single" and (arm == "all-one" or arm == "all-told"):
                    norm_touched = touched if arm == "all-one" else touched - 30720
                    sig = (
                        finds,
                        _norm_expected(expected_s),
                        unique,
                        sent,
                        lost,
                        heard,
                        learned,
                        norm_touched,
                        path_val,
                        walk_val,
                    )
                    key = (place_idx, seed_idx)
                    prev = o_pending.pop(key, None)
                    if prev is None:
                        o_pending[key] = sig
                    elif prev != sig:
                        return None

                # Store finds only for the 33 (place, arm) series used in Section 5.
                series = finds_get((place_idx, arm_idx))
                if series is not None:
                    series[seed_idx] = finds

    # 4c: completeness (and invariant check that all cross-row pairs resolved)
    if row_count != total_required or m_pending or n_pending or o_pending:
        return None

    return finds_store


def _compute_comparison(finds_a, finds_b, n: int):
    s1 = 0
    s2 = 0
    for i in range(n):
        d = finds_a[i] - finds_b[i]
        s1 += d
        s2 += d * d
    mean = s1 / n
    var_num = n * s2 - s1 * s1
    s = math.sqrt(var_num / (n * (n - 1)))
    hw = 3.15 * s / math.sqrt(n)
    return mean, mean - hw, mean + hw


def _evaluate_outcome(low: float, high: float, pred_kind: str, bound: float) -> str:
    if pred_kind == "above":
        if low > bound:
            return "SUPPORTED"
        if high < bound:
            return "REFUTED"
        return "UNRESOLVED"
    if pred_kind == "below":
        if high < bound:
            return "SUPPORTED"
        if low > bound:
            return "REFUTED"
        return "UNRESOLVED"
    # "within": within `bound` of 0
    if low > -bound and high < bound:
        return "SUPPORTED"
    if low > bound or high < -bound:
        return "REFUTED"
    return "UNRESOLVED"


def _decide_answer(results: dict) -> str:
    if results["K1"][3] != "SUPPORTED" or results["K2"][3] != "SUPPORTED":
        return "NO_VERDICT"
    _, p1_low, p1_high, _ = results["P1"]
    _, p2_low, p2_high, _ = results["P2"]
    if p1_low > 5.0 or p2_low > 5.0:
        return "YES_USEFUL"
    if (p1_low > 0.0 or p2_low > 0.0) and (p1_high < 5.0 and p2_high < 5.0):
        return "YES_SMALL"
    if p1_low > 0.0 or p2_low > 0.0:
        return "YES_OPEN"
    if p1_high < 0.0 and p2_high < 0.0:
        return "NO_BOTH_BELOW"
    if p1_high < 5.0 and p2_high < 5.0:
        return "NO_USEFUL"
    return "NOT_SETTLED"


def main(argv: list) -> int:
    try:
        if len(argv) < 4:
            print("ANSWER INVALID")
            return 0

        first = int(argv[1])
        count = int(argv[2])
        if first < 0 or count < 2:
            print("ANSWER INVALID")
            return 0

        file_paths = argv[3:]
        finds_store = _load_and_validate(first, count, file_paths)
        if finds_store is None:
            print("ANSWER INVALID")
            return 0

        results = {}
        ordered_lines = []
        for name, key_a, key_b, pred_kind, bound in COMPARISONS_IDX:
            mean, low, high = _compute_comparison(
                finds_store[key_a], finds_store[key_b], count
            )
            outcome = _evaluate_outcome(low, high, pred_kind, bound)
            results[name] = (mean, low, high, outcome)
            ordered_lines.append(
                f"{name} {mean:+.6f} {low:+.6f} {high:+.6f} {outcome}"
            )

        code = _decide_answer(results)
        print(f"ANSWER {code}")
        for out_line in ordered_lines:
            print(out_line)
        return 0
    except Exception:
        print("ANSWER INVALID")
        return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
