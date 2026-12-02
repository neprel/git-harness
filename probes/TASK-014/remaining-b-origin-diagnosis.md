# Source-only B post-registration origin reproduction

Real Core reproduction fails identically with no Pi/Node/SDK/model execution:

```sh
uv run --locked pytest -q --no-cov ../probes/TASK-014/test_remaining_b_source.py -k distinct_cwd
```

remaining-b-origin-repro.log: one control passes, registered-turn case fails
exit6 with the same origin conflict. Core checkpoint/restore/reuse and B
registration are real. SDK replies/transcript records are synthetic; Python
writer lifetime is owned and ended normally. Stored A context/backend and B
import prefix/receipt are preserved. The test expects successful post-turn sync
and currently remains intentionally red pending a confirmed product correction.

`history._Synchronization.native` builds a former A fallback with target cwd
selected when current B registration no longer retains A. It then attaches A's
opaque checkpoint context (cwd work). Pi `storage.ended` calls strict decode,
which correctly rejects this mismatched reconstructed locator. A is positively
ended, B is still independently checked through fresh SDK current-state replies.

Approved FEATURE-005 R4 permits former reads from verified captured context,
requires preserving opaque context and checking every retained writer; R5
requires checkpointing after resumed turns; R7 keeps native context parsing
inside each owning adapter. Existing common `read` explicitly permits adapter
ReadHistoryResult/MissingHistory to return the captured canonical directory for
former checkpoint-context reads (captured_directory). Common does not parse it.
No common interface/schema change is necessary or proposed.

Minimum candidate for original-reviewer assessment: in Pi read_history only,
resolve the ownerless, unbound former-read locator from its captured context's
canonical cwd, validate the complete unchanged context with strict decode, then
perform existing ended/cursor/prefix/absence checks. Keep strict decode unchanged
for live/owned/enrolled reads, probe/send/start/write; never repair stored context
or substitute guessed paths. Preserve no-context/invalid-context errors and both
known-writer checks. This candidate is not implemented or accepted yet.
