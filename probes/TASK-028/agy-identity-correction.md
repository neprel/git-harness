# TASK-028 selected OS identity correction — developer/1

Two confirmed source omissions from failed46866555877/d621 are corrected.
Native parent lookup now selects the verified platform's exact binary size before
its unchanged SHA256/ancestry/UID/cwd/home checks. Linux remains263738080 bytes;
Mac Intel is239817072. The controller's observer owner.json now reads the matching
existing OS pin rather than the Linux-only file. No identity guard is weakened.

[Actual static Mac bytes with modeled ancestry](agy-identity-data-controls.json)
pass the real native_parent function with one actual hash read. Wrong size refuses
before hashing; wrong hash and foreign UID refuse after the actual file read.
The script evaluates the real platform constant declarations for Linux and Mac;
no client is launched. [Reproduction](check_agy_identity_selection.py).
Existing ancestry controls cover both exact sizes, intermediary/missing/deep
parents, UID/home errors and wrong size/hash. The existing actor constructor proof
checks both Linux/Mac observer pins while using only the current Python process.

Only registration_present and probe_observed booleans are added to existing
failure observations, using the filesystem and last cached state; no extra probe,
log framework, functional predicate or Native request is added. They distinguish
no registration/no probe from an observed unknown result in a later actual run.

[494 affected checks](agy-identity-controls.log) PASS8.29s; Ruff/format5 files pass.
[Scope/source hashes](agy-identity-source-controls.json) reconstruct the complete
old product/controller ASTs after only these declared changes. All model/provider,
busy/fresh-Stop, request, history, cleanup and45s/60s checks remain unchanged.
No local native, new hosted run, timeout change, pin upgrade, push or release.

[Original failed hosted result](hosted-intel-agy/artifact-provenance.json) stays
FAILED2/2; its entire runtime cause chain was not exported and is not retroactively
proved by these source fixes. The reviewer assessment is preserved. This remains
partial task work; all-five Mac parity/shared cycle and TASK-016 release are open.
Exact-source consultation precedes manager's one bounded two-case invocation.
