# TASK-011 minimal integration proposal — source only

Recommendation: retain current product behavior and defaults. The verified fresh
embedded TUI route supplies process and caller-environment facts, but does not yet
supply a current active-SID probe or immutable same-process callback identity.
Changing launch mode alone would not complete the adapter. No new broker, common
API, runtime dependency or generation framework is proposed.

Inputs: current FEATURE002 R1-R5, FEATURE003 R1-R3, FEATURE005 R4-R5, FEATURE006
R1/R3/R4/R6, FEATURE007 R1-R3; approved CHANGE004 D1/D4 is optional, not inferred
native support. Evidence249c4f3 is two explicit embedded observations; installed
readonly managed RPC1fd8b16 is separately assessed. TASK011/018 remain incomplete.

## 1. Usable facts and pieces

| Piece | Verified basis | Permitted use / remaining limit |
|---|---|---|
| Embedded hook process | Both Start/End directly parented by exact TUI PID/birth/pinned executable | Candidate legacy RuntimeOwner for that process; not per-backend generation or active view |
| Caller snapshot | Each new/resume TUI preserves its own two fixture values in both callbacks | Can implement private selected-file transport; fixture values are not actual Core handoff proof |
| Fresh-process resume | Two PIDs, one SID, native prefix/context frozen assertions, normal exits | Establishes this native route; not same-TUI A-B-A or integrated Core run |
| Managed readonly API | Installed exact peer/version/home/SID/cwd/path/loaded/status/direct-input metadata verified | Metadata access only; daemon/loaded thread is not a particular TUI activation |
| Native queue | Prior managed idle-wake/busy receipts; embedded source rejects no-daemon queue | Managed admission still needs integrated owner/preflight/receipt checks; embedded native send unsupported |
| Native history | Existing MIT Codex codec/storage and isolated native resume evidence | Reuse them; bind captured origin/cursor and independent writer state before public read/write routing |
| Configuration | Common resource-edit/invocation guard and selective merge requirements exist | Python-owned fragments/helper can reuse these; project/nested discovery and installed behavior still require checks |

No native execution or product edit is authorized by this proposal. It reports the
minimum candidate and actual gaps for manager assessment.

## 2. Exact Core run / hook candidate

Existing common interfaces suffice for a fresh-process candidate:

1. Core already resolves Target.path and launch cwd independently. launch.py
   passes both in LaunchRequest, strips declared adapter-owned identity using
   clean_environment, and retains launch.json parent/child evidence.
2. Codex launch can copy the child environment and set one private canonical file
   value from registration_path, declared in identity_environment. Reuse the
   accepted OpenCode selected_file validation pattern; no public environment alias,
   new handoff file, cwd suffix completion or parent-environment mutation.
3. Startup helper consumes that exact selected file. Invalid/conflicting input
   refuses registration, never defaults to cwd. Without Core selection, ordinary
   supported startup retains configured DIR/FILE target resolution. It must not
   assume the selected target's cwd is a native origin or config discovery root.
4. Discover validates native hook SID/cwd/transcript fields and actual native
   parent executable/version/PID/birth. For an embedded-only candidate, verify the
   native mode too; never classify an old managed daemon as the newly launched TUI.
   Native invocation provenance and current identity are separate checks.
5. Reuse session.register, its target lock, final Core label and owners.json.
   _launch_handoff requires native owner descent from the recorded live Core
   child/parent. Validate that handoff where supplied, including first launch;
   private selected-file text alone is not ownership evidence. Preserve the
   existing launch-intent retirement/error behavior; do not weaken common guards.
6. Capture the returned exact label, process identity, runtime_id, SID, fixed
   target and native origin in adapter-owned local runtime evidence for later
   callbacks. A label is not an authentication token. Repeated init may reuse it
   only after the same verified runtime, not merely the same SID/PID, is established.
7. A real End invocation captures its own exact original tuple before waiting,
   sync or cleanup. Reuse synchronize(SyncRequest expected_owner/expected_source)
   and stop_workers(expected_owner/agent_id/session_id), within the native3s cap;
   always attempt stop even if sync fails. Never reread today's descriptor to
   invent the old callback's label. No detached helper or background broker.

Steps4/6/7 are a candidate, not completed authority. The current native schema
has no paired generation field. A proposed local receipt keyed only by PID+SID
would still be insufficient for same-process reentry; this proposal does not
approve such a receipt or a new callback protocol.

Source trace: works/src/git_harness/{launch.py,session.py,history.py,processes.py,
invocation.py}; harnesses/opencode/launch.py shows existing exact file transport;
harnesses/base.py owns LaunchRequest and Capabilities. No common change requested.

## 3. Active SID and A-B-A: concrete blocker to public liveness

Native cached tui/app/session_lifecycle.rs explicitly implements thread switches,
resumes, replay-only views and ChatWidget replacement in one process. Cached
core/session/session.rs queues SessionStart; prior native-unload/native-view-turn
observations show Start is lazy until a turn and cannot prove a backend lifetime.
SessionEnd may be delayed until teardown. Neither event stream proves every
visible input-target switch.

Concrete failure if PID/SID were generalized:

- A registers with owner(TUI PID,birth,runtime_id-A), labelA.
- TUI selects B. Legacy register correctly refuses replacing a different live A.
  That leaves descriptor A; it does not prove TUI input still targets A. Waiting
  for B's lazy Start or A's delayed End leaves an unproved interval.
- TUI returns to A in the same process. If runtime_id is derived only from PID/SID,
  repeated init looks identical and preserves labelA. A delayed old-A callback
  with that same tuple could then stop new-A workers. A-B-A is not idempotent init
  merely because the OS process and native UUID match.

This is why "same-TUI switches unsupported" must be enforced by probe/admission,
not just documented or implemented as a rejected B init. A private latest-SID
file updated by Start/End cannot close those lazy/delayed intervals. A current
writer lock or loaded/list result cannot revive the falsified inode identity or
establish the foreground input target.

For this embedded terminal-route candidate, until a supported current-SID
attestation exists: probe unknown, safe_queue=false, safe_terminal=false; no
terminal submission to the stale target. A separately verified backend-directed
native queue needs its exact registered backend/SID/owner/admission checks; it
does not acquire a universal foreground-TUI or composer requirement.
Core delivery and trigger gates already defer unknown availability. Do not claim
unavailability/inactivity of a logical backend from loss of its foreground view.
Do not advertise discovery/probe/lifecycle support that cannot maintain this rule.

## 4. Probe, delivery and history boundaries

FEATURE002 R5 / FEATURE003 R2-R3 require more than process/pane existence. tmux.py
already proves foreground TTY ownership and bracketed paste; adapter probe must
also attest exact native active SID, idle text prompt/approval state and expected
input (empty before paste, exact message after paste). Completion OSC bytes in an
old transcript are not a live prompt/input-buffer attestation.

For embedded mode, actual control socket is absent and cached connection code
rejects remote connection. Native queue explicitly refuses this mode. Return
unsupported for native send; permit shared tmux fallback only after the full
native probe is independently verified. If the probe is unknown, deliver returns
uncertain/deferred before send/fallback. No queue through a separate server and no
implicit resume. Busy or waiting input stays deferred without verified safe queue.

History keeps its existing native codec/storage. Integration must retain exact
CODEX_HOME/native rollout origin across callers and checkpoints; ambient caller
HOME/CODEX_HOME must not silently redirect an old reference. Existing opaque
history_context/private runtime evidence are available boundaries; exact origin
binding and cursor/projection round-trip still need implementation/verification.
Probe inactivity for run/sync also needs independent known-backend/replacement
proof under FEATURE005 R5. TUI death alone is not general managed-server inactivity;
view revocation is not writer revocation. No arbitrary client census is requested.

Configuration remains local .codex/hooks.json selective Python fragment merge,
installed version/origin/source guard, no JSON template or trust bypass. Current
embedded probe configured fresh CODEX_HOME/hooks.json; that is not a project or
nested-discovery acceptance. Test normal repo and required nested directories,
preservation/idempotence/upgrade/dry-run and actual native consent before claims.

## 5. Mode/default decision and smallest next step

No owner decision is needed to reuse approved Codex-local readonly/history code,
implement ordinary validated fragment merge within TASK011 scope, or use existing
private child selection/legacy guard interfaces. The current manager restriction
still forbids product edits during this source-only assessment.

Making every git-harness run --harness codex silently choose --no-daemon would
change the native execution route: shared-server attachment, native queue and
reachability behavior differ. A new public mode option or mandatory configuration
policy is likewise not approved merely by these observations. Manager should
coordinate a concrete requirement decision and owner approval for a substantial
mode/default change before implementation. Do not invent a public option or read
an undeclared env switch to avoid that decision. Configuring ordinary hooks need
not and must not silently force a mode.

Existing user-started explicit embedded sessions could be recognized without
changing a default, but public integration remains conditional on active-SID,
callback, origin and prompt checks above. Managed mode remains metadata-capable;
its daemon environment snapshot cannot be treated as every later TUI's Core
selection and its daemon PID cannot identify a particular activation.

Recommended next source-only question: identify an existing pinned native TUI
interface, if any, that supplies current input-target SID and prompt state for
embedded mode, or a managed TUI association usable with already verified RPC.
Check that narrow source question before another experiment or a mode proposal.
If none is established, report the unsupported check/message/lifecycle path rather
than build a broker or declare TASK011 complete. Do not ask the owner to select a
mode as though that alone solves the remaining requirements.

A concrete integrated verification scope can follow only after that feasibility
and mode assessment: exact custom selected file/default/nested launch cases,
new/resume labels and immutable delayed-old callback refusal, A-B-A/switch-safe
unknown controls, known writer exclusion and proven terminal admission if used.
These are traced task/spec gaps, not authorization for a new native campaign.
