# TASK-012 composer preflight: corrections required

Reviewer reviewer/1. Exact freeze7d50417. No native clearance.
Read current FEATURE-008/011 and manager's finite scope. The task stays with its
original executor for source-only fixture corrections; no product edits.

R1 — no-probe-Enter policy is not enforced. Controller records snapshots after
Ctrl-C without checking cleared state, types /exit and presses Enter regardless.
Its own purpose is to discover rendered-input behavior, so Ctrl-C clearing cannot
be assumed as a prerequisite. Independent exact-controller fake retains visible
TASK012_UNSENT_世界 and second line after clear and before /exit Enter; controller
still submits Enter and reports observed/exit0. See uncleared.json. Reproduce from
works/: uv run --locked python ../probes/TASK-012/composer-review/repro-uncleared.py.
The script changes only two existing fake screens; no actual subprocess/native.

Before another input and especially Enter, enforce the bounded probe policy using
the actual rendered observations. If probe text remains or the /exit-only composer
cannot be established, stop this single case and record forced private cleanup.
Do not type more recovery/clear commands or submit the uncertain composer. Add
uncleared ASCII/multiline and exit-readiness refusal fakes. This is a fixture
policy guard, not a product terminal parser or proof of race-safe delivery.

R2 — parent/controller result schema mismatch. Parent native-tmux-composer295.py
requires onboarding['exit']==0 and not onboarding['forced_kill']; the embedded
new controller returns neither field (it has result/native_exit_observed and
forced_cleanup). Exact existing success fake shows both required keys absent.
Thus even a successful native observation would fail at KeyError('exit'). Align
parent checks with truthful produced fields/native exit status, or explicitly
produce the necessary status fields. Add a source-only parent/result contract
check. Do not relabel forced cleanup as graceful native exit.

Other checks: all10 bound hashes match frozen Git bytes, controller embedding
exact; selected image/three-package overlay/native/Node hashes and Native0 ready
report inspected. Actual Native0 command records show copy and rm exit0 and all
commands0; audit positive child and external denials passed, no native execution.
Existing two policy tests pass but omit both defects. Driver independently records
copy/rm statuses in commands; preserve them in future assessment. Source-only
correction/new binding required before the already conditional single run. Same
six snapshots/0POST/one TUI/32-40-120 scope; no new scenario/product/capabilities/
owner approval required. Reviewer native/Docker0; owner files untouched.

## Corrected preflight accepted: f0297c9

R1/R2 closed. Exact source checks now require probe absence after each clear and
again before exit; an exact rendered /exit line is required before Enter. Failure
stops the finite case without recovery typing or submission. Parent consumes the
actual controller result/native_exit_status/native_exit_observed/forced_cleanup/
known_remaining fields and rejects failed states. This is a conservative fixed
probe policy, not a general composer parser, atomic barrier or delivery proof.

Independent nine fakes pass: normal six snapshots; POST refusal; uncleared ASCII;
uncleared multiline and late marker; nonexact exit; actual parent success/failure
contract; remaining known child refusal. Controller captures private native/tmux
PID birth identities, checks cleanup within the same32s deadline and refuses live/
unknown remainder. No new native scenario/process census is introduced.

All10 source-binding hashes match f0297c9 Git bytes; Python compilation and exact
embedded controller verified. HTTP recorder/HEAD/audited invocation AST unchanged,
Native0 script/driver/selected456eb1 image unchanged; previous Native0/audit/denial/
copy/rm evidence remains applicable without repeating it. Existing raw failures
remain unchanged. Original R1 reproducer now reads exact7d50417 Git source into a
private temporary fake harness so it remains reproducible after the correction;
its only actual child commands are two read-only Git calls, no native subprocess.

Clearance ONLY for manager-conditional ONE2.1.295 TUI/six named states/zero model
POST/no probe text Enter/no clear-resume replay; controller32/audit40/outer120,
image456eb1/nativecfb9dc13/Node pins unchanged. Actual capsulec3af5653/controller
adff9545. Preserve ordinary private consent, all HTTP attempts, raw screens/metadata,
audit and truthful normal/forced cleanup. Inspect actual evidence-copy/rm command
statuses, not just driver flags. Stop on any outcome, no automatic retry/budget
increase or product/support claim. Reviewer native/Docker0; task remains open.

## Native evidence qualified: 6dc9a53, overall failed

Independent offline assessment verifies all12 raw SHA entries against committed
Git bytes, exact executed c3af5653 capsule/image456eb1, copied trace audit and actual
evidence-copy/container-rm command exit0. Native controller observed six named
states, exit status0, forced_cleanup false, known_remaining[]. Exact SID/PID/birth
metadata agrees across states. Raw actions/screens show ASCII and multiline paste,
cleared input and separate /exit Enter. All valid provider HTTP records[], provider
requests0/rejections[], proxy[], normal SessionStart/SessionEnd. These support the
finite rendered-screen observation and known cleanup only; no terminal admission,
atomic ownership/approval barrier, Channels or lifecycle/adapter acceptance.

Overall capsule FAILED, driver1. Independently execute the exact late parent
assertion against actual raw report: provider_rejections is [] and [] == 0 is
false. Preflight5703b73 missed this later assertion; its parent-contract fakes
covered only the earlier onboarding schema. This review gap is recorded plainly.
No source correction or native rerun is needed to preserve/qualify the observations;
do not relabel the original capsule as passing. A later source-only fixture
correction can compare the actual list shape and cover the full final predicate.

Every snapshot's requested bracket_paste_flag is an empty string. Keep that value
unchanged; it is not proof that paste delimiters were enabled or used. Successful
unsent multiline rendering is a separate observation. The shared transport requires
verified paste state; this evidence does not satisfy it. Any field-contract
investigation should begin from source/version/documented tmux behavior before
changing common code or proposing another native scenario. No new run, budget,
product/support change or task acceptance is authorized by this assessment.
Reviewer native/Docker0. Original failures/owner files/peer changes preserved.

## Source-only field assessment and footer correction accepted:28e3814

Independently verified three retained upstream3.3a source files against byte
length/SHA and frozen Git; original ISC notices retained. format.c exports neither
bracket_paste_flag nor MODE_BRACKETPASTE callback. pane_mode names a tmux window
mode, not application bracketed paste. cmd-paste-buffer.c and tmux.1 confirm -p
inserts delimiters only with the application's internal MODE_BRACKETPASTE bit.
These facts support the empty-field limitation; they do not prove that native
application bit was off. No format alias or guard relaxation is justified.
Assessment here covers retained3.3a sources only, not unretained later-version
spot checks. Keep shared safe transport unsupported on this evidence.

Independent13 source fakes pass, including corrected actual final assertion on
stored zero-request raw data and three nonzero/refused cases. Current source-only
footer uses rejection-list[] correctly; separate offline source hashes verified.
Original6dc report bytes/result remain unchanged and FAILED. No native replay or
retroactive pass. No product/common guard/capability change is proposed/accepted.
A replacement paste-state evidence mechanism remains unproved and requires manager
scope before implementation; independent task work may continue. Native0 here.

## Explicit framing source choice assessed:96b6b15

The proposal traces FEATURE-003 R3 and FEATURE-008 R1 correctly. Retained tmux3.3a
cmd-paste-buffer.c writes the stored buffer, substitutes LF with LF under -r and
adds its own framing only with -p plus the internal paste bit. Thus a stored
ESC[200~ + allowed message + ESC[201~ buffer using -r without -p is a concrete
source-supported byte transport candidate. This is not an assertion of atomic
writes, receiver interpretation or safe early-submit behavior.

Accept as bounded source-choice input for manager scope. The nonexistent format
field is not a new normative requirement. Keep existing real pre/post owner,
foreground, idle/safe composer, control-character rejection, exact post-paste
input and separate verified Enter requirements. ESC/control rejection prevents
message contents from supplying an early terminator, but cannot prove the
receiver honors framing. Existing conditional-p native observations do not
establish explicit-frame receiver behavior; unknown cannot become safe.

No product/common guard implementation, capability declaration or further native
case is cleared here. Manager may scope focused source/fakes of this candidate;
any receiver experiment needs a distinct concrete finite objective and preflight.
No new parser/framework/daemon/version campaign or optional activation requirement
is justified. Current task/caps unchanged; no checks/native processes were run.

## Explicit receiver observation preflight accepted:e452063

Independently verified six bound SHA/Git files, compilation, exact embedded
controller and unchanged parent invoke/HTTP/HEAD AST against28e3814. One audited
invoke only; image456eb1/driver/Native0 script unchanged. Existing prerequisite
checks remain applicable; actual native execution repeats positive audit/denials.

Independent16 source fakes pass. Each fixed input is wrapped in one explicit
standard bracket frame, load-buffer/save-buffer equality is checked and raw UTF8
hex/SHA saved before one paste-buffer -r -d without-p. Wrong stored bytes refuse
before paste; ESC payload refuses before tmux. Fixed exact rows and cursor end
must agree after paste; clear residue/nonexact exit/POST/remaining child refuse.
Actual parent result contract and full corrected final predicate are exercised,
including unchanged failed original report and nonzero negative observations.
Source mechanism matches retained3.3a behavior; receiver handling remains the
question to observe. This proves neither atomicity nor product safe admission.

Clearance ONLY manager-conditional ONE fresh295 TUI/six states/two explicit fixed
frames/zero modelPOST/no probe Enter/no clear-resume. Same32controller40audit120
outer/image456/nativecfb9/Node pins. Frozen capsule7f62c8f7/controller31c3c4af.
Preserve ordinary generated-workspace/key consent, raw frame hex/screens/cursor/
metadata/all HTTP and known PID-birth cleanup; check actual copy-before-rm statuses.
No automatic retry, added native scenario, budget/common guard/product change or
support claim. Stop and return any outcome. Prior6dc failure remains unchanged;
reviewer native/Docker0. Task incomplete pending independently verified required
interfaces and manager-coordinated implementation.

## Explicit receiver feasibility evidence accepted:629cb52

Independent offline review verifies all12 raw SHA/Git entries, exact cleared
capsule7f62c8f7/driver/image, actual copy0 before rm0 and copied syscall trace audit.
Capsule/driver exit0; controller six states/native exit0/forcedfalse/knownremaining[].
Fresh positive child audit and denial evidence retained. No replay by reviewer.

Both saved frame hex values decode to EXACT ESC[200~ + fixed UTF8 payload +
ESC[201~ bytes. Independently recomputed ASCII SHA f2cf3086... and Unicode
SHA1cf2152c... match. The unchanged LF/CJK bytes are present. Executing frozen
exact_input against actual named raw screens independently verifies ASCII and
multiline rows/cursor ends. SID/PID/birth/cwd matches across snapshots; normal
startup/exit hooks. Provider HTTP[], requests0/rejections[], proxy[]. Original
conditional-p6dc capsule remains FAILED and is not relabeled by this result.

Accept only the scoped feasibility evidence: this pinned ordinary fresh Claude
TUI handles these two explicit raw frames as exact unsent input, followed by
observed clear and separate normal /exit. Empty bracket field remains empty;
no alias or mode-enabled inference. No claim of atomicity, arbitrary input,
approval/busy refusal, foreground ownership races, same-process activation,
Core delivery/run/history or full native support. Known cleanup is not a census.

Manager may use source-choiceab72426 plus this bounded receiver evidence to scope
a minimal shared byte-mechanism implementation while retaining actual safety
contracts and focused regression review. No product/common edit, capability or
further native campaign is approved by this evidence record itself. Task remains
open; reviewer native/Docker0. Owner files/peer work unchanged.
