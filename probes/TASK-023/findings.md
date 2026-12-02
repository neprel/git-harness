# TASK-023 execution evidence

Owner approvalfcaabc4 authorizes only neutral CHANGE-004 foundation. Read task,
approved change and FEATURE-002/003/004/006; dependencies003/004/005/009/022 are
in done/. No native integration/support is claimed. Final product and verification revisions are recorded below; earlier draft
results retain their original source qualification.

Optional ActivationHarness methods authorize a captured invocation, idempotently
enroll a final Core binding and freshly verify exact challenged enrollment.
ActivationKey binds canonical target/launch/harness/SID/boot/namespace/process/
token; BoundOwner adds Core label/runtime ID. NativeSession carries distinct
invocation and immutable enrollment fields. All built-in flags remain false.

Schema1 owners.json wraps descriptor-keyed proof entries plus an append-only
enrollment identity ledger; legacy map readers remain compatible. The ledger
retains former logical-writer sources and retired labels/tokens, never grants
activity. Launch separately probes all retained native writers; view revocation
is never used as writer inactivity. Bounded activation-intent.json contains
complete predecessor/successor descriptor and exact owner-entry digests, final
transaction/binding/responder and terminal phase. Proof staging retains every
predecessor entry. Descriptor replacement is publication; committed/aborted phase
and directory-fsynced unlink complete local mutation recovery. Unknown never
chooses another tuple. Recovery alone verifies existing enrollment and never
initiates enrollment without a separately authorized captured invocation.

Same-process replacement requires exact old revoked/new current proof and no
live or uncertain trigger. User stop still uses positive worker verification
without native proof. Callbacks require immutable captured enrollment and exact
current owner comparison plus fresh current/revoked proof before signals; they
cannot borrow a new label. Trigger initialization verifies current under the
Core lock before publication. Deliveries retain exact owner checks and fresh
activation verification, without extending actual native admission authority.
Automatic history checkpointing also requires captured binding; activation
cleanup cannot authorize native materialization. Unresolved enrollment blocks
new native launch/materialization without repairing state.

Read-only check captures descriptor/owner, obtains exact binding result and
re-reads matching entry/descriptor, with at most2 attempts under one budget.
It never acquires mutation lock or repairs intent. Changed/uncertain result is
unknown/null for last complete valid descriptor; no valid snapshot raises
uncertain_snapshot/exit5 with no JSON stdout. Worker/history fields remain
independent diagnostic snapshots.

Intermediate draft macOS3.12.13 result:1367 passes/zero skips/one intentional
native deselection, actual branch85.62898089171975%; portable.log/coverage/junit.
These logs are not final-product claims.
Initial full log retains the one timer-mock new-argument assertion failure,
corrected without changing product behavior. Later final checkpoints will
record exact source hashes/revisions and any further validation changes.

## Final verified product

Product revisiona07b4e109293552b6cb6ccfa63842d2ae56b3f75 includes neutral
foundationc397a3d, bounded legacy successor proofs76e82d0, and final callback
worker recheck/user-stop correctionsa07b4e1. Full owner policy remains scoped
CHANGE-004; no native adapter has enabled activation ownership.

Final source additionally freezes complete enrollment in WorkerSpec/private
worker proof and every later delivery. Intent contents are re-compared before
phase/publication/retirement, alongside the exact descriptor-keyed entry CAS.
Existing public or symlink runtime directories are refused without chmod or
repair; malformed/overdeep/nonprivate intents remain blocking. Helper receipt
is captured at commit under lock, never reconstructed from a later proof entry.
The late legacy-adapter handoff preserves ledger/writers while enforcing the
same file-size bound before changing proof/descriptor.

Automatic stop revalidates its worker lease/process/proof after potentially
waiting on native binding verification. A worker becoming stale is not signaled;
an unknown worker remains untouched. Explicit user stop also works when local
activation proof is malformed, using only positively verified worker records
and preserving the broken activation metadata. Native uncertainty never
becomes view revocation or cleanup authority for a callback.

Final macOS/CPython3.12.13:1378 full portable passes, zero skips and one deliberate
native deselection; actual branch85.63038371182459%. Focused activation/worker/
timer suite106 passes (81 neutral activation cases are enumerated in the exact
verification manifest). Ruff check/format, uv build and29 clean installed
distribution checks pass. submission-* logs/coverage/JUnit bind this revision.
Wheel bytes of all11 changed source modules and sdist bytes of those modules
and the contract document match the final sources. Module/lock/artifact hashes,
actual runtime and builtin activation flagsfalse are in verification.json.

Exacta07b4e1 LinuxARM CPython3.12.12:1378 portable passes, zero skips/one native
deselection, actual branch85.82615505090055%; Ruff passes. Base image
sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb,
exact source archiveSHAa043f1c078b7c81e76d35d33f3b6fe448c05c18b28c87b28064f9719a4181dfe.
This is an explicit archive overlay on the cached test image, not a whole
a07b4e1 image build. linux-submission/report.json/commands.json record source,
runtime, commands, no mounts/network-none and container removal. CPU2/memory2g/
pids256/cap-dropALL/no-new-privileges are in the actual create argv. No native
coding client is invoked by this task; no inference or user session access.

Earlier Linux results linux/ and linux-final/ bindc397a3d and76e82d0, respectively,
not the final revision. linux-verify-exact.py preserves the original first-run
driver. linux-verify.py only adds an unused destination argument and self hash
for reproducible separate replays; its final SHA9e52b22bf8b3cdfae5c2e259cada05d9c0b158372b688b622c4e37e22b8e3dc3
binds both later Linux reports. verification-c397a3d.json preserves earlier
source/artifact hashes; old logs/results are not relabeled after corrections.

## Reproduction

From works/ at the exact product revision:

```sh
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py a07b4e109293552b6cb6ccfa63842d2ae56b3f75 /ABS/UNUSED_EVIDENCE
```

Use the retained evidence driver from the evidence checkpoint and a fresh output
directory; it archives the requested immutable product revision, refuses output
overwrite and always removes its own container. Image must exist locally as
recorded. No native audit/provisioning resources are needed for these portable
checks. Local Docker results do not replace hosted/native release gates.

## Limits and review boundary

The81 stateful neutral cases include deterministic request/phase transitions,
interruption injection after actual durable file boundaries, wrong/replayed
identities/challenges, unchanged-label helper reply, partial proof staging,
competing-current/distinct-process/refused reload, terminal commit/abort,
privacy/capacity, stale callbacks, worker-close races, explicit user cleanup,
read-only two-attempt/one-budget snapshots and old logical backend exclusion.
These are Core protocol/crash simulations with isolated OS worker checks, not
physical power-loss experiments or native origin/endpoint proof.

Native invocation origin, actual installed responder/code, monotonic tombstone
lifetime, native enrollment/recovery/transition races, complete backend/live-leaf
provenance, resources, admission receipts and platform support remain separate
proof gates. Retained SID inventory is not itself a complete backend/writer
identity or liveness proof; adapters must verify actual logical writers. No
built-in capabilities, versions/dependencies, native code/configuration or
current specifications changed. TASK-011/012/013/014/018 remain incomplete.

All executor checks/containers ended; root LICENSE stays owner-modified and
unstaged. Submit TASK-023 to original reviewer/1; no own task approval or native
support claim. Product documentation: works/docs/activation-ownership.md.

## R1 correction returned for independent re-review

Read the complete formal round1 assessment4386ce5. R1 confirmed: blocking open
preceded regular-file validation, and owners.json had an earlier general read.
Separate productfa02ee4b4afa121df84473245f84a5708a3c2956 corrects this without
changing approved state/provenance/CAS contracts or native capability flags.

Private metadata now opens O_RDONLY|O_NOFOLLOW|O_NONBLOCK, fstats that descriptor
and enforces regular type/size before bounded read and JSON parsing. No path
precheck substitutes for descriptor validation. Owner loading directly uses
this reader; no preliminary _read_json or repeated unsafe open exists. The
same captured descriptor metadata enforces private versioned-envelope mode/UID.
Automatic format selection preserves valid legacy plain-map permissions; no
chmod, unlink, repair or relabel follows a malformed/nonregular file.

The adjacent public registration JSON loader also opens nonblocking and fstats
regular type before its existing JSON parsing. This closes the same blocking
window for a nonregular registration path while preserving regular-file and
stable malformed-descriptor behavior; no new public descriptor-size policy is
introduced. Private ownership size/framing/duplicate/UTF8 rules remain intact.

Five real-file regressions in tests/unit/test_activation_io.py use actual0600
FIFOs and isolated Python children: intent recovery, owner read-only check,
regular-to-FIFO substitution exactly at open, public registration FIFO, plus
valid regular legacy owner-map compatibility. The parent provides an external
2s guard, always kills/reaps any stuck child before failing, and measures return
after child imports. No writer attaches. Intent returns uncertain_owner/5 and
releases the lock; owner check reports last valid label/unknown/null, creates no
runtime files, and leaves FIFO inode/mode/descriptor bytes unchanged. Swapped
FIFO is rejected by opened-descriptor type. Stable nonregular public descriptor
retains invalid-registration behavior; valid regular legacy maps still work.

Unmodified reviewer reproduce-fifo-timeout.py now finishes all3 controls without
a forced child kill (correction-r1/original-repro.log). Its0.073–0.088s wall times
include Python startup/import; they are not direct50ms operation measurements.
Intent child's exit1 is its uncaught typed uncertainty in that original script,
not a remaining hang; the new regression catches/maps that error to exit5.
Original failing review reproductions/logs remain byte-for-byte unchanged.

Final fa02ee4 macOS3.12.13:123 focused/1383 full portable passes, zero skips/one
intentional native deselection, actual branch85.60250391236306%. Ruff/format,
uv build and29 installed checks pass. All11 changed foundation wheel modules
and12 sdist source/doc files equal final bytes. Hash/runtime/lock/artifact and
false builtin-flag bindings: correction-r1/verification.json.

Exact fa02ee4 LinuxARM Python3.12.12 also passes1383 portable tests and Ruff;
actual branch85.7981220657277%. Same image91efc293... with exact archive
d9ae8c12baead2b8b45f75c5fa740cc81fde3b0f98e06c77b4791876fdd6460a
overlay, no mounts/network-none/cap-dropALL, own container removed. Exact driver
SHA9e52b22b.../commands/runtime in correction-r1/linux/. No native clients,
inference or user session access. Earlier R1 portable.log1382 is the intermediate
private-reader-only draft, not the final generic-loader regression revision.
Earlier task artifacts likewise retain their original product qualifications.

Reproduce from works/ at fa02ee4: full locked pytest/Ruff/build/distribution
commands above; focused `uv run --locked pytest tests/unit/test_activation_io.py
tests/unit/test_activation.py tests/unit/test_session.py -q --no-cov`; exact Linux
`uv run --locked python ../probes/TASK-023/linux-verify.py fa02ee4b4afa121df84473245f84a5708a3c2956 /ABS/UNUSED_OUTPUT`.

Return corrected task to original reviewer/1. No own acceptance, native
integration/proof, pins/dependencies/current-spec edits or Root LICENSE changes.
All executor checks/containers ended; TASK-013 source planning remains paused
for review corrections and native integration still requires foundation
acceptance plus a separately concrete scope.


## Round2 R2 correction, 2026-11-28

Reviewer3b34ebd R2 confirmed and corrected in product
c9fedd342973fe65fc2dd915c53df9fe45643b79. Missing activation ownership no longer
falls through to logical-offline replacement. Retained identity only detects
loss; it cannot reconstruct authority. Optional predecessors with wholly lost
metadata block registration/launch; verified legacy paths and ordinary default
legacy restore remain supported. Exact pending-intent recovery remains intact.
New labels exclude all retained enrollment labels and the predecessor label.

Original reproduction now refuses without changing descriptor. Twenty-two added
cases;166 focused/1405 full macOS3.12.13 and actual LinuxARM3.12.12 pass, no skips,
one deliberate native deselection. Branch85.7972%/85.9907%; Ruff/format/workflow
lint/build/29 installed checks pass. Eleven wheel modules and twelve sdist
source/doc files match exact source bytes. All own checks/container ended; no
native invocations, pins/dependencies/capability/current-spec changes. LICENSE
owner modification preserved unstaged.

[Correction, commands and limits](correction-r2/README.md),
[exact source/image/artifact verification](correction-r2/verification.json).
Prior review failures and all evidence remain unchanged. Return to original
reviewer/1; neutral foundation acceptance does not grant native support.


## TASK-023 R3 shared action gate, 2026-11-28

Formal review2570e52 confirmed the same missing enrollment was unknown to check
but passed worker/delivery None comparisons. Product
d87f5644b6f6529267c44810bf2019c545954fe7 adds the missing required-binding refusal
to existing shared require_current; no new protocol or consumer framework. Three
regressions cover legacy-shaped stripped proof, owner-file loss and empty map.
Workers do not initialize/publish; delivery returns uncertain without send;
descriptor/proof bytes stay unchanged. The unchanged reproduction now exits1
at worker creation with typed missing-binding refusal; regression separately
checks delivery after refusal. Existing legacy/user-stop cases remain covered.

151 focused/1408 full macOS3.12.13 pass; lint/format/workflows/build/29dist and
11wheel/12sdist byte comparisons pass. Original review evidence preserved.
[Exact correction and reproduction](correction-r3/README.md),
[verification](correction-r3/verification.json). No native/client/capability/
pin/dependency/current-spec changes. Independent acceptance remains required.

Final LinuxARM3.12.12 exact product run also passes1408 tests; actual branch
85.8469% macOS/86.0402% Linux. Network-none/no-mounts bounded container removed.
All own checks ended; owner LICENSE remains untouched and unstaged.
