# Delivery and adapter architecture

## R1 - Adapter contract

Use a small explicit registry in harnesses/__init__.py. Define one common typed Harness protocol in harnesses/base.py. Each harness MUST implement this interface in its own package. Define typed requests, results and capability declarations in the common contract. The following method names and responsibilities are required; define concrete argument and result types in TASK-002.

| Method | Responsibility |
|---|---|
| discover | Discover the native session ID, launch target and live endpoints. Parse native hook input if applicable. |
| probe | Check native session identity, reachability and activity without launching a harness or invoking inference. |
| launch | Return native executable arguments, working directory and environment for a new or saved session. Do not launch in this method. |
| send | Submit a message and return a defined delivery result. |
| read_history | Read native history into the common portable event model. Return validated cursor, provenance and loss information. |
| write_history | Materialize portable events as a new native session. Return verified session ID, projection boundary and loss information. |
| configure | Plan and install native integration resources. Preserve unrelated user configuration. Support dry-run. |
| configure_options | Declare additional harness-specific CLI options where necessary. Return no options if none are needed. |

The typed LaunchRequest carries the canonical registration_path from the selected Target.path in addition to launch_directory, environment and optional session_id. Keep registration-path selection distinct from launch cwd and preserve the exact selected canonical file, including configured directory/filename overrides and aliases. Follow FEATURE-002 R1: one configured registration per target folder. This internal interface addition is owner-approved. The owning adapter may carry the exact selected file in one private child-startup value using existing LaunchPlan.environment. Consume it as an already selected canonical file, not as a directory prefix to complete again. It supplies selection, not ownership authority; retain existing known-path launch.json and native-owner checks where Core already applies them. Do not add a prepare-time predecessor requirement to a fresh empty target. Build a child environment copy, strip inherited adapter-owned selection through the existing identity_environment mechanism, and write the fresh value for this launch. Do not mutate the parent environment or add a public environment alias for --target. Ordinary native startup without a Core handoff retains configured DIR/FILE lookup; invalid/conflicting handoff must not silently register a default target. No new handoff file, registry, broker or public option is required.

ProbeRequest carries optional registration_path: Path | None = None after
expected_input. Core forwards its already selected canonical Target.path wherever
available, without harness-name branches, a second suffix completion or ambient
cwd/default lookup; unknown internal selection remains None. The owning adapter
independently verifies SID/native-origin association with actual selected pending,
checkpoint or owner records and required known writers/replacements. The selector
supplies no authority, enrollment, repair or cleanup permission. Missing, foreign,
changing or unresolved evidence stays unknown; owned selection must agree. Existing
constructors remain compatible; equality/asdict include this optional field.
WriteHistoryRequest is unchanged. This is the accepted CHANGE-009 interface delta.

Declare supported capabilities; tested-version observations are informative evidence, not an application-version allowlist. Implement each interface member or return the defined unsupported result. Do not guess missing capabilities. Keep native paths, environment variable discovery, API requests, hook payload parsing, native history formats and lifecycle resources inside the harness package. Keep common storage and synchronization direction in history.py, not in individual harnesses. Keep common delivery policy in delivery.py. Keep tmux in tmux.py as a shared fallback, not a harness. Do not use argparse or CLI exit codes in harness implementations. Use safe command arrays, bounded timeouts and strict input validation.

NativeSession may carry optional opaque history_context. The owning adapter
validates its native origin and captured read context; common code preserves it
without parsing native data. It is a history locator, not current-owner authority.
The persistence boundary follows FEATURE-005 R4: preserve this opaque native
context in machine-local bindings, not in portable history metadata. A portable
snapshot without a receiving local binding is input for a new local materialization;
it is not a request to read or resume the remote native source. Core passes the
current receiving target/profile to the owning writer and leaves native origin
validation and native formats inside the adapter. Exact known local bindings and
uncertain import receipts retain their existing validation and recovery rules.
ReadHistoryRequest.dry_run defaults to false and conveys strict preview intent.
Propagate public sync/run preview intent through reads and recovery. Actual run's
internal canonical verification may explicitly permit scoped native reading while
keeping canonical storage read-only; this does not authorize import during that
verification. No START_BACKEND capability or adapter startup method is required.

Use package-relative resources (importlib.resources). Build hook configuration fragments as Python dictionaries in the owning adapter. Put TypeScript extensions/plugins and other executable native resources in their own harness package. Do not ship JSON hook or settings templates. Do not use a central harness template directory. A harness may split private native conversion or transport code into additional modules inside its package, but adapter.py implements the complete common interface.

Add a fake harness in tests. Prove that a new harness needs only its implementation package and registry entry for common operations. Harness-specific CLI options, if necessary, are registered through a harness-provided option declaration, not a conditional block in cli.py. Validate the public CLI behavior against FEATURE-001. No changes to watcher, timer, common history storage, delivery routing or CLI dispatch are permitted for a new harness.

## R2 - Message

Address the actual registered existing native TUI, not a replacement ACP or
headless conversation. Prefer its verified native delivery path; tmux is always
fallback after definite non-delivery and only when the safe submission contract
holds. Possible native admission followed by uncertainty forbids fallback/retry.
These rules apply to every harness and to user-launched configured TUIs as well
as optional Git Harness run workflows. Record unsupported attachment modes
explicitly; do not present a new agent as a successful existing-session attach.

Read one positional text argument or all stdin; reject empty input or ambiguous inputs. Preserve multiline text and Unicode. Resolve current harness only. Check ownership and liveness. Prefer native transport. Use tmux only after definite non-delivery and verified safe fallback. Do not fall back after uncertain acceptance. Return accepted, unavailable, unsupported, deferred or uncertain internally, and map to common exit codes (deferred: 3 with reason). No infinite retries or automatic resume. Do not interpret text as shell commands. For background triggers use the shared delivery function, not a new CLI process. Serialize deliveries to the same runtime as needed. Do not bypass permission prompts. If a transport cannot prove safe queuing or safe idle state, defer or fail rather than inject terminal input.

### Sender and reply routing

Accept optional `--from PATH` on the message command only. Resolve PATH with the same rules as `--target`, relative to the caller's working directory. Apply FEATURE-002 R1 smart completion of an omitted configured registration suffix, including for a missing candidate. Completion does not create the sender registration. Require a valid sender registration; do not require a live sender. Reject invalid sender targets before delivery. Use the absolute resolved registration file path as `from`. Send a JSON object with exactly two fields, `from` and `message`. Preserve the original message text in the `message` field, including Unicode and line breaks. Example:

```json
{
  "from": "/workspace/agents/platform-backend-developer/1/.harness/agent.json",
  "message": "The task is ready for review."
}
```

If `--from` is absent, send the original text without an envelope. The recipient can use the `from` value as `--target` to reply. Treat `from` as routing information, not authenticated identity. Do not send an automatic reply. Use the same envelope for all transports. Do not change watcher or timer event formats.

## R3 - tmux

Discover pane ID from TMUX_PANE and socket from the actual tmux server. Verify live session association using more than pane existence (process identity and trusted registration evidence). Verify again before delivery. Use literal text and safe submission; never send Enter to an approval prompt or arbitrary shell. A successful tmux paste MUST be followed by a separate Enter key sent to the same verified pane to submit the message. Pasting alone is not completed delivery. Before sending Enter, verify that the paste has completed, runtime ownership is unchanged, the prompt contains exactly the expected pasted text, and the harness is ready for safe submission. Do not send Enter immediately without this verification. If the post-paste state or Enter result is uncertain, return uncertain delivery (exit 5); do not report acceptance or automatically retry. Report terminal submission accepted only after the Enter operation succeeds; this does not prove inference or task completion. Do not claim busy or idle from pane existence. No tmux dependency if native delivery works. No implicit fallback to another harness. Test custom sockets, pane reuse, stale descriptors, multiline payloads and approval state.

## R4 - Output

Human output states target, selected transport and delivery result without logging full message content by default. A native queue acceptance is not evidence that the agent woke or processed it. Document actual wake/queue behavior and interface limitations. Report unsupported or uncertain paths explicitly.

## R5 - Optional exact activation ownership

Use an optional harness-neutral adapter contract; common code knows no native
client name, path or protocol. Unsupported adapters retain current behavior.

- ActivationKey: canonical target and fixed launch identity, harness, native SID,
  boot/process identity (PID, birth and namespace), and fresh activation token.
  Track separate backend/writer identities independently.
- BoundOwner: ActivationKey plus final Core agent_id and runtime_id. Its equality
  is exact, not a match on SID, PID or supplied label alone.
- Enrollment: fresh transaction ID, BoundOwner and independently verified native
  responder identity. Native enrollment is idempotent for that exact tuple and
  rejects a different tuple for the same activation.
- VerifyResult: current, revoked or unknown for one exact BoundOwner/enrollment.
  It does not enumerate, infer or return a newer owner's binding.

Core must generate the final label under the target lock BEFORE enrollment,
not ask discovery to predict it. A private, bounded, per-target intent records
the exact proposed tuple and prior descriptor digest durably before requesting
native enrollment. New enrollment is accepted only from a verified native
integration invocation with captured ActivationKey and fixed target. Ordinary
manual CLI arguments do not provide this provenance and remain unsupported.

The adapter must independently verify both invocation provenance and responder
identity, including the actual native process; matching JSON fields is not
verification. The exact mechanisms remain adapter proof gates. Linux socket
peer checks are one candidate responder mechanism, not proof of invocation
origin or actual installed extension code. A fixture epoch is never a Core label.

The native integration freezes BoundOwner for its activation upon successful
enrollment. A real shutdown/route callback captures that exact immutable object
before any delay. If it has no enrolled object, it has no cleanup authority. It
must never resolve today's descriptor to invent a binding. The init helper reply
must identify the same transaction and tuple; replay/mismatch fails closed.

### Mutation, crash and trigger ordering

Registration holds the existing canonical target mutation lock throughout:

1. Re-read descriptor/owner and all guards. For same-process replacement require
   positive old BoundOwner revocation; unknown conflicts. Capture the old digest.
2. Require no live OR uncertain old-generation trigger record. Do not kill
   workers as an initialization side effect. The exact old callback may stop its
   own triggers first under the same Core lock; new init can otherwise conflict.
3. Generate/resume the one durable intent; enroll its exact new BoundOwner. A
   failed or ambiguous enrollment leaves the descriptor unchanged and retains
   the intent. Do not invent a second label to bypass an uncertain enrollment.
4. Verify the exact enrollment is current immediately before publishing. This
   verification is the registration operation's native observation point.
   Publish proof then descriptor atomically with existing digest/boot checks.
5. Return success only for the committed tuple. Bound native state can become
   revoked after the observation point, just as an OS process can exit after a
   liveness check. Publication is a snapshot, not a continuing availability grant.
   Later native availability and automatic actions must independently verify
   their exact binding. Explicit user trigger stop is separately preserved below.

The target lock serializes Core mutations and trigger registration; current
read-only check does not take that lock. Neither path freezes native transitions. Registration linearizes its native
observation at step4 within the operation. Later native transitions may leave a
stale descriptor, but cannot authorize actions: all actionable consumers must
reverify the exact BoundOwner. A caller must not infer present availability from
init success. This snapshot interpretation must be explicitly accepted by review
and reflected in the approved contract; it cannot be silently assumed in code.

A native transition before step4 fails new-current verification. One after it
may precede descriptor publication; fresh consumers then see revoked/unknown and
refuse. A new activation's competing init waits for the Core lock and must prove
the published predecessor revoked. No captured old callback can act on that new
label. Do not accept cached current proofs for later mutations.

### Durable intent compare-and-publish and recovery

Intent schema version1 contains: canonical target/launch identity; local boot,
namespace and process identity; harness/SID/activation; fresh transaction ID;
exact BoundOwner and responder identity; predecessor descriptor digest (or
explicit absent sentinel) AND predecessor owner-proof digest; complete proposed
descriptor digest/content and proposed proof digest/content; and terminal phase.
Proof digests above are over the canonical, validated descriptor-keyed owner
entry (including its boot/enrollment binding), NOT the entire owners.json map.
Validate the enclosing proof-file schema/version separately. Staging another
entry leaves the predecessor entry digest unchanged; changes to that exact
entry fail comparison. Descriptor digests cover the complete canonical descriptor.
Equality includes transaction, target, responder and the full owner tuple. Local
proof/intent files have owner-only permissions, finite size and no credentials.

Under the target lock EVERY retry first compares current descriptor/proof with:
(a) the exact predecessor pair, or (b) the exact proposed successor pair bound
to that transaction. Any other pair conflicts without modifying data, native
IDs/endpoints, pending tuple or label. Partial/malformed/foreign intent state
is uncertain; never repair it by guessing. A changed native SID is not permission
to reassign an existing intent.

The two-file commit is not a multi-file or native transaction. Persist/fsync the
intent first, then atomically replace owners.json retaining the predecessor's
proof plus the proposed successor proof. Finally atomically replace the configured registration file;
THAT descriptor replacement is the durable publication point. Directory fsyncs
and the existing boot/digest discipline must be included. Enrollment verification
immediately before publication is the native observation point, not an assertion
of multi-file atomicity. No native acknowledgement is itself descriptor commit.

| Durable state after interruption | Recovery under target lock |
|---|---|
| Intent, predecessor descriptor/proof, no successor proof | Verify/resume SAME enrollment; current required before publish; unknown blocks |
| Intent, predecessor descriptor, predecessor+successor proofs | Enrollment may have succeeded; same tuple verification before descriptor CAS; unknown blocks |
| Intent and exact successor descriptor/proof | Commit recognized even if helper reply/phase write was lost; no second enrollment/label |
| Exact committed successor, intent already removed | Repeated init fast path below; ordinary later activation uses a fresh intent only after normal guards |
| Any descriptor/proof outside predecessor/successor pairs | Conflict/uncertain; do not overwrite or retire another transaction |

For the SAME activation with an already committed descriptor/enrollment, repeated
init freshly verifies that exact existing binding and returns its existing label;
it creates no new enrollment. Duplicate enroll requests with identical tuple
are idempotent. Each acknowledgement must match a fresh request challenge as well
as transaction/tuple; replayed response bytes cannot authorize a new request.
Retired/unknown existing bindings cannot make repeated init report current.

An exact committed successor proves intent completion from durable descriptor
and proof, without needing a lost helper reply or a still-current native view.
Mark committed durably, then retire/unlink the intent with directory fsync only
while the same successor pair remains. Keep sufficient committed enrollment
identity in the owner proof for future verification/repeated init. A crash before
or after unlink is idempotent: a reappearing intent recognizes that same commit.
Retirement is local mutation recovery, never a side effect of read-only verify.

An uncommitted enrolled activation that is positively retired (or whose exact OS
process is verified dead) can be aborted ONLY while the exact predecessor pair
remains. Persist an aborted phase, remove only the uncommitted successor proof
while retaining predecessor proof, then retire the intent with fsync. Each step
is idempotent for that exact transaction. A fresh transaction never reuses its
token/label. Native state remains retired; local abort does not reactivate it.
Unknown native state or uncertain death retains the one intent and blocks; user
stop of triggers alone cannot justify abort. Do not remove native paths/state to
force recovery. Logical writer exclusions remain independent of process death.

### Automatic cleanup versus explicit user stop

Automatic callbacks use the captured exact BoundOwner, compare it with the
current descriptor under the target lock, and verify that exact enrollment as
current or positively revoked for cleanup. They signal only that owner's
verified worker PID/birth records. A delayed callback after replacement fails
owner comparison and signals nothing. Native uncertainty cannot give a callback
new authority or a newer label.

Explicit user `stop` retains FEATURE-002 R5's existing target/selector and verified
worker contract. It does NOT need native endpoint availability or an activation
response to stop a positively verified selected worker. It remains usable when
native proof is unknown. It neither establishes activation revocation nor allows
same-process replacement on that basis. Existing record/owner rechecks before
signaling still apply; this is not permission to kill an unverified process.

Neither caller class gains native socket/path deletion authority. Preserve the
existing rule permitting only verified-obsolete runtime metadata cleanup and
never deleting an active socket; unknown is insufficient. Native integration
cleanup of its own endpoint remains separately scoped and proved.

### Read-only check and trigger creation

Check creates/opens no mutation lock or runtime file and repairs no intent. Use
at most TWO coherent snapshot attempts within its one total budget: read a
complete descriptor and matching owner proof, obtain an exact-binding native
result, then re-read both descriptor and matching proof and compare their
digests. A changed pair discards the native result and permits one retry. Do not
combine a new label with an old native response. A stable pair can report the
bounded observation, never a continuing availability guarantee.

If both attempts change or the budget/proof is uncertain, report available:null,
status:unknown and exit5 for the last complete captured descriptor with native
availability unknown; do not attach a native result from another pair. If no complete valid descriptor was captured before timeout/instability, return
the standard CLI error uncertain_snapshot, exit5, diagnostic on stderr and no
check report on stdout (including --json); never fabricate an owner label. Existing
stable malformed-descriptor validation errors remain unchanged. Worker/history
fields are separate bounded diagnostic snapshots, not authorization under the
reported native binding. They must not infer native activity or repair files.

Trigger creation holds the target lock, re-reads exact descriptor/owner and
verifies its current native binding before publishing/starting an owned worker.
That is its activation observation point. A later native transition can make the
worker stale; EVERY delivery still needs fresh exact expected-owner checking,
and unknown/refusal never admits a message. The registration old-trigger barrier
requires cleanup before a later owner can supersede it. Explicit user stop can
clean verified workers during native uncertainty without revoking activation.

Delivery is excluded from this contract's authority extension. A future native
send must bind actual admission to the exact owner at a defined native operation
point and return a real receipt; otherwise it stays unsupported/uncertain with
no retry. View revocation cannot authorize history import/write or launch.

### Native state lifetime and support boundary

Owner clarified OpenCode root-family behavior in FEATURE-009 R1: viewing a
verified descendant preserves the main/root activation and Core label, and
messages still address that root. Only a verified switch to another root (or
existing end/unknown conditions) changes eligibility. No child is independently
enrolled. The adapter's effective activation scope follows that verified root;
all exact-binding, never-reused-token and unknown-state rules remain. No new
Core field or protocol is introduced.

Native state must give each activation a never-reused token. States are current
then irrevocably retired. An enrolled retired binding can answer revoked while
its trusted responder/state exists; it can never become current again. Lost
state, changed peer, missing/rebound endpoint, reload or malformed proof is
unknown. Unknown never permits replacing a live process owner. Bound tombstones
may be forgotten only by losing the ability to prove revocation, not by making
the old token current. Bounded state exhaustion must refuse new enrollment.

Accepted optional native activation enrollment is limited to OpenCode's verified
Linux root-family route scope (FEATURE-009). Other adapters retain their verified
legacy process/SID behavior. Pi's verified same-SID reload preserves its existing
owner; it does not establish different-SID activation replacement. Reload/state
migration and distinct-process activation supersession gain no support from this
optional contract alone. Positive view revocation never proves writer inactivity.

## R6 - Contract-based harness compatibility

For all five harnesses, do not require an exact application release, a release
allowlist, a CPU tuple from CI, a preselected native build size/hash allowlist, or hashes/counts of a
harness distribution's modules. Application release observations are diagnostic
metadata, not admission or compatibility authority. Preserve actual executable
and entry identity, parent/process birth/UID, peer, cwd/home/profile, session,
owned resource and required API/history/lifecycle validation. Reuse existing
OS-specific operations; a CPU label alone cannot disable an adapter.

Use the native data needed for the requested operation, not equality with a
complete remembered native schema. An additional unknown field or a missing
nonessential field MUST NOT fail the operation. Ignore an unused extra field;
use an existing suitable default or an already verified equivalent value for
missing optional data when available, otherwise omit that optional observation.
Do not invent a value. Continue the available behavior and retain a warning through
existing diagnostic logging where available, identifying the harness, operation and
affected field without dumping field values, message content or credentials.
Do not print nonfatal warnings in normal command output. Preserve existing structured
JSON warning fields and optional verbose diagnostics. For read-only commands and
previews, suppress normal warning output without creating or modifying a log.
Do not add a logging service, global log, new CLI option or environment variable. Diagnostic native
release metadata is one example of nonessential data.

For an interactive `run` (including resume), Git Harness MUST append its Python
warnings and diagnostic stderr to `target.runtime_directory / "diagnostics.log"`
while preparing and owning the native TUI. Compute the directory from the already
resolved registration target, including configured directory/file names and an
explicit registration-file path. Document this path. Keep the file readable
during and after the run; append without truncating earlier diagnostics. Use the
existing private runtime-directory/file permissions. No new CLI option,
environment variable, logging service, rotation or retention mechanism is added.

Apply this Python diagnostic boundary in Core and the separately executed Claude
owned-launch helper. Preserve guarded entry/arguments and all ownership checks.
Do not redirect the parent OS fd2 or native TUI stdin/stdout/stderr, change
terminal behavior, filter diagnostics or weaken input/readiness assertions.
For the owned Codex `app-server` backend only, route its stderr to the same
already-open target diagnostics file instead of discarding it. Keep backend
stdin/stdout, TUI I/O, process ownership and lifecycle unchanged. This retains
native diagnostic output under the native logging settings; Git Harness does
not sanitize that stream or publish it. Direct native file-descriptor writes
follow native I/O behavior and are not covered by the Python deferred-write-loss
detection below. Nonfatal Git Harness warnings from `run --print` and other
ordinary CLI commands follow the quiet-warning policy above; actual command
errors remain visible on stderr. Read-only behavior is unchanged. Native TUI
output is not filtered. The file does not become canonical conversation history.

Open the diagnostic file before preparation and before the helper starts its
native child. If it cannot be opened, report a clear command-scoped error naming
the path through existing stderr handling, return failure1 and do not start that
native child. After a successful open, the same deferred policy applies to every
write/flush failure, including preparation before spawn, the native lifetime and
final flush. Such a failure MUST NOT escape from a warning into decoding/probe/
admission logic, prevent the existing launch sequence, inject fallback text into
the active TUI, or stop the native session. Remember the I/O failure without
buffering or retry infrastructure; when the command completes, after any started
native lifetime and original cleanup end, report the diagnostic-file failure
through the existing command-error route. If another failure prevents native
startup, retain that failure and report the diagnostic loss at command completion.
Preserve an existing nonzero command status; otherwise return failure1 rather
than success. Preserve history/cleanup errors and original ownership semantics.

A field is essential only when the requested operation cannot determine its
recipient, perform its action or interpret/preserve its required data without it.
When such data is missing or unusable and no already supported verified source
supplies it, end only that CLI command with a clear error explaining the missing
data and affected operation. Do not crash the harness/session, stop unrelated
workers or report that the requested operation succeeded. This supersedes the
initial owner suggestion to skip an impossible operation with a warning.

This tolerance concerns evolving native fields. It does not authorize guessed
recipients, fabricated ownership/admission, unsafe terminal input, silent loss of
required conversation content, changed sealed prefixes or retry after possible
message admission. Preserve internal Git Harness format checks and actual
operation-critical identity/history checks; do not classify all fields of a
native payload as essential merely because an older schema listed them.
Removing release pins does not authorize new protocol modes or transports.

Internal protocol/schema/codec format versions, history-prefix integrity,
source/cursor proofs and deterministic identifiers/socket names remain in force.
Generated hook/plugin callback invocations follow FEATURE-006 R1: no installed
Git Harness release, package origin/digest or resource-byte binding may gate a
hook call. Existing non-hook owned-launch helper validation is outside this
change. Do not reintroduce native application release pins. Preserve existing readable internal formats; do not add a history
migration for this correction. Record native release provenance when available
without inventing an old release value.
