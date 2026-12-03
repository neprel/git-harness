# TASK-028 targeted failed-case projection: exact source and read-count disposition

Manager authorized a targeted failure projection, conditional on concrete
fields/read counts where an already known Native PID is unavailable. This is
that **pre-implementation** disposition. No source correction/Native execution
is made here. Actual e4/47120262697 remains3FAIL/261.42s, review aa357750.

## Available identity and exact additional reads

| Case | Already computed identity source | Metadata reads on failed case |
| --- | --- | --- |
| Direct Channels | channel_controller.View.pid/birth from its existing direct Native launch, SID from the existing fixed --session-id; expected cwd is self.target.launch_directory | One known home/sessions/PID.json open, one fstat, one bounded read <=65537 and close before existing view cleanup |
| Owned ordinary/imported before registration/public view | self.known is a tree containing Core/helper/renderer/Native identities without a verified Native-role label; pending_launch's child is the **Python helper**, not Native | **Zero.** PID/SID unavailable; metadata flags remain unknown. Never choose a descendant or PID asserted by a metadata file |
| Owned ordinary/imported after a successfully validated public view, if a later case failure occurs | Cache only the already computed native.owner.process + native.session_id from Scenario.view, tagged with that exact phase; reset at existing new launch | At most one same known-file read before cleanup if that phase's captured identity/SID exists; otherwise zero |

There is no additional liveness/ppid/argv/environment/ps/hash/proc call. Reuse
only the already computed expected cwd/home. Do not enumerate sessions or choose
a Native record from the existing all-process snapshot. The current failing
owned cases therefore cannot promise a Native metadata answer. If manager needs
that pre-registration PID, it is a separate source disposition; no guess here.

Use read-only nonblocking/no-follow open on the fixed path, fstat regular-file
check and the existing64KiB metadata bound. Missing, unsafe, oversized or invalid
JSON remains unknown; no raw PID/path/record goes to the public report. This
read happens before fixture cleanup; a missing snapshot still does not prove
never-published or Native inactivity. No directory census or new artifact.

## Closed fields and existing computation sites

All output goes through current controller failure_observation -> existing
record_failure/report -> the existing bounded stdout projection. Extend only
its fixed scalar field set/ranges; retain11-case/three-case/16KiB aggregate and
optional-error protection. Report these **only for failed Darwin cases**.

1. **Owned pending/probe branch**: observe the existing startup_pending and
   pending_launch operations, without repeating their reads/predicates. Proposed
   fields: last startup_pending result(bool/null), registration error group
   (same OSError/ValueError/KeyError/GitHarnessError groups/null), immediate
   missing-file cause(bool/null), last pending-launch code point(1 read intent,
   2 schema/identity,3 existing alive/ancestry check,4 validated/null), pending
   error group/null and missing cause, proof validated(bool/null), and the
   already returned owner-present/alive values. Record all-checks-passed only
   after the existing combined guard succeeds. Preserve short-circuit order,
   call counts, original exceptions/causes and every rejection.
2. **Existing captured frame only**: at composer_facts/onboarding_observation's
   already available text/geometry, record fixed visibility of current known
   theme/key/security/trust/MCP/dev menus and the three exact existing helper
   warning strings (owned startup unconfirmed, channel parent/publication
   unverified, MCP transport invalid). Keep missing frame unknown. No screen,
   capture-pane or other terminal query is added. Retain existing composer
   predicates; add a closed prompt-row class (exact NBSP prompt, exact ordinary
   space prompt, lone prompt, empty row, unknown) and lower-row class (exact
   width120 bar, blank, known footer, unknown), plus bounded row lengths. These
   are diagnostics, never new accepted input patterns or safe-terminal proof.
3. **Only eligible known-PID metadata snapshot**: PID-known(bool), expected-SID-
   known(bool), read attempted(bool); file present/regular/JSON-object flags;
   bounded error group; version==2.1.295/kind==interactive/entrypoint==cli,
   status enum idle/busy/unknown, domain==darwin, existing valid_proc_start
   grammar, record PID match, SID match and cwd match flags. Do not emit the
   values. Do not call metadata.observe/_process, rehash an executable or make
   an OS process observation; these flags are not a replacement publication
   check or registration authority. Unavailable identity means no file access.

Pending/frame flags can be retained as a fixed in-memory observation from the
already executed sites, then projected once on failure. Cached Native identity
is private test-only data and never enters failure_facts/stdout. Projection
errors are optional; no default init/manual registration, input, budget, guard,
Native/helper behavior, new output file or public interface change.

## Controls and next step

Before source submission: exact before/after call/read-count and short-circuit
controls for pending/owner cases, original exception identity/cause, ordinary
counter with valid/changed frames and pending versus probe, literal source
snapshot fixtures for eligible one-read/no-read cases and absent/malformed/
wrong-identity/status/domain/birth grammar inputs, private-value filtering,
bounds, stale phase cache refusal and output failure. The already recorded
Mac actual frame is unavailable and must not be fabricated as a fixture.
Whole execution AST should reverse by removing only optional observations and
one known-file projection; all positive input/publication checks stay exact.
Then coherent original source review before any manager-selected actual.

**Disposition requested:** accept zero owned pre-registration metadata reads
(and explicit unavailable flags), or identify a separately approved way to
capture its actual Native PID/SID. The existing helper identity is insufficient.
Do not substitute a PID/SID guess or an all-process metadata scan.
