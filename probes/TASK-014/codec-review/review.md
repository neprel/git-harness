# TASK-014 private codec assessment, round 1

Reviewer reviewer/1, 2026-11-28. Product1c8cc2205205e2dd98d40dbb292f90b27702d9cc,
evidence50d6fff692dc734908ac97d836faba3426e17f11. Verdict: correction required
before component verification. TASK-014 stays assigned to developer/1 and
incomplete; this is not a full adapter submission or task acceptance/return.
Prior negative reload review69512dc remains unchanged.

## R1 — P2: generated tool IDs collide with preserved IDs

In `works/src/git_harness/harnesses/pi/history.py:544`, serialize chooses generated
names for duplicated/invalid source IDs without reserving names retained for
other source-scoped calls. A valid original ID can equal another call's generated
`call_gh_<hash>` name. This needs no hash collision: the original ID is a valid
literal in the existing output namespace. Both are emitted with the same ID.

Portable-only [reproduction](reproduce-tool-id-collision.py) against exact1c8cc22
constructs three complete source-scoped pairs. Source A and B each use `shared`,
so both get generated IDs. Source C already uses A's generated ID; it is unique
as a source ID and matches the native pattern, so it is preserved. All three
calls precede their results. All six portable events pass the common encoder.
serialize succeeds with three calls but two distinct native IDs; its own decode
raises `HistoryConflict: Pi tool identity or arguments are ambiguous`.
Duplicated ID: `call_gh_9867578f2aeba315bac5b4dcce60ded78e224125776d7c77`.
[Observed output](tool-id-collision.log). This pure module performs no file writes,
but an eventual importer/readback would reject valid supported portable content.

Required correction: allocate across one collision-free namespace covering
preserved and generated names, retaining exact tool links and deterministic loss
accounting. Add an adversarial generated-versus-literal regression with open
concurrent pairs. No requirement/common/capability change is needed.

Reproduce from the exact snapshot's works/:
`uv run --locked python /ABS/REPOSITORY/probes/TASK-014/codec-review/reproduce-tool-id-collision.py`.
An initial invocation referenced the intended repository path before the script
was copied there and exited2 without executing; retained output is the corrected
run. No product code was changed by review.

## Independent verification and limits

Exported50d6fff with git archive into `/tmp/git-harness-review-pi-codec-50d6fff`.
Module bytes match1c8cc22. Full `uv run --locked pytest -q` passes1295 tests,
one deliberate native deselection,8 warnings. Actual product branch coverage
86.50088809946715%, independently computed from covered/total branches; this is
not combined coverage. Ruff `check src tests scripts` passes.
[Full log](full-portable.log), [coverage](coverage.json), [lint](lint.log).
Existing tests miss R1. Build/distribution/native replay are deferred for the
corrected checkpoint; executor results are not represented as independent runs.

Inspected explicit live/cold leaf and None semantics, parent-before-child graph,
branch divergence, physical prefix/count/offset/last-ID validation, incomplete
assistant/tool withholding, stable selected-lineage identity, source-scoped tool
pairs, images, repeated text, compaction archive/summary normalization, losses,
strict JSON/UUID/time/role handling and safe-integer arguments. A live leaf can
move without appended bytes; it must come from a verified external source. This
codec implements no native storage/missing-history or writer authority. MIT
adaptation notices and third-party credit are retained.

`verify-provenance.py` binds immutable hardened script2c51ef... to exact module
SHA256611b5d20911909335186c40c650eb3615856713855a369644bdabc3b5f181158,
driver/image sourcea65334f,165 retained packaged JS hashes and four exact fixture
transformations. Native-derived fixtures retain original codecfceed824 rather
than being relabeled as611b5d results. [Provenance](provenance.json). Reproduce
from repository works/ with `uv run --locked python ../probes/TASK-014/codec-review/verify-provenance.py`.

Inspected executor native rich/summary SDK/cold-leaf/resume and provider oracles:
9/7 events, repeat text/images/distinct tools, summary boundary, prefix/SID append,
two-event delta/repeat0. Safe-range and unsafe-rounding probes have separately
qualified module versions. These are checked executor artifacts, not independent
native replay. Per manager boundary, do not replay the known-broken component
natively; correction takes priority. No reviewer native client/container was
launched. Current admission616d7de is outside this verdict.

Return a separate corrected immutable component checkpoint to original reviewer/1
with targeted collision and relevant full verification evidence. No activation,
reload, admission, lifecycle, storage, socket, nested or public Harness support
is accepted; TASK-014/018 remain open. Preserve failures, LICENSE and peer WIP.
