"""Two more vectors, X7: the age limit exactly at 15 and at 16. at_vectors.json had ages 10 and 20 only, so a limit of 16 to 19 would have passed it.

    python build_extra_vectors.py PATH/build_vectors.py at_vectors_extra.json
"""
import json, sys
text = open(sys.argv[1]).read()
exec(text[:text.index("V = []\n")])                       # the helpers of build_vectors.py, without its vectors
V = [case("X7-age-15-is-fresh", "A2", 20, 20, {2: agent(2, 40, 0.80, 5, stag=14), 1: agent(1, 41, 0.60, 18)}, {20: [0]},
          [decision(20, 0, "ADOPT", 2, 4), state(20, 0, 16, 40, f32(0.80), 5, 2, 1)], read={20: {0: 0.40}}),
     case("X7-age-16-is-old", "A2", 20, 20, {2: agent(2, 40, 0.80, 4, stag=15), 1: agent(1, 41, 0.60, 18)}, {20: [0]},
          [decision(20, 0, "ADOPT", 1, 4), state(20, 0, 16, 41, f32(0.60), 18, 1, 1)], read={20: {0: 0.40}})]
json.dump(dict(format="skn-epistemic-001 vectors 1", master=str(MASTER), theta_res=hx(THETA), vectors=V), open(sys.argv[2], "w"), separators=(",", ":"))
print(len(V), "vectors")
