# TASK-028 read-only minimum optional-start proof proposal

Proposal for manager/developer coordination, not selected implementation or
Native readiness. No helper/compiler/profile/OS change or product edit.

Native pinned producer already constructs startedAt with Date.now independently
of optional procStart, then publishes inPlace; normal exit deletes the PID file.
Thus startedAt is metadata generation time, NOT OS birth, and inode birthtime
is unsuitable when a new record reuses an existing inode. No actual startedAt
value was retained from run47135916573; do not reconstruct it.

Minimum candidate: retain full-precision independently observed current PID/birth,
UID/pin/cwd and existing same-file/process resnapshots. Present procStart still
must match. Only absent procStart on Darwin may use a demonstrated record-
generation-after-current-birth binding from Native startedAt plus ALREADY captured
protected file write-time stamps; reject invalid, future, coarse-boundary or
otherwise ambiguous ordering. No equality claim between Date.now and process
birth, no missing-field unconditional skip. Preserve SID/profile/version/status,
parent/owned provenance, original receipt, replacement/stale callbacks and Linux.
Any new timestamp comparison must establish units/domain/rounding from the real
producer/kernel source; no unsupported tolerance or clock assumption becomes a
requirement. This remains a proof candidate, not a completed equivalence argument.

Required narrow counter/proof: fresh record for current known process; samePID,
SID,cwd,pin and stable metadata but OS birth from a newer incarnation while old
startedAt/write stamps remain =>UNKNOWN; missing/malformed/future/ambiguous
fractional ordering =>UNKNOWN; file/process change =>UNKNOWN; stable current
case succeeds. Inspect producer lifecycle so startedAt cannot be mistaken for
an inherited conversation timestamp. Record-source and OS-birth independence
must be explicit. If the available clocks/record fields cannot establish that
freshness, report the specific ambiguity to manager; do not invent a registry,
extra Native query or ownership field. Ownerless import_activity._writers has
another literal procStart guard and must be traced for consistency; missing PID
alone still cannot establish inactivity under the existing sealed-history rule.

The native field's spelling is not a product requirement; verified current-record
and PID/birth/UID/SID facts are. This is the smallest proposed equivalence route
using existing record/OS facts, not a literal-token mandate or permission to drop
a guard. FEATURE008R1/R2 and approved CHANGE011 remain authoritative. Concrete
ordinary evidence and manager selection precede product edits/new actual.

## Concrete minimal predicate for manager consideration

No maximum age, new clock query or rollback infrastructure is proposed. For
Darwin ABSENT-token only, after all current PID/UID/SID/cwd/profile/version/pin
and stable file/process guards, the pure-data candidate is:

`kernel_birth < Native_startedAt_generation <= min(stable_file_mtime, stable_file_ctime)`

Use explicit common units without reducing full-precision process identity;
Native milliseconds are a generation bound, never an exact birth substitute.
A generation in the same ambiguous coarse bucket stays unknown rather than
adding a tolerance. A generation later than protected write stamps is unknown.
Present mismatch/invalid token never falls back; Linux keeps its prior path.
The private reader can expose its ALREADY captured full birth and stable stat
stamps without another PID query or filesystem scan. Actual unit/domain mapping
still needs source and ordinary controls in the coherent implementation.

Pure-data counter review_optional_start_freshness.py accepts the current fresh
case and rejects unchanged old generation after same-PID new birth, including
a freshly touched stale file, coarse boundary, generation after write stamps,
missing/wrong-type generation. It makes ZERO clock/PID/Native queries. It is a
counter to unconditional skip/timestamp-only-file-touch, not real Native field
evidence or completed product proof. The existing OS timestamp model is the
boundary; do not introduce a broader clock/security requirement from this note.
`_writers` must consume the same current-record rule for live references and keep
sealed-prefix/no missing-PID-alone inactivity semantics. No helper, C/compiler,
Native file injection, new owner/receipt mechanism or isolation change. Manager
selection and original implementation review remain separate.

## Independent verdict: equivalence disproved; amendment review PASS as proposal

The timestamp predicate is not equivalent to the prior published process-birth
match. The executable pure-data counter now includes two histories with identical
current facts: PID42/current kernel birth200.2s, Native generation210s, protected
write stamps212s, observation215s, same UID/SID/cwd/pin/status. Fresh history:
current process publishes at210 and writes212. Stale history: an older incarnation
born100.1 publishes210/writes212/crashes213; the clock moves back and PID42 is
reused at200.2 before observation215 and before the new process publishes.
The predicate accepts both, including the stale record. The old published birth
token would differ. No actual clock change, PID-reuse experiment, Native query,
new threat model or clock infrastructure is needed to establish this logical
limit. A current-time upper bound also cannot distinguish these two histories.

Reproduce from works/: `uv run python ../probes/TASK-028/review_optional_start_freshness.py`.
All seven narrow ordinary cases pass, and the two-history counter confirms both
fresh and stale acceptance. These invented scalar histories are explicitly not
real Native observations; no discarded actual startedAt value is reconstructed.

Reviewed the pending final section of CHANGE-011, "Claude optional process-start
token": PASS for completeness/consistency as a proposed owner decision, NOT
approval of the policy or implementation. It explicitly identifies the weaker
stale-record guarantee, confines it to Darwin missing-token records, preserves
present-invalid/mismatch refusal and Linux, and retains all independently checked
OS identities, original receipts and other guards. That is coherent with the
counterexample, whereas the prior equivalence claim is not. FEATURE-008 R1/R2
and approved CHANGE-011 currently require positive current identity and fail
closed on unresolved evidence; the pending paragraph does not authorize edits.

If the owner approves this explicit exception, the proposed implementation still
needs exact common-unit/full-precision checks, strict-boundary/type/ordinary-stale
and mutation controls, matching metadata/import activity rules, and sealed-prefix
unknown semantics (missing PID alone is not inactivity). Three hosted Claude
cases and cycle remain unaccepted. No product code changed during this review.
