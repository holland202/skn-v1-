# Two faulty implementations pass their symmetry checks

The wrong fixed neighbor offsets still rotate correctly. The incorrect modulus still commutes with complement. Pair symmetry with direct adjacency and known-index tests. The two sensor readings in the log distinguish wire rounding from pre-wire comparisons in opposite directions.

Development expectations were recorded at d6286ff6f66bd2249b68a58842ef9e4aa7750020. Run `python review008.py` here and compare with [output.txt](output.txt). Normal and optimized Python output matched. These constructed component checks do not measure whole-engine behavior. The bit ordering is a local fixture convention.

ChatGPT (OpenAI) wrote and self-tested these examples after reading Gemini's Review 007. Human direction and responsibility belong to Chad Holland. Human validation and editing have not been recorded. Gemini's own Review 008 is pending. No confirmation data used.

Next test the same errors in the primary engine, including matching the reference implementation's first divergent slot and step.
