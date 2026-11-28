# CHANGE-008: Own native Codex server and TUI for each run

Status: proposed; reviewer verification and owner approval pending.
No implementation authorization. Manager: manager/1. Reviewer: reviewer/1.
Related work: TASK-011. Date: 2026-11-29.

## Problem and source basis

FEATURE-007 requires verified registration, delivery, resume and hooks through the
common interfaces. The pinned managed daemon's hook environment does not provide
a verified per-launch selected-file channel; client hooks overrides are not
forwarded through the inspected TUI path. Explicit --no-daemon gives verified
process-bound hooks, but its native queue is unsupported. The inspected terminal
presentation does not establish safe input, so it is not a delivery substitute.

The native executable already supports both commands below. Source assessment
supports considering them together, not a claim of integrated native acceptance:

```
codex app-server --listen unix:///PRIVATE-RUN-DIRECTORY/control.sock
codex --remote unix:///PRIVATE-RUN-DIRECTORY/control.sock [resume SID]
```

Concrete source proposal: probes/TASK-011/codex-mode-cleanup-decision.md.
Native routing sources: probes/TASK-011/managed-routing-choice.md and its
managed-routing-source/manifest.json. Independent assessments are recorded in
probes/TASK-011/terminal-review/review.md and embedded-review/assessment.md.
Existing reviewed RPC, history, installed-hook and registration components remain
reusable; no native composition proof is claimed yet.

## Proposed launch behavior

For Codex launches made by Git Harness, the existing LaunchPlan invokes one small
foreground adapter helper. It owns exactly two native children: the native
app-server at a private per-run Unix endpoint and the native TUI connected to it.
The helper is not a daemon or broker and implements no replacement RPC protocol.
Use existing command arrays, installed invocation guard, launch directory,
canonical registration_path and child environment. Keep native logic inside the
Codex package; no new common adapter operation or public mode option.

Preserve the actual user-selected CODEX_HOME, configuration, hooks and native
history. Do not clone home, stop a global daemon, overwrite unrelated config or
bypass trust. The server receives this launch's exact selected-file context;
the native TUI retains interactive terminal I/O. Give server output a bounded
appropriate diagnostic destination, never inject it into the TUI input stream.
Startup and teardown are bounded; the user's interactive session is not given an
artificial total execution deadline.

Keep existing Core prelaunch history/writer checks, launch lease, parent/child
proof, intent retirement and final comparisons. The registered native server must
be a positively verified descendant of this run's foreground child. Do not widen
the existing embedded argv guard to accept arbitrary or reused managed daemons.
Direct user-native launches retain their own native mode and documented support.

## Registration and native delivery

Register before the first user/model turn. On the fresh owned endpoint, verify
native executable, process birth, peer, version/home and exactly one loaded
direct-input root with expected cwd and requested SID on resume. Ambiguity refuses;
do not create another thread or send an initialization prompt to manufacture ID.
Call the existing registration service and capture its returned original receipt
once. Existing native SessionStart may remain idempotent; its lazy timing is not
the bootstrap proof. A fresh process/resume gets the normal new owner label.

Explicitly permit optional codex.socket in the current registration schema for
this verified native Unix endpoint, using the existing Core socket persistence.
The endpoint is routing data, not authority; probe and send must verify the exact
native owner and session independently and must not start a server. No current
TUI composer proof is needed for backend-directed queue delivery.

Use the existing native thread queue API with exact SID/text and its actual
admission receipt. Verify idle wake and busy queue on this composition; earlier
managed-mode evidence alone is not acceptance. Preserve uncertain admission and
no retry/fallback after possible admission. Do not enable terminal fallback on
the basis of the private visible-input parser.

## Original-owner finalization and history

On foreground TUI termination or launch failure, use only the startup-captured
Target, SID, Core label and RuntimeOwner. Attempt guarded final history sync and
always attempt guarded worker stop if sync fails. Never reconstruct the original
receipt from the current descriptor during cleanup, and never call unguarded
user stop as a callback fallback. Unpaired native SessionEnd remains unable to
invent cleanup authority. The helper's own original receipt supplies finalization.

Boundedly drain/terminate only the owned native children and clean only their
verified endpoint after exit. Verify final checkpoint/drain ordering; a forced
exit is not proof of a successful flush. Missing receipt, uncertain cleanup,
interruptions and helper crashes must have explicit outcomes. Manual stop/--gc
remain available; do not claim finally runs after an unhandled process kill.

Reuse accepted native history/storage code, captured home and existing opaque
history_context/prefix receipts. An RPC endpoint is not proof that a native file
has no other writer; keep required known-writer checks and native writer locking.
Do not add a global process census or infer origin from unrelated caller settings.
If a necessary cold/bare-descriptor origin input cannot be recovered with existing
context, identify the exact missing data before adding any persisted fields.

The legacy one-SID-per-live-owner rule stays. Different live SID replacement
remains refused; returning to a SID is not a fresh optional activation epoch.
This proposal does not enable the optional CHANGE-004 activation contract for
Codex or grant unpaired hooks authority over same-process reentry.

## Verification and completion

After approval, implement the minimal composition, review its source and then use
the existing pinned isolated Linux mock-provider foundation to verify:
- Idle registration before inference, exact selected file including same-cwd file
  choices, Core child proof and fresh-process resume with saved context.
- Actual private-endpoint idle wake/busy queue, exact admission and uncertainty;
  no startup during probe/send and no terminal injection.
- Native import/readback, writer conflict, same saved/restored SID/prefix and a
  new turn whose fixed provider request includes the earlier context.
- Original-receipt cleanup, changed/newer owner refusal, sync-failure-to-stop
  behavior, normal native drain and bounded startup/error/interrupt cleanup.
- Existing portable/build/package gates, installed resources/config preservation
  and promoted reusable native tests for supported behavior.

No real subscriptions/tokens are used. No new dependency, custom daemon,
generation framework or common startup interface is authorized. macOS and all
cross-harness routes retain their separate verification requirements; this change
does not by itself accept TASK-011. After related implementation and independent
acceptance, synchronize current specifications and archive the same identifier.

## Review and approval record

Source-level feasibility is assessed in the reports above. This concrete change
awaits reviewer verification and explicit owner approval before implementation.

### CURRENT independent review — reviewer/1, 2026-11-29

Verdict: ready for explicit owner decision on this scoped launch behavior.
Reviewed proposal content SHA256 before this review append:
`b3f407fc5b3e2fe58daa06de75c7551f51fdc10fb45cdf159d804ecaa363e505`.
This is source/design readiness, not owner approval, implementation authorization,
native acceptance or TASK-011 completion. Status above remains proposed.

The proposal provides a concrete usable alternative: one foreground run helper,
one owned native Unix server and one connected native TUI; pre-first-turn native
root bootstrap; existing Core register receipt frozen at startup; backend queue
with actual receipt; original-owner finalization. It reuses existing Core child,
lease, history and mutation checks. No persistent Git Harness service, common
operation, optional activation epoch, terminal parser expansion or extra runtime
dependency is introduced. No demonstrated cheaper already-verified complete route
or architectural contradiction blocks the owner decision. Explicit optional
codex.socket is a necessary specification delta to FEATURE-002's currently named
optional fields; generic Core persistence alone was not specification approval.

The following existing requirements/gates remain binding within this decision:

- Startup must actually establish the sole intended loaded root before inference,
  with exact peer/process/home/cwd/version and expected saved SID. Native lazy
  SessionStart is not a substitute. RegistrationReceipt contains descriptor and
  enrollment; compose the captured legacy owner from that returned label and the
  already verified native identity. Do not recover a receipt in finalization.
- Preserve actual config/home/trust, including Remote-mode cwd/permissions
  semantics. Public direct-native/manual paths retain explicit support limits.
  Endpoint routing does not grant owner or writer authority.
- Prove cold/bare-descriptor history access after server death and first/final
  checkpoint failure with unrelated caller HOME/CODEX_HOME. Existing context or
  checkpoint may suffice; test that exact route first. If not, identify the exact
  missing canonical-origin data and review the minimum Codex-local locator before
  adding fields. Missing/mismatched origin stays unknown. This proposal does not
  approve a generic persistence system or automatic ambient-home fallback. The
  earlier D1 source finding remains a concrete implementation gate, not a reason
  to invent storage before its actual cold-path test.
- Define and verify native drain/final-checkpoint ordering. Successful finalization
  must not claim final flush from a forced or uncertain exit. Stop still gets its
  guarded attempt after sync failure. SIGTERM may drain busy native work; bound
  startup/teardown and report uncertain/error outcomes without timing out the
  user's interactive session or silently stopping a global daemon.
- Keep known-writer/native lock checks before launch/import; a fresh endpoint or
  dead owned process is not global writer inactivity. Preserve changed-owner and
  old callback refusal, and do not add a universal client census/generation rule.

These clarify the proposal's stated verification conditions, not new product
features or authority. Exact implementation/source review and a specific pinned
mock-provider fixture preflight precede native execution after owner approval.
No additional prompt campaign or automatic native retry is authorized by this
review. Owner should be told that the route changes Git Harness Codex launches
from ordinary native mode to a per-run owned backend with bounded teardown; it
is not merely a hook configuration edit. No current-spec synchronization/archive
until related implementation is independently accepted. Root AGENTS.md, LICENSE
and peer product work were preserved; reviewer ran no native client for this review.
