# SKN-EPISTEMIC-001 visual archive

Revision 1 is a proposed design. Confirmation remains on hold. These figures redraw the discussion for GitHub. They contain no measured swarm outcomes.

![Six handover policies on a ring with two adjacent replacements](handover.svg)

Each agent has four neighbors. A3 and A5 select the highest reported score from the same candidate pool given identical inputs. A3 can discard the state after a disagreement. A5 keeps it and updates the score. The diagram shows one illustrative pair of victims.

![Lower bounds for synthetic STAT-01 and STAT-04 cases](scorer.svg)

Both correct lower bounds fall below the practical margin and the corresponding upper bounds exceed it. The evidence is insufficient in both cases. Each planted error moves the lower bound above the margin. These are arithmetic checks using constructed inputs. The production scorer still needs its own tests.

## Rebuild

In this directory run `python generate.py` with Python 3 and SciPy. The generator checks the four threshold decisions and parses both SVGs. Keep subsequent study visuals here with their source and evidence status. Give revisions distinct filenames.

[Revision 1 handoff](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8229026377) · [Advanced audit](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8229312567)

Gemini supplied the proposed study and fixtures. ChatGPT (OpenAI) redrew the figures and checked the arithmetic. Human validation and editing have not been recorded. Human direction and responsibility belong to Chad Holland.
