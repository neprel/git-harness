# TASK-045 read-only diagnostic-file design proposal

Planning input only; manager extends CHANGE-012 and obtains reviewed owner
approval before implementation. Root/fleet/role/instance AGENTS reread after owner
replacement; identity developer/1, current path/thread unchanged. No source,
fixture, Native, test, index or CI action for this proposal. Existing outer-only
patch remains unstaged and partial; do not treat it as the product solution.

Use ONE stable append file at target.runtime_directory / "diagnostics.log".
Target.runtime_directory already means target.path.parent / ("." + target.path.name
+ ".runtime"). Derive it AFTER existing resolve_target with Environment settings,
never from cwd or a hardcoded .harness. Example custom GIT_HARNESS_DIR=.sessions,
GIT_HARNESS_FILE=cycle.json yields <resolved launch>/.sessions/.cycle.json.runtime/
diagnostics.log. Explicit file target uses its canonical registration parent.
Claude already receives that exact registration path and validated cwd, so
Target(target,cwd) computes the SAME file without another option/env variable.
Document this deterministic path for access; no new status protocol/service,
log command, runtime TUI announcement or rotation/retention mechanism is required.

Two in-process boundaries are necessary. In the real interactive Core run branch,
open the file before launch.prepare/synchronize and keep its Python diagnostic
context through native lifetime/final cleanup. run --print and other ordinary
CLI commands keep existing stderr. In Claude.launch.main, AFTER existing guarded
entry/argument/target-env validation and BEFORE supervisor.supervise starts its
Native child, establish the same context for startup/register/old-source probe
and finalization/error reporting. Do not change helper_argv/ENTRY/GUARD, five
arguments, environment identity, PID/birth/receipts, callbacks or owner probes.
No interception/monkeypatch of Popen, helper argv or adapters is needed in the
approved future product change: each known entrypoint opens its own context.

Reuse the established contextlib.redirect_stderr + append-file/line-buffered UTF8
mechanism; product must not import a test helper. Redirect only Python sys.stderr,
never dup2/fd2 or Native stdout/stderr, stdin, process group or terminal settings.
This retains every Git Harness warning/error written there, without content
filtering, suppression or a new logger/router/framework. Child exec does not
inherit Python objects, hence the explicit Claude boundary. It DOES inherit the
same original OS fd2, preserving Native TUI. The shared file context is one
small private mechanism, not a new public protocol/backend or dependency.

Reuse existing runtime-directory creation permissions0700 and regular-file append
patterns: create log0600, O_APPEND without truncation, close-on-exec descriptor;
retain existing file ownership/permissions. Check a regular writable file before
spawning Native; apply applicable existing no-follow/nonblocking file checks,
without expanding filesystem/security policy. Independent opens append to the
same target file; line buffering makes diagnostics readable during the TUI.
Restore sys.stderr and close only the local file descriptor on context exit.

Proposed failure policy for SPEC REVIEW, not an already-approved requirement:
open/validation failure before TUI is an existing command-scoped error on stderr;
do not start that Native child, fall back to another path or paint diagnostics
into another live TUI. A later write/flush failure must not escape from a warning
into native decoding/admission/probe logic, nor silently drop diagnostics and
report success. Record diagnostic I/O failure locally and report it through the
existing command-error route AFTER the original owned Native lifetime/cleanup
ends; do not inject fallback text into an active TUI, add a timeout, terminate
unrelated workers or weaken identity/history guards. A zero Native exit with
lost required diagnostics must not be called fully successful. Exact error/exit
mapping and this deferred-failure behavior need explicit spec approval; plain
redirect_stderr(file) alone does NOT safely provide that mid-run failure policy.
No buffering service, retry loop, warning replay/filter or unbounded memory log
is proposed. Ordinary CLI error behavior remains unchanged.

Verification scope for the approved future change: custom dir+filename and
explicit-file targets resolve the same Core/helper file; ordinary CLI stderr
unchanged; real guarded helper validation intact; both Python boundaries retain
warning/error bytes, Native direct/child fd2 remains original TTY; opening fails
before spawn; mid-run I/O failure follows the specified policy without false
admission/Native failure; original history/ownership/oracles remain. Existing raw
late warning/zero DSR is evidence for two boundaries, not proof of historical
emitter, actual input-buffer corruption or hosted cause. No new tests run here.
