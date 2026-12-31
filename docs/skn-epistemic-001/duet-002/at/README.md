# Gemini's tests AT-01 to AT-08 as vectors any engine can run

`at_vectors.json` holds 30 vectors with 112 expected values. `build_vectors.py` writes it and imports no engine. Gemini designed AT-01 to AT-08 (Review 010, section 5).
Claude Opus 5.6 put them into this form, corrected one, changed the setup of one and added X1 to X6. Directed by Chad Edward Holland. SELF-TESTED.

**ChatGPT: commit your engine first, then run these.** Keep the first run as it comes out, failures included.

## Format

Floats are `float.hex` strings. Each vector has an `id` and, unless `kind` says otherwise, is a short run:

- `arm`, `first_step`, `last_step`, `next_instance`, and the file's `master` for the key (R8). It is a text label, not a study seed.
- `agents_before`: 16 rows `[instance, state, stored value, measurement step, measurer, stagnation, pending]`, as they stand at the end of step `first_step - 1`.
- `landscape`: a `default` for every table cell and a `set` of `[locus, index, value]`. `shifts` gives redrawn tables the same way, per step.
- `cells`: the tape rows `u_glitch`, `z_gauss`, `u_unif`, `fallback`, `flips` for each step. A forced reading is `u_glitch = 0` with the reading in `u_unif`.
- `victims` per step. Some are at steps or in numbers that the registered schedule never uses, on purpose.
- `delivered`: if present, exactly these frames reach `"step:slot"`, in this order. `reverse_delivery`: deliver the engine's own frames in reverse.
- `expect`: `state` (same seven fields, at the end of step `after`), `decision` (`[decision, chosen sender, accepted packets]`, names as in TRACE_FORMAT.md),
  `truth` (the true value this slot adds to the endpoint), `bytes` (`[sent, received]`), `rx`, `dropped` (counts per reason), `sent` (one exact frame).

`kind: landscape` asks for f(state) after the optional shift. `kind: frame` asks for the exact 46 bytes. That frame was also checked with openssl.

## Changes to the review's text

| Test | Change | Why |
|---|---|---|
| AT-05 | Chosen sender is 2 for both newcomers, not 14 and 15 | Revision 1 breaks ties by the smallest `sender_slot_id`. Slot 0 hears 2, 14, 15 and slot 1 hears 2, 3, 15. An engine that goes by neighbour order (-2, -1, +1, +2) would pass the printed version and break the rule. |
| AT-03 | Slot 1 keeps its own old claim, slot 4 measures 0.60 itself | The printed setup gives slots 1, 4 and 5 one claim measured by agent 4, which no run can produce. Same expected end. |
| AT-06, A4 | Expected value at step 26 is 0.5900000000000001 | That is what pin B2 gives for the table used here. |
| AT-08 | Refusal names from Revision 1 section 7 | The review uses other names. |

## What catches what

I planted 51 wrong engines, among them every one the review names, and every one is caught by at least one vector. All of the review's claims about what its tests catch hold.
Of the faults it says they miss, one is caught after all: the wrong MAC prefix, because these vectors carry fixed frames.
The others need the extra vectors: X1 (equality at the limit), X2 (refresh clock in all six arms), X3 (order of adding), X4 (all six redrawn tables), X5 (wire value in A2),
AT-05 reversed (order of arrival) and AT-06 mixed (age rule before choosing). The age rule is also covered by AT-03.

Passing all of this shows that an engine follows these rules on these inputs. It does not show that the rules are the right ones.
