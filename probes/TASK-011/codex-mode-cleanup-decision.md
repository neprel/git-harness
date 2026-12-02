# TASK-011 concrete mode and cleanup decision for manager/owner

Prepared implementation boundary, not approval or a specification change.
Public Codex Adapter/defaults remain unchanged. Product candidate `a7ba0dc` is
private and requires native integration proof before public support.

| Context | Evidence and implemented candidate | Still unsupported/unproved |
| --- | --- | --- |
| Ordinary managed TUI | One controlled new daemon ancestry observed; readonly RPC component verified separately | General fresh/reused daemon to exact invoking TUI/Core target association |
| Explicit user `codex --no-daemon ...` | Reviewed installed native new/resume proof verifies production selected key, direct TUI parent/rollout and real Core registration | Manual init; other platforms/builds/argument forms; automatic lifecycle/delivery |
| Embedded native queue | Pinned native source rejects this local mode | Idle/busy native queue delivery; cannot infer support from managed queue |
| Embedded terminal route | Reviewed full SID/known draft observation and private presentation parser | Foreground process/whole-composer/modal/attachment safety, coherent capture and postpaste validation; no public safe_terminal |
| Native End | Actual two-view native End reaches both guards/refuses mutation; Core bytes unchanged | Original immutable Core receipt pairing and guaranteed automatic worker cleanup |

## Smallest possible launch change, only if separately approved

The concrete candidate would add **one fixed `--no-daemon` argument to Codex
launches created by Git Harness**, including `codex --no-daemon resume ID`, while
copying Core's canonical selected file into its private child environment. It
would not add a broker, new common API, native generation field, process census,
new dependency or extra mode option. Direct user launches would retain their own
native choice. This changes the launch mode chosen by Git Harness and therefore
requires manager/reviewer/owner decision **before** public launch implementation.
It is not implemented or implied by owner approval of embedded test probes.

Benefit: the observed embedded process owns the actual hook snapshot and in-process
backend; it avoids the unresolved reused-daemon/TUI association. Cost: native local
queue is unsupported; delivery still needs verified terminal safety. Fresh-process
registration cannot establish same-process conversation generations or pair old
End callbacks after A-B-A. Explicit user stop/stop --gc would remain the cleanup
fallback until original-owner End pairing is actually proved. This fallback does
not meet the task's automatic lifecycle acceptance by itself.

Recommended present decision: retain current defaults/public unsupported status
while independently checking the private installed helper and terminal/history
requirements. A mode approval alone would not accept automatic lifecycle,
delivery, supported capabilities or TASK-011. If the owner later approves this
fixed launch choice, record its precise scope through the existing substantial
change workflow and retain the remaining proof gates; no additional framework
is needed to make that decision concrete.

## Current source-choice update

Installed embedded helper proof0fd8218 is independently scoped supported; End
refusal still does not complete automatic cleanup. Private owned-pane b3fce6f
remains UNKNOWN and is frozen, not a usable delivery route.

Managed native queue wake was already verified separately and does not require
foreground/composer. managed-routing-choice.md records why inline -c hooks and
existing per-client remote socket controls do not alone carry arbitrary selected
Core files through a reused backend. The manager-requested smallest alternative
is detailed below: one foreground helper supervising a fresh
native app-server private Unix endpoint plus native TUI --remote, startup-captured
receipt and native queue. Source-supported option only; no implementation/native/
default/mode approval or new common API. It needs source review and owner decision
before any substantial launch behavior change.

## Concrete smallest owned-native option for source review

SOURCE ONLY. No code/service/mode is implemented or approved. For Git Harness Codex launches,
one foreground adapter helper would supervise exactly two native children:

```
codex app-server --listen unix:///PRIVATE-RUN-DIRECTORY/control.sock
codex --remote unix:///PRIVATE-RUN-DIRECTORY/control.sock [resume SID]
```

Use the existing installed invocation guard/LaunchPlan for that one foreground
helper, preserve actual CODEX_HOME, cwd, user hooks/config/history and Core's
canonical registration file. No home clone, extra common API, public mode flag,
custom broker or persistent central daemon. A private endpoint is scoped to this
run. Backend inherits the selected-file environment; TUI connects only after exact
native executable/PID/birth/socket peer/version/home validation. Native server
output must not enter the foreground TUI. Native TUI retains terminal/group/I/O;
backend can have its own owned process group to separate terminal interrupts.

**Why source supports considering it:** main.rs577-602 and transport/mod.rs123-155
support the explicit native listen path. TUI lib.rs1054-1097 and
app_server_connection.rs use an explicit connector without embedded fallback.
The standalone server should omit --managed-daemon: app-server/lib.rs1002-1008/
1052-1081 condition managed settings/recovery behavior on that flag. Unix socket
mode installs a signal handler (815-817); first SIGTERM enters drain (226-238), and
non-forced exit drains connection/background work and shutdown_threads (1361-1376).
These are inspected source facts, not proof this exact native composition works.

**Register before the first idle message:** native SessionStart is lazy; waiting
for that hook alone cannot meet idle launch registration. The supervisor would
instead wait, without inference, for the TUI's native thread/start or resume to
create/attach its root. TUI app_server_session.rs880-917 and
app/session_lifecycle.rs1043-1110 create the thread before its initial message.
On this fresh owned backend, require exactly one loaded direct-input root for the
expected cwd (and exact requested SID on resume), with peer/home/version checked;
ambiguity refuses. Native loaded-list/read behavior at a truly idle initial TUI
must be proved. Do not create a separate thread or submit an initialization prompt
just to obtain an ID, and do not weaken a missing lazy-Start receipt into a guess.

**Original receipt and Core proof:** using that verified root, call existing
session.register(return_receipt=True) with the known selected Target, native
backend PID/birth/SID and socket endpoint. Capture its returned Core receipt and
fixed RuntimeOwner once during startup. No new hook IPC or receipt registry is
needed. Current Core persists the native `socket` field (session.py740-744);
_launch_handoff accepts an owner descending from its recorded foreground child
(400-462). The supervisor/backend ancestry fits that design; keep existing lease,
parent/child proof, predecessor native probe, intent retirement and CAS unchanged.
Normal user hooks remain preserved; unpaired native End still cannot supply this
receipt and must never be treated as a finalizer authority. Do not broaden the
embedded helper's argv guard to pretend the standalone backend is embedded.

**Delivery:** existing native thread/queue/add with exact SID/text/client-message ID,
using the proved existing private endpoint/peer and loaded/root/activity facts.
No foreground/composer prerequisite. Extend only the adapter's native queue client
and uncertain-outcome handling; do not launch a backend during send/check. Earlier
managed native idle/busy wake is supporting evidence, not acceptance of this exact
custom-endpoint mode or a substitute for its actual admission/processing test.

**Finally:** use only that startup-captured Target/SID/Core label/RuntimeOwner.
Attempt final history sync with captured home/origin and expected_owner/source/
require_owner, always attempt targeted worker stop with the same tuple if sync
fails, then bounded cleanup of only owned native children/endpoint. Native drain
versus final checkpoint ordering must be verified; do not claim a forced exit
flushed history. Existing history._sync_guard1713-1743 and stop_workers641-692
compare original tuple/label, including after backend exit, and refuse newer owners.
Never read today's label in finally to repair a missing receipt; never call
unguarded user stop or managed global daemon stop. No successful cleanup claim
without receipt, no silent retry after unknown admission/startup or forced cleanup.

**Writer/history and limitations:** keep current offline-prelaunch materialization,
known-source inactivity checks and captured actual home, not a clone. Server's
home startup lock is dropped after listen (app-server/lib.rs666-670/863), so it is
not a lifetime writer exclusion. Native resume acquires its thread writer lock
(thread-store/local/live_writer.rs75-84), but actual same-SID/conflicting-writer
behavior for this mode still needs proof. Do not infer global native absence from
one dead backend or add a universal census. Legacy one-SID-per-live-owner behavior
stays: other conversation/reload may refuse, return-A is not a fresh epoch. A
supervisor killed before finally cannot be assumed to clean up; orphan/error
limitations and bounded native-child behavior must be tested and stated.

**Decision and finite future proof:** this costs two native children and one small
foreground supervisor/endpoint lifecycle. It avoids the unproved embedded terminal
admission path, frozen reused-daemon selection and unpaired End authority. It is
a substantial launch-mode choice: source/independent review and owner approval
precede implementation. Then one concrete installed-source objective must cover
idle-before-first-turn registration/no inference, actual selected file/Core child
proof, exact native RPC/queue idle+busy, new/resume history, receipt capture/stale
owner/final-sync-failure→stop and bounded normal/error native cleanup. No native
execution, implementation, mode/default/capability or safety waiver is authorized
by this source option. Upstream blobs/licenses: managed-routing-source/manifest.json.

## D1 concrete minimum selected before owner decision: reuse private owner proofs

Choose **B: extend the existing descriptor-keyed private owners.json entry**.
NativeSession and every public adapter request/method remain unchanged. No new
Target field, Codex locator file, target lookup API, registry or authority source.
The required change is neutral persistence/restoration of the existing opaque
history_context and actual launch_directory, with its exact original binding.

### Exact private fields and bounded retention

An owner-proof entry keeps its existing boot/owner/activation fields and may add
one optional `native_contexts` object. It has at most one slot per harness whose
last saved SID still appears in the current public descriptor. Example shape:

```
proofs[digest(current_descriptor)] = {
  ...existing proof...,
  "native_contexts": {
    "codex": {
      "target": "/canonical/selected/agent.json",
      "descriptor": { ...original published Core descriptor... },
      "boot": original_core_boot_proof,
      "owner": original_runtime_owner,
      "launch_directory": "/actual/native/cwd",
      "history_context": "existing opaque adapter-owned value"
    }
  }
}
```

The original descriptor supplies harness, SID, Core label and existing endpoints
(including codex.socket); do not duplicate them as new independent fields. Its
harness must match the slot key; its SID must match that harness's saved SID in
the currently selected descriptor. Target/cwd are canonical absolute paths. Owner
label/tuple/boot must agree with the original descriptor/proof captured by Core.
The opaque value remains parsed only by its adapter; Codex already encodes actual
home/SID/cwd/version. No transcript, auth or projection data is newly invented.
Absent optional metadata stays absent. New public schema remains only the already
proposed codex.socket; the context object is private local proof metadata.

Publication must be anchored in the CURRENT descriptor's proof, not discovered by
scanning every historical digest. Under the existing registration mutation lock:

1. Read the exact prior selected descriptor and its matching proof. Copy context
   slots only from that committed pair, retaining those saved SIDs still present
   in the new descriptor. Do not import unselected/orphan staged proof entries.
2. For a verified incoming NativeSession with opaque context, capture final Core
   descriptor/label, original boot/RuntimeOwner, actual native cwd and canonical
   Target. If the selected incoming session has no verified context, do not carry
   an old same-harness slot forward as if it belonged to this new owner.
3. Write the new proof plus slots before the existing atomic descriptor publication,
   using the existing proof/intent/CAS ordering. Repeated identical registration
   may populate missing metadata only from the same verified current owner.

Thus a crash before publication leaves metadata unreachable through the still-old
current descriptor. Subsequent registrations carry only the old committed pair;
an unpublished new proof never becomes a former-history locator. Existing proof
entry pruning can remain: each new selected proof carries the few saved-source
slots. This survives Codex→other→third harness without index.json or codex.socket
in the new public descriptor, without retaining every past receipt/epoch.

### Concrete code points and validation

- session.register legacy proof construction/write (currently609-640): construct
  this optional block once final label exists, before descriptor publication.
- activation.register_locked/_publish intent proof construction/write: carry the
  same committed slots across registration by an enrolled *other* harness. Include
  the metadata in the existing intent proof digest before intent publication;
  never mutate it after sealing the intent. Optional004 ownership rules unchanged.
- session.native_session: read only the exact current descriptor-keyed proof;
  validate matching target/source/original-owner binding, then reconstruct actual
  cwd and opaque context for its selected source. Do not replace a missing or
  invalid selected owner/enrollment with context-derived authority.
- session.retained_native_sessions: restore former saved-SID read/writer references
  from the current proof's validated slots after public socket removal. Preserve
  all existing enrolled references and distinct writer checks; do not select an
  arbitrary old proof by SID or discard an enrolled reference in favor of metadata.
- history._Synchronization.native/captured: handle these legacy retained locators
  without assuming every entry has enrollment; keep non-None proof context when a
  checkpoint has no context. Contradictory provided checkpoint/proof contexts fail,
  never fall back to ambient home or replace the bound source/cwd.
- launch.guard source-candidate construction: reuse the validated retained locator
  for its saved SID/cwd/context instead of constructing a second contextless
  NativeSession from caller Target.cwd. Check every distinct required reference.
  LaunchPlan cwd validation, parent/child proof, native inactivity, lease and CAS
  predicates remain unchanged. Codex launch already receives registration_path;
  no extra neutral path plumbing is needed to obtain the chosen Target.

Restoring a data locator must not restore current liveness or optional activation.
Boot mismatch/dead process remains exactly as current owner_from_entry reports;
old metadata cannot grant probe/send/register/stop authority. Read-only historical
routing validates the captured tuple as original metadata plus actual native
SID/cwd/version bytes; unknown binding or missing context returns uncertainty.
Malformed context is not permission to try caller HOME or a surviving socket.

### Why this is the minimum complete route

A per-Target Codex file would still lack Target.path at reconstructed adapter
calls, and actual cwd would still be overwritten by the caller's alias hint.
Prewriting its final descriptor/owner binding would additionally require exposing
Core's not-yet-published label or adding another publication callback. B uses
fields/Target/final label already present under Core's existing atomic boundary.
A lone extra context beside one old proof is insufficient because legacy pruning
and public socket clearing lose that proof after subsequent switches; the bounded
carry-forward slots above are necessary for the demonstrated no-checkpoint case.
It does not force history enablement or create index.json when history is disabled.

Before support: prove no-index first/final-sync failure, backend death plus unrelated
caller HOME, three harness switches/public socket removal, alias cwd different from
actual captured cwd, wrong descriptor/owner/SID/target and missing/contradictory
context, staged-proof-before-publication crash, enrolled-other-harness transition
and unchanged native writer/owner/CAS guards. These are concrete regression/native
proof cases for this selected delta, not permission to add more future fields.
No implementation or persistence is added until the concrete change is approved.

D1 source-check clarification: the slot has exactly the six serialized keys shown
above: target, descriptor, boot, owner, launch_directory, history_context. Map key
plus original descriptor supply harness/SID/endpoints; no duplicate fields or
future profile fields. Common owner_from_entry/registered_owner and explicit
stop/stop --gc must keep ignoring locator metadata. Validate it only for context
publication/restoration; corrupt/missing origin may fail history recovery but must
not add a new origin requirement to explicit user stop or original-receipt worker
stop. Restoring context never sets owner/enrollment from it as current authority.
