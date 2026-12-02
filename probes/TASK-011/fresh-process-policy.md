# TASK-011 conservative fresh-process integration policy — proposal

Scope: source/policy review alongside the authorized private presentation parser.
No launch default, new native mode, optional004 activation support, hook protocol,
broker or public capability is approved or implemented by this document.

## Ordinary registration candidate

1. Keep ordinary Codex launch semantics. Where an actual fresh TUI process and
   native SID/version/cwd are independently verified, use the existing legacy
   RuntimeOwner process/birth and one fixed SID/target. Reuse session.register;
   do not change common owner fields or invent a native generation field.
2. Core already passes exact registration_path separately from cwd. An owning
   adapter may copy that canonical file into its private child environment via
   existing identity_environment cleaning. Invalid/conflicting selection refuses,
   never falls back to a guessed default path. Ordinary native startup without
   that handoff retains configured DIR/FILE resolution. The fixture dummy keys
   are not production selection or ownership evidence.
3. A fresh empty target needs no predecessor proof or prepare-time handoff gate.
   Preserve the existing Core launch/owner validation where Core already applies
   it; do not add a requirement that an old registration/launch receipt exist
   before a first registration. Native identity and fixed target validation remain.
4. One confirmed live TUI/SID registration keeps its label. Refuse replacement by
   another SID while that owner lives under the existing conservative guard.
   The optional same-process replacement contract is not enabled for Codex.
5. Terminal routing checks the exact registered TUI process/birth/foreground pane
   and current native SID plus supported prompt/input state. A different displayed
   SID is unknown for that registered terminal target; never inject into the other
   conversation. Returning to A in A-B-A is not a fresh activation or label proof.
   If the original native/runtime relation is unprovable, retain unknown/refusal.
6. A genuinely new process for saved SID may obtain a fresh label only through
   existing registration/run and native-backend inactivity rules. An old process
   dying is not universal proof no managed backend/replacement exists. No new
   arbitrary client census or predecessor rule is proposed.

## Mode evidence and defaults

- Explicit user-started --no-daemon sessions have observed direct TUI hook parent
  and caller snapshot for separate-process new/resume. Recognizing that verified
  context does not require changing a default, but does not prove arbitrary
  same-process backend reentry or terminal safety.
- Ordinary managed mode was observed with new daemon100 below TUI48. That one
  controlled ancestry is not general proof for a reused/reparented daemon. A
  daemon PID, sticky environment or loaded-thread list cannot select a later Core
  TUI/target. Unproved managed association remains unsupported/unknown.
- Exact backend-directed native queue is a separate possible route. It needs
  registered owner/backend/SID/current reachability/admission checks, not a
  universal foreground-terminal or empty-composer prerequisite. Embedded queue
  remains source-unsupported; do not write through a separate server.
- Do not silently append --no-daemon, introduce a public mode option, force native
  display settings, or reinterpret owner approval of a probe as a default change.
  Any substantial mode/default proposal needs manager/reviewer/owner workflow.

## Unpaired End policy

Native End supplies SID/cwd/path/reason, not the original Core label/receipt.
Absent an independently paired immutable captured owner, automatic End **refuses
all registration/history/worker mutations**. It does not read today's descriptor
and call that the old callback's label. PID+SID or the current footer does not pair
an old callback after same-process A-B-A.

The helper's cleanup sequence must still reach its stop step after sync failure:
if binding is unpaired, both operations report uncertainty/refusal. In particular,
never invoke the unguarded user-stop path or stop_workers(expected_owner=None) as
an automatic fallback. With a genuinely captured exact original tuple, use the
existing expected_owner/expected_source/agent_id/session_id checks and native
budget. Capturing that tuple for real End is a remaining proof gate, not a new
protocol approved here.

Explicit user stop and stop --gc remain the approved cleanup/reconciliation
fallback. They do not accept automatic lifecycle cleanup, and no native process
is killed by user stop. TASK011 automatic lifecycle acceptance remains open.

## Private parser boundary and next concrete work

The private terminal component consumes existing ProbeRequest.expected_input
(None/empty or exact visible post-paste text), plain/styled frame and cursor/pane
geometry. Its positive result is only a matching visible line, never safe_terminal
or native availability. Exact native process/SID ownership, active modal and whole
composer/attachment state remain independent integration checks.

Retained captures already demonstrate Ready with a nonempty draft and narrow
full-SID loss. The restored-width snapshot additionally has cursor metadata row21
but visible composer row30; conservative parsing rejects it rather than inventing
atomic snapshot coherence. Actual safe capture collection is still a caller gate.

Implement/verify that private parser now; review this process/End policy before
any public adapter, mode or lifecycle change. Configuration/history components may
progress independently under approved preservation/origin/cursor/writer contracts.
No further native campaign or prompt matrix is authorized by this proposal.
