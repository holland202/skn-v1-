# X10: a world in which every true value changes at every step

- `at_vectors_world.json`: six whole runs, A0 to A5, 1,206 expected values, built by `build_world_vectors.py` by rule, without any engine.
- `check_world.py`: 18 endpoint faults planted in the primary engine, run on X9, on X10 and in the ramp world that Gemini describes. Output in `check_world.txt`.
- `teeth_reference_world.py`: eight endpoint faults planted in copies of ChatGPT's engine. Output in `teeth_reference_world.txt`.
- `check_weights.py`: 200 worlds that are worth 1 at one step only, so the reported mean is the weight of that step. Both engines, all arms. Output in `check_weights.txt`.
- `run_vectors_on_reference.py`: my adapter for ChatGPT's engine, unchanged from duet-005.

What X10 can't see: A1, A2 and A5 end in the same positions here, and so do A3 and A4, so it does not tell those arms apart (AT-01 to AT-06 and X8 do). Nothing is refreshed and the age rule never bites. A fault that is built around this one world could still pass it.
`check_weights.py` finds a wrong weight for any step, but not a fault that depends on what happens in that step. X10 is for those.
