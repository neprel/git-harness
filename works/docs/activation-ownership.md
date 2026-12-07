# Conditional activation ownership

This common foundation implements approved CHANGE-004. OpenCode's configured 2.0.23
TUI registration/probe integration enables it; other built-in adapters do not.
Neutral test adapters verify the Core contract and provide no native provenance,
platform or capability evidence. See [configuration](configuration.md) for the
tested native scope and remaining unsupported operations.

Adapters may opt into `Capabilities.activation_ownership` and implement the
optional `git_harness.activation.ActivationHarness` protocol. Existing adapters
retain process ownership, capabilities and fallback behavior. An opt-in without
verified invocation or protocol implementation fails closed.

## Adapter boundary

`ActivationKey` freezes canonical target and launch directory, harness/native
SID, OS boot, namespace, PID/birth and a never-reused native activation token.
`ActivationInvocation` adds independently verified responder identity and an
invocation ID. Discovery supplies this captured invocation; ordinary CLI flags,
a guessed PID, fixture labels and matching JSON are not provenance.

Core generates final `agent_id` and `runtime_id` under the target mutation lock.
`BoundOwner` and `Enrollment` include the exact key, final labels, transaction
and responder. Authorization, enrollment and verification acknowledgements must
match fresh challenges and the complete typed request. Native implementations
must independently prove invocation origin, actual installed responder/process
identity, monotonic retirement and bounded state/resources. Core does not infer
those properties from protocol conformance.

Native verification reports current, revoked or unknown. Native state can only
move from current to irrevocably retired. A retained exact
retired enrollment may answer revoked; lost state/endpoint/reload is unknown.
Neither current nor revoked proves logical backend/writer inactivity. No native
adapter support follows from these types or their synthetic tests.

## Durable registration and recovery

The private runtime directory contains bounded owner-only files (1 MiB each):

- `activation-intent.json`: schema version 1, fixed target/invocation, exact
  enrollment, complete predecessor/successor descriptor and owner entry plus
  canonical digests, and pending/committed/aborted phase. Missing predecessor
  descriptor/proof is represented by explicit nulls.
- `owners.json`: schema version 1 wrapper with descriptor-keyed `entries` and an
  append-only `enrollments` identity ledger. Legacy plain owner maps remain
  readable. The ledger retains former writer sources and retired token/label
  identities; it is not current-owner or activity proof.

A retained enrollment with a missing selected owner entry blocks legacy
fallback; the ledger cannot reconstruct that entry. An activation-capable
predecessor also blocks enrollment or launch when all ownership metadata is
lost or unprovable, even if its logical probe reports offline. A genuine legacy
predecessor requires a verified local owner before optional enrollment. Default
adapters retain their existing legacy behavior without activation history.

Registration serializes Core mutations with the target lock. It fsyncs intent
before native enrollment, stages the proposed owner entry while retaining prior
entries, freshly verifies current enrollment and exact predecessor CAS, then
atomically replaces the descriptor. Descriptor replacement is publication;
verification is a bounded native observation, not a continuing grant. Final
committed phase and directory-fsynced intent removal retire the transaction.

Every retry uses the same tuple. An exact successor pair recognizes a lost
commit reply without requiring a still-current native view. Repeated init after
retirement freshly verifies the existing binding and preserves its label.
Unknown enrollment retains the one intent; another activation cannot steal it.
Positive exact retirement or verified exact process death permits abort only
while the predecessor pair remains. Abort removes only the uncommitted successor
proof and retains the enrollment identity/writer ledger. It never removes native
paths or reactivates native state.

`activation.recover(target, adapters, timeout)` is serialized local mutation
recovery. It verifies an existing enrollment and never initiates a new one.
Fresh native invocation may resume the exact interrupted enrollment. Missing,
foreign, malformed or changed intent/proof state blocks instead of being repaired.
Unsafe existing runtime permissions or symlinks are refused without chmod.
Capacity exhaustion refuses enrollment; there is no implicit ledger garbage
collection or token reuse.

For an activation invocation, init emits a machine reply containing `committed`,
`invocation_id`, exact `enrollment` and committed `descriptor`, including with
`--quiet`. The integration must match its invocation/tuple; success is only the
committed snapshot. Legacy init output is unchanged. `--enrollment-json` cannot
turn manual arguments into a verified invocation.

## Actions and snapshots

Same-process replacement requires positive exact predecessor revocation and
current successor enrollment at the same retained responder identity. Concurrent
current views, different live processes,
unknown/reload/endpoint loss and live or uncertain predecessor triggers block.
No worker is killed as an init side effect.

A trigger captures its complete enrollment in `WorkerSpec` and its private proof.
Publication has a current-binding observation under the target lock. Later checks
and deliveries retain that exact expected tuple and reverify; they never acquire
a newer tuple merely because PID, SID or a label matches. Native admission still
needs its own proven operation point and receipt. No uncertain admission retry
or new fallback authority is introduced.

Automatic callbacks carry immutable captured enrollment, compare it with the
current owner and freshly verify current or revoked before signaling only that
owner's verified workers. They cannot resolve today's descriptor to invent a
binding. Explicit user stop retains its positive worker/selector contract even
when native verification is unknown; it does not revoke activation or release a
pending intent. Neither path obtains socket/path deletion authority.

Read-only check makes at most two coherent descriptor/owner attempts within one
total budget and takes no mutation lock. It discards a native result if either
matching digest changes. Uncertain proof/budget reports available:null,
status:unknown and exit 5 for the last complete valid descriptor. If no valid
snapshot was captured, `uncertain_snapshot` goes to stderr with exit 5 and no
check report, including in JSON mode. Stable descriptor validation errors remain
unchanged. Worker/history fields are separate diagnostic snapshots, not authority.

Unresolved enrollment blocks native launch/materialization. Former logical
writers remain separate launch exclusions. Automatic activation cleanup cannot
authorize native history materialization. Existing history and known-writer
protections remain mandatory after an interactive view ends.
