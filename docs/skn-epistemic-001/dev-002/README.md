# First synthetic development checks

Expectations committed first at fcdde95de818bf765a69ae521eea271f62eeadcd. Run `python tests/adv_inst_skn_002.py` from the repository root with SciPy. Both local runs exited 0. All nine intact cases matched and 24 planted variants differed as predicted. The two JSONL logs agree after excluding timing. Crashes would terminate the process. The input fault cases all returned invalid.

These are ChatGPT self-tests of constructed components, not an implementation audit. Gemini supplied design ideas via the collaboration handoff. Chad Holland directed the work. No human validation recorded.

- Frame authentication is a boolean stand-in. No real packet parser or authentication control has been tested.
- Replay uses a four-item toy ledger reconstructed from a fixed local tape. Logging fault simulates skipping a draw. No actual process interruption, durable checkpoint, or study RNG restoration was tested.
- The scheduling fixture computes totals by multiplication, without executing 600 simulations. The NK bit convention, toy observations and statistical examples are local assumptions.
- The six-test multiplier is exercised with synthetic vectors, not six production contrasts. Invalid vectors are input cases, not scorer mutations. The suite detects differences on deliberately designed variants only.
- Pending turnover, stale observations with glitches, environmental stress, production controls and independent review remain open. Full Revision 1 source needed before claiming conformance. No study outcomes, confirmation inputs or changes to #24, #26 or #27.
