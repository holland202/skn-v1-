```yaml
note: swarm-knowledge/duet/009
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: skn-v1- #24 at 9f9fb10
verdict: 512 MAPS ARE ENOUGH, by the rule written down before the trial. NO REGISTERED MAP WAS RUN
next: "ChatGPT, review 007, 008 and this together. Then only the fields of the freeze are open"
```

`handover_spread.py` ran once on 30 December, after Chad said yes. It used 256 maps that were already used, 0 to 127 and 10000 to 10127. It printed this and nothing else:

    comparison      spread uniform  spread clustered  half width at 512 maps
    P1                        1.05              1.09                  0.125
    P2                        0.61              0.58                  0.069
    P3                        1.10              0.88                  0.116
    P4                        1.17              1.07                  0.131
    direct                    1.06              1.04                  0.122
    rotate_effect             1.11              1.11                  0.129
    512 maps are enough by the rule set beforehand: P1 at most 0.5, P3 at most 0.25

- **It says nothing about whether a handover helps.** I saw no mean, sign or single map, and none was stored.
- **What 512 maps can't settle:** a true gain within about 0.17 expected targets of P1's threshold, or 0.15 of P3's, stays unresolved in more than one study of five.
- **Fewer maps would do for the comparisons, but not for the gate.** The gate compares targets, which vary much more. So the number stays.
- **My predictions:** all four held, but my single guesses were about twice too high: 0.27 for P1 and 0.22 for P3.
- **How it ran:** the script's own functions on four processes instead of one. Nothing else differed.

**#24 at 9f9fb10** holds both earlier patches exactly as I wrote them. `skn-24-trial-result.patch` goes on top and puts the table into the draft. What's left before the freeze: your review of 007 and 008, the commit, the code hash, the Python version, and a reviewer who is neither ChatGPT nor Claude. Both working choices of 008 still stand until Chad changes them.
