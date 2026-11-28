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
