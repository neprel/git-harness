# TASK-004 delivery evidence

Executor developer/1, 2026-11-27. TASK-003 is independently accepted in done/.
Approved scope: FEATURE-001 message/exit contract, FEATURE-002 ownership/targets,
FEATURE-003 native-first delivery and shared safe tmux fallback.

## Implementation

Message consumes literal positional text or all stdin, rejects ambiguity/empty
input, validates sender targets before delivery, and sends either unchanged text
or the exactly-two-field sender envelope. Replies use its absolute file path
from any working directory. Sender liveness is not required.

The typed common delivery service locks against registration changes and other
deliveries, checks local runtime proof and native availability, and calls only
the selected adapter. Native queue evidence permits safe busy admission.
Accepted/deferred/uncertain results are final. Only definite non-delivery permits
fallback; native errors/timeouts are uncertain. Expected ownership is passed to
native admission and can be required by background callers. No parser respawn,
harness launch/resume, dynamic harness import or inference is used.

Tmux requires saved custom socket/pane, native runtime ownership, OS process
ancestry/creation identity, controlling terminal and foreground group, a live
input-enabled pane outside copy mode, bracketed-paste mode, and an independent
adapter attestation of a safe idle text prompt. Added ProbeResult.safe_terminal
with default false; safe_queue alone does not attest terminal safety. Existing
adapter contracts remain compatible. Future native adapters must verify prompt
state before enabling this proof. Automatic init discovers actual server socket
only for a verified current native process and associated foreground pane;
explicit foreign session registration never inherits caller endpoints.

The transport rechecks before buffer load, paste and Enter; changed approval
state blocks submission. It uses unique private buffers, literal UTF-8 stdin,
argument arrays, -N (no server start), bracketed paste with unchanged newlines,
bounded operations and buffer cleanup. Terminal control text defers. Any possible
paste/submission followed by failure is uncertain and is never retried.

## Verification

47 new isolated tests extend the accepted 359-test suite: Unicode/multiline/trailing
newlines; identical native/tmux sender envelopes; offline sender and invalid-sender
rejection; successful reply from another cwd; unchanged no-sender text; ambiguity;
all native admission results and timeout; idle/busy/waiting/unknown/offline probes;
stale owner; custom sockets, reused/dead panes, copy mode, disabled input,
foreground process/TTY mismatch, bracketed-paste controls, approval transitions,
paste/submit timeouts, actual-server discovery, and automatic ownership checks.
A private fake tmux executable verifies real subprocess arguments and stdin
without shell interpretation. No user's pane is accessed by tests.

Local tmux 3.8 command syntax was checked with `tmux -V`, `tmux list-commands`
and installed `/opt/homebrew/share/man/man1/tmux.1`: actual socket format,
pane_input_off/pane_in_mode/bracket_paste_flag, `paste-buffer -p -r` and global
`-N`. This verifies command syntax, not native harness prompt compatibility.
No tmux input was injected into independent agent sessions.

Reproduce from works/:

```sh
uv sync --locked --dev
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
```

[verification.json](verification.json): Python 3.12.13, 406 passed, no skips,
one native deselection, 97.80% combined coverage. Ruff/workflow lint and
wheel/sdist builds pass. [distribution.json](distribution.json): 23 clean
install/API/uvx/tool/native-Git checks pass. [portable-tests.log](portable-tests.log)
retains test output. Root LICENSE and dependencies are unchanged.

## Limits

Built-in native adapters still return unsupported discovery/probe/send and never
attest safe_terminal. Default tests use only synthetic adapters, mocked transport
and private fake executables; they do not establish real native idle wake, busy
queueing, approval handling or native compatibility. Those remain adapter tasks
and TASK-018 gates. No paid inference, publication or additional agent/thread.
The adapter attestation must cover foreground input readiness and exclude partial
input/approval prompts; pane/process existence alone can never enable fallback.

## Round 1 corrections

Both requirements in review.md are addressed. Expected registration/ownership
configuration failures after any paste attempt return uncertain delivery (exit 5),
retain buffer cleanup, and send no Enter. Configuration errors before a paste
retain exit 2. The code catches the known GitHarnessError category without hiding
programming errors. The original reviewer reproduction now returns UNCERTAIN;
see review-repro-corrected.log.

ProbeRequest.expected_input now describes the terminal state that must be
verified: None means empty before paste; after paste it contains the complete
expected text. safe_terminal must attest exact input equality and an idle
non-approval prompt, never merely permit any partial input. Five new regression
cases exercise the actual shared verifier with a stateful fake prompt: clean
paste success, malformed post-paste descriptor, unrelated partial input,
approval transition, and malformed descriptor before paste. Only the exact clean
state reaches Enter. Native adapters retain safe_terminal=False until they can
prove this contract; no native behavior is assumed.

The previous verification/output are preserved in verification-round1.json and
portable-tests-round1.log. Current uv-collected metadata records Python 3.12.13,
406 tests and all lint/workflow/build/distribution checks passing. TASK-005's
unverified draft was separately checkpointed in probes/TASK-005 and removed from
product code before these corrections and their exact-revision verification.
