# TASK-044 in-work independent assessment

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Candidate `f093d42b711200fe34f1ebd3d15f17c0765f3c8b`;
metadata `f5edd63e0bf0950ae44c2935528a92ac03425417`.
Approved CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`.

**Not ready for final submission or hosted candidate acceptance.** One concrete
source defect needs correction; the two original native gates remain unresolved.
This is the manager-requested in-work assessment, not task rejection/acceptance
or a lifecycle transition. TASK-044 stays work/developer/1.

Verified all 49 candidate hashes against frozen source, the exact source commit,
and all 435 product hashes in linux-r7-source.json. Inspected RESULTS.md,
HOSTED-PLAN.md, runtime/docs/mock changes and linked original/diagnostic receipts.
[Machine-readable findings](assessment.json).

## A1 — P1: live Codex path repair drops the history cursor

In `works/src/git_harness/harnesses/codex/runtime.py`, OwnedAdapter.read_history
locates a missing live rollout path through the existing verified peer, then
rebuilds `ReadHistoryRequest(native, budget.remaining())`. This drops the caller's
cursor and dry_run fields. In particular, storage.decode no longer receives the
previous physical prefix proof. This violates FEATURE-003 R6 and FEATURE-005
cursor/prefix preservation; it is not a compatibility choice.

The [ordinary-data reproducer](repro_codex_cursor.py) uses submitted fixtures,
with no native executable. It reads a valid cursor, changes only rollout header
release metadata inside the sealed prefix, and verifies direct storage correctly
refuses the old cursor. Calling the new live-path route with that same cursor
accepts the changed prefix instead. **One independent refusal control fails**
in 0.91s; [original pytest testcase/trace](codex-cursor-tests.xml).

Preserve the complete request when changing only session/path and remaining
timeout. Keep the original budget and all peer/root/index/header checks. Add a
cursor-bearing missing-path case, unchanged-prefix delta/repeat control and changed
prefix refusal. Do not weaken codecs or common history integrity to accommodate
the native index-publication delay. The dry_run flag must also be forwarded;
this assessment demonstrates prefix bypass, not an independent dry-run mutation.
Affected Codex/history-cycle candidate results need verification after correction.

## Original ordinary Claude exit: cause remains unproved

The original linux-r7-acceptance-claude.json/log records three tests with one
failure, at controller.py:971. That line observes a dead tmux pane and requires
pane_dead_status == 0. The report does **not** retain the actual numeric pane
exit, fresh-versus-resume phase, native child return code, finalizer result or
closed sync/stop failure reason. Available prior composer/metadata observations
show a verified idle scene, not the cause of a later nonzero exit.

The supervisor can return a native nonzero/signal-derived status, or return 1
after native exit0 if original-owner finalization was not clean. The retained
original facts cannot select between those paths. Do not label this a timeout,
ownership defect or harmless test race without the corresponding evidence.

The separate claude-exit-report.json and claude-finalize.jsonl show one diagnostic
case passing, with two native exit0/clean=true/receipt=true records. The diagnostic
patches the installed supervisor to add capture I/O and narrows execution to the
ordinary case. It does not reconstruct the original failing exit/order and cannot
erase that failure or qualify as unmodified-candidate acceptance.

Minimal next diagnosis: retain, from the same original failing operation, the
fresh/resume phase, numeric pane status, native child status, receipt-present and
clean flags, and a fixed error class/source-site/phase if sync or stop fails.
Keep original PID/birth/owner and timer exit facts when relevant. Use closed facts,
not user transcripts or arbitrary exception text. Inspect any already retained
original artifacts first. If they do not exist, prepare one scoped diagnostic
capture with the original confinement/budgets/assertions; do not rerun unchanged
until green, normalize statuses or extend timing bounds. No runtime fix is yet
justified by the current failure record alone.

## Original Antigravity delivery: current-render proof remains incomplete

The original R7 facts establish one watcher batch, one accepted send, zero CLI
errors, a written fixed provider response, live idle native state and successful
callbacks. They do not establish the required complete controlled assistant line.
The retained 40-row output-only current frame has a watch reply suffix such as
`H_NATIVE_REPLY`, but no exact WATCH_REPLY row; its idle reply is also missing
leading characters. The predicate correctly refuses a suffix. Timer had not
started, so this run says nothing about timer completion.

Diagnostic termination was performed after the blocked watcher observation.
Its subsequent native-exited assertion is an interruption artifact, not a normal
exit or cleanup pass. Native history/step counts and transport acceptance cannot
replace the approved current rendered reply evidence; displayed trigger turns
may be absent from persistence under the existing accepted limitation.

Important provenance: agy-render-container.json and diagnose-antigravity-render.py
identify **linux-r3-source.json / the R3 image** for the separate passing render
diagnostic. That pass is useful diagnostic evidence but is not an R7 source pass.
Label its source explicitly wherever comparing it with R7. Neither it nor a
historical current frame clears the original R7 failure.

The retained current-frame summaries cannot distinguish native truncation from
test renderer/query handling. The existing View.pump feeds bytes to a FIFO/cat
tmux renderer and then obtains a cursor position for DSR replies; feed completion
does not itself prove that the renderer has consumed those bytes before the
cursor query. This is a **hypothesis**, not a demonstrated renderer defect.

Minimal next diagnosis: use the existing bounded private PTY output and preserve
the original stream/chunk order plus DSR query/answer/cursor observations and
current-frame/cursor facts at the blocked marker. If an original stream exists,
replay only that data through the existing output-only renderer, with no native
client, to check deterministic rendering. Otherwise design one scoped original-
case capture before execution. Compare complete controlled reply bytes with the
rendered current line and cursor/query ordering; do not accept stream presence,
suffix matching, scrollback, history or accepted transport as completion. Any
renderer/native contract conclusion needs that distinction before an oracle or
runtime edit. No Antigravity source/oracle fix follows from the retained data yet.

## Scope, documentation and other corrections

- README/current user-doc cleanup removes concrete harness-release tables and
  obsolete CI CPU/build policy. Git Harness's own version/resource binding,
  Python/dependency prerequisites and historical evidence remain. Bootstrap text
  requires an owner-selected reviewed artifact and manual trust/session actions;
  it does not claim fleet readiness or authorize installation here.
- The Codex path source is appropriately limited to the existing live owner/peer
  and exact thread, with storage corroboration; fix A1 without broadening it to
  scans, another backend or cold ownership inference.
- Claude's exact additional footer retains the existing geometry/foreground/
  composer controls. Resumed origin validation retains a matching old receipt
  instead of refreshing diagnostic release data. No new identity authority arises
  from release metadata. These changes do not diagnose the original exit failure.
- Pi's existing-ancestor canonicalization handles an SDK path before directory
  creation without writes; dangling links/non-directories still refuse. Native
  SystemMessage instructions/tool declarations have explicit shape checks and
  native-context loss accounting. No portable SYSTEM role, instruction transfer,
  generic permissive parser or common schema change is introduced. Prefix/cursor
  checks remain; physical-origin/live checks exclude only client_version.
- Claude fixed mocks retain exact model/route/user payload/prior conversation and
  finite request classes. ToolSearch/sole-owned-tool reminders and one exact
  directory-URL-list endpoint are specific observed wrappers, not catch-all
  provider success. Current artifact integrity replaces obsolete literals.
- Authentication is confined to data preparation: the official GitHub metadata
  request may consume the existing job token via step env/BuildKit secret; npm
  subprocess environments are explicitly constructed, and native execution uses
  the resulting image/next step without that secret. Preserve this boundary and
  sanitized manifests; no new authentication service is needed.

These are source/scope observations, not independent native acceptance of every
change. Executor 5174 portable/private-config and scoped native passes remain
their exact reported evidence; they do not override A1 or either failed gate.

## Hosted plan disposition

HOSTED-PLAN.md appropriately blocks task completion and coordinated push/dispatch
on source review and resolution/disposition of original failures. Retain that
order. Fix A1 first, capture concrete exit/render causes rather than selecting
later green runs, then select exact final source/artifact and verify affected
gates. Hosted preparation must resolve latest afresh; R1-installed clients reused
for controlled R7 correction diagnosis are not a future latest acquisition proof.
Keep the existing per-adapter selections and one cycle per OS, isolation/resource
limits, no native tokens, normal exits and exact-owner cleanup. No broader matrix,
new workflow, pair replay, status relaxation or release/tag action is warranted.

Reviewer performed only source/evidence inspection and the new ordinary-data
cursor refusal control. No native owner-host or isolated native replay, paid
inference, source edit, task transition, installation, session/trigger operation,
Git staging/commit, push, hosted dispatch or publication occurred. Original
failure evidence remains unchanged.
