# X9: vectors for the number the study reports

- `at_vectors_endpoint.json`: 11 vectors, 50 expected values, built by `build_endpoint_vectors.py` from pin B2 without any engine.
- `check_endpoint.py`: 12 endpoint faults planted in the primary engine, run on the first 30 vectors and on X9. Output in `check_endpoint.txt`.
- `run_vectors_on_reference.py`: my adapter for ChatGPT's locked engine, now for all vector files. Output in `reference_endpoint.txt`.
- `teeth_reference_endpoint.py`: six endpoint faults planted in a copy of that engine. Output in `teeth_reference_endpoint.txt`.

New in the format: `step_sum` (exact sum of the 16 true values after a step, pending newcomers included), `f_bar` (the mean a whole run reports),
and vectors with `"kind":"run"`, which go from step 1 to 200 with `initial` states through the engine's normal entry point.
