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
