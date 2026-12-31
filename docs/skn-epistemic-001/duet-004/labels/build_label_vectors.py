"""X8: one vector per refusal reason of rule R4, and six frames with two faults each, which show the order of the checks.

    python build_label_vectors.py PATH/build_vectors.py at_vectors_labels.json
Expected values are typed from AMENDMENT-DRAFT-2.md. No engine is imported.
"""
import json, sys
text = open(sys.argv[1]).read()
exec(text[:text.index("V = []\n")])                       # the helpers of build_vectors.py, without its vectors
raw = lambda x=17, f=0.95, tm=18, ts=20, o=1, s=1: frame(x, f, tm, ts, o, s)
nan = float("nan")
wrong = lambda b: b[:45] + bytes([b[45] ^ 1])
good = raw(16, 0.60, 18, 20, 2, 2)
ONE = [("FRAME_LENGTH", raw()[:45]), ("HMAC_INVALID", wrong(raw())), ("REPLAY_STEP_MISMATCH", raw(ts=19)), ("INVALID_NEIGHBOR_SENDER", raw(s=5)),
       ("REPLAY_DUPLICATE_SENDER", raw(o=2, s=2)), ("STATE_BITS_INVALID", raw(x=1 << 20)), ("VALUE_INVALID", raw(f=nan)), ("VALUE_INVALID", raw(f=1.5)),
       ("VALUE_INVALID", raw(f=-0.25)), ("MEASUREMENT_STEP_INVALID", raw(tm=20)), ("MEASUREMENT_STEP_INVALID", raw(tm=0)), ("MEASURER_INVALID", raw(o=255))]
TWO = [("FRAME_LENGTH", wrong(raw())[1:], "short and wrong MAC"), ("HMAC_INVALID", wrong(raw(ts=19)), "wrong MAC and old step"),
       ("REPLAY_STEP_MISMATCH", raw(ts=19, s=5), "old step and stranger"), ("INVALID_NEIGHBOR_SENDER", raw(s=5, x=1 << 20), "stranger and bad state"),
       ("REPLAY_DUPLICATE_SENDER", raw(s=2, x=1 << 20), "duplicate and bad state"), ("STATE_BITS_INVALID", raw(x=1 << 20, f=nan), "bad state and no number"),
       ("VALUE_INVALID", raw(f=nan, tm=20), "no number and measured now"), ("MEASUREMENT_STEP_INVALID", raw(tm=20, o=255), "measured now and bad measurer")]
V = []
for n, (why, bad, *what) in enumerate(ONE + TWO, 1):
    size = 46 + len(bad)
    V.append(case(f"X8-{n:02}-{why}" + ("-first" if what else ""), "A1", 20, 20, {}, {20: [0]},
                  [decision(20, 0, "ADOPT", 2, 1), state(20, 0, 16, 16, f32(0.60), 18, 2, 1), dropped(**{why: 1}), dict(kind="rx", value=size)],
                  frames={"20:0": [good, bad]}, read={20: {0: 0.40}}, note="; ".join(what)))
# a refused frame must not use up its sender: the genuine frame comes second
V.append(case("X8-21-refused-frames-do-not-block", "A1", 20, 20, {}, {20: [0]},
              [decision(20, 0, "ADOPT", 2, 1), state(20, 0, 16, 16, f32(0.60), 18, 2, 1),
               dropped(STATE_BITS_INVALID=1, VALUE_INVALID=1, MEASUREMENT_STEP_INVALID=1, MEASURER_INVALID=1), dict(kind="rx", value=230)],
              frames={"20:0": [raw(x=1 << 20, s=2), raw(f=nan, s=2), raw(tm=20, s=2), raw(o=255, s=2), good]}, read={20: {0: 0.40}}))
json.dump(dict(format="skn-epistemic-001 vectors 1", master=str(MASTER), theta_res=hx(THETA), vectors=V), open(sys.argv[2], "w"), separators=(",", ":"))
print(len(V), "vectors,", sum(len(v["expect"]) for v in V), "expected values")
