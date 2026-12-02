# TASK-012: rendered composer observation preflight

Executor developer/1. Source-only fixture, not product/native acceptance.
Manager approved source/Native0 work and a minimal tmux-only test image overlay.
ONE native observation remains conditional on original-reviewer exact preflight
and manager's concrete execution scope. No native observation has run.

## Question and scope

Can pinned Linux ARM Claude2.1.295's *rendered* tmux composer distinguish empty
input, exact unsent ASCII, and unsent Unicode multiline paste without submitting
that input? Existing raw PTY streams contain incremental cursor updates; stripping
ANSI is not a current screen or exact-input check. Use tmux's existing rendered
screen/cursor fields. No terminal parser/framework or product method is added.

This is a positive-oracle feasibility observation. It does not prove safe runtime
registration, approval refusal, admission, race safety or full terminal fallback.
Native same-process clear/resume and Channels authentication remain unresolved.
Do not repeat their completed observations or infer activation from PID/SID.

## Frozen source and prerequisites

`tmux-composer-source-binding.json` binds the controller, exact embedded fixture,
policy fakes, Native0 script, existing Docker driver and original fixture.
Controller embedding is verified byte-for-byte. Existing parent gateway consent,
recorder, fixed mock and audit helpers are retained. The original fixture is not
modified. No initial prompt, native version/help call or response step remains.

Existing base image43fafc9d is unchanged. Initial Native0 fails because tmux is
absent; raw failed report is retained. Approved overlay installs Debian tmux and
its strictly required OS packages only. Selected final image is SHA256
456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a.
`tmux-offline-overlay.json` records exact authenticated TASK-011 Debian package
reuse: tmux3.3a-3, libevent-core2.1.12-stable-8+deb12u1, libutempter1.2.1-3,
all ARM64; only these three packages changed. Native client/Node/manifest hashes
match before/after. Same Debian OS/architecture checked, no network/mounts,
no native or tmux invocations, both setup containers removed. Separate initial
signed-repository setup also completed successfully at imagea5264309; retained
logs show three new packages/zero upgrades. It is not selected for this case.

`tmux-composer-native0-ready/` passes on selected456eb1 image: tmux present,
exact295 artifact, positive captured child loopback audit, IPv4/IPv6/DNS denial,
zero native invocations, evidence copy0 and container rm0. No native observation
has run.

## Finite execution and observations

- ONE TUI only, with fresh selected UUID, private HOME/config/state/workspace.
- Six named snapshots: empty, typed ASCII, cleared ASCII, bracketed Unicode
  multiline paste, cleared multiline, and literal /exit before submission.
  Polling screens are auxiliary observations, not six additional client runs.
- Zero model POST budget/zero mock response steps. Every valid provider HTTP
  method/path is logged. First POST sets a failure marker and stops the controller
  before its next action; do not claim this physically prevents native retries.
- Enter is used only for ordinary generated-workspace/dummy-key consent and
  native /exit. Neither ASCII nor multiline probe text is followed by Enter.
- Controller32s, audited root40s, outer Docker invocation120s. Every tmux RPC has
  a finite3s cap clipped to remaining controller time. No retry or second case.
- Use only one new private socket /tmp/task012-composer.sock in the container.
  Child syscall tracing includes the private tmux server and native descendants.
- Preserve ordinary consent; no trust/auth-store spoof, policy simulation,
  native patch, paid inference, host client call or owner state access.

## Isolation and result

Use existing run-candidate-probe.py from works/ with an explicit approved overlay
image, Linux ARM, network none, no mounts, private generated state and loopback
provider. Mandatory IPv4/IPv6/DNS denial and positive child syscall audit precede
the client. Exact295 native artifact is SHA256
cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b.
Retain original Node22.19/locks/source; no product dependency changes.

Capture named/full polling screens, native PID metadata fields, cursor/geometry,
actions, complete valid HTTP method/path ledger, recorder hooks, syscall traces,
exit codes and cleanup truthfully. Native normal exit must be observed with exit0;
forced private cleanup is recorded separately and fails that expectation. Existing
Docker driver's copy and rm statuses must be checked, not inferred from its flag.
Stop and report on any outcome. No automatic extra case, retry or budget increase.
No public capability or test support claim follows from these observations alone.

## Source policy tests

From works/: `uv run --locked pytest -q ../probes/TASK-012/test_tmux_composer_source.py --no-cov`.
Nine pass, covering first POST abort, failed ASCII/multiline clears, late probe
residue, nonexact exit refusal, known remaining child failure, and actual parent
acceptance/refusal of actual controller result schemas. Fake
subprocess calls never execute tmux or a native binary. The first fake run omitted
Path.cwd in the test double; that source-test failure and correction are recorded
in resumption notes. No full product rerun is needed for probe-only changes.


## Correction after rejected source freeze7d50417

Original reviewer b36d523 independently reproduced R1 unsent-input Enter and R2
parent/controller schema mismatch. Old freeze and repro remain in Git/probes.
Successor requires fixed probe absence after both clears and again before exit;
exact rendered `❯ /exit` line is required before its only post-consent Enter.
This conservative observation may fail on another layout; it is not a general
composer parser or delivery proof. Failed clear/late residue never reaches Enter.

Controller records actual pane native exit status from tmux. Parent consumes the
actual result/native_exit_status/native_exit_observed/forced_cleanup/known_remaining
schema, never nonexistent exit/forced_kill fields. Source fakes execute the actual
parent validation AST against actual controller results. Native/tmux PID+birth
are captured from this private server's pane/server fields only; after cleanup,
known remaining or unknown children fail the case. Polling stays within the same
controller deadline. No extra native state, scenario or budget was added.
The first new parent-contract fake accidentally searched only Try bodies instead
of the containing With body; its failed log is retained before correction.
