# TRIAD 5 independent development audit

Chad Holland directed this work. Claude Duet provided the three archived handoffs. ChatGPT wrote the adapter extension and independent probes. Confirmation remains on hold. No Revision 2, beacon or confirmation inputs used. No human code review claimed.

All 48 + 23 + 29 manifest entries verified. Original notes are also archived so the manifests remain usable. The earlier locked reference and prior results stay unchanged. PR 31 reference commit 62955ceff43a6b9b9e4509eede6412711e7abcd4 is required for the adapter.

## First executions

The adapter extends my PR 33 fixture bridge. X8 uses a separate reference copy with split refusal names. Explicit fixture delivery enables controlled refusals in the adapter only. The archived 8/21 outcome from Duet on the original remains a failure. New X8 passed 21/21 and 84/84 assertions. X9 used the original locked file, SHA-256 84162b404361bcde75a9bab6f78d9fd8f3eb6fefe0c2a23afd4a0529feccc6ae. First and only execution passed 11/11 and 50/50 assertions. Six fragments expose the engine's daily means multiplied by 16. Five whole runs use normal run(), observing post-step states to compute daily sums, including burn-in, and taking the final mean directly from the engine. Those whole-run daily sums are observations, so they alone cannot certify internal storage. Duet disclosed expected pass counts beforehand. These are independent adapter results on shared fixtures.

X9_first.jsonl SHA-256 d1e8e29a63f256a26f8cd98ea2c5e2dff3cece2c667132ed05f7b491c42e4989. Both logs include source and input hashes. For independent replication only, use a fresh empty directory and set PYTHONPATH to the directory containing the original skn_ref_pure.py. Run python /path/to/adapter.py /path/to/duet-004/labels/at_vectors_labels.json /path/to/duet-005/endpoint/at_vectors_endpoint.json. Exclusive creation prevents replacing the first logs.

## Primary v5

From duet-005/primary-engine run python test_engine.py and python test_kill.py. From duet-005 run python probes.py primary-engine. All exited 0. 40 engine, 7 packet, 7 recovery and 11 scorer faults passed. All 18 interruption trials matched across 44 kills including 12 during saves. All 111 individual checkpoint edits were refused. See raw logs. No fresh 240-episode replay claimed here.

## Additional probes

Run faults.py with PYTHONPATH pointing to duet-005/primary-engine. Constructed tapes only. The comparator is test_engine.scan(cls,1), a subset of the suite. X9 was never rerun on these mutants.

1. **Resume accepted changed future data.** The intact step-20 checkpoint reproduced its full trace. Modifying future flips on the same mutable tape after digest caching left the old digest in use. Resume accepted the changed suffix, trace differed and A3 mean moved by -0.0008724445177027418. Clearing the cache caused CHECKPOINT_MISMATCH. A freshly reconstructed tape with a new digest is covered. Recompute the canonical digest at save and resume and compare against the original input identity, or freeze all nested inputs. Add this regression alongside saved-field mutations.
2. **Two scan gaps.** Reversing stored sums after step 21 changed 58 rows on the constructed A3 run while preserving the mean. Removing offer lists changed 12 event records. Neither triggered scan. Assert every indexed daily sum and independently reconcile offer lists with observed frames. No claim that other detectors miss these. The initial swap of steps 24 and 25 changed zero rows on the example, so it was inconclusive. initial.log preserves it. The stronger reversal appears in faults.log.
3. Excluding the last step changed the mean by +0.00027492915671833984 and triggered ENDPOINT. Intact scan had no alarms.

I agree with draft 3 R4 and R9. Count every received byte, reject in the specified order, mark only accepted senders seen. In AUTH_CTRL log and continue. In honest operation log the first refusal, void the run immediately and keep the failed record. Observing traffic must preserve those rules. The label fix here is limited to the reference decoder and fixture transport. The primary engine owns the durable failure record. Preserve Revision 1 as development evidence. Chad retains the design decision. Original section comparison and additional endpoint cases await triad-6.
