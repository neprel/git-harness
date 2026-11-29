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
