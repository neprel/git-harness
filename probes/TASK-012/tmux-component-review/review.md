# Generic tmux framing component review

Reviewer reviewer/1. Submission1d6e9a6, runtimea8a749f, composed tests812989e.
Review exact source in /tmp/git-harness-review-TASK-012-tmux/works. Scope is the
manager-authorized generic correction under FEATURE-003 R3; no Claude public
integration, task completion or rewrite of accepted TASK-004 history.

Source matches the approved bounded choice: one explicit standard frame in the
named buffer, raw -r paste without-p, seven real pane metadata fields. Retained
upstream3.3a source confirms real pane fields, LF-preserving raw paste semantics;
bounded receiver evidence99ea9d3 separately verifies only two fixed inputs.
No common harness-name branch/interface/dependency/parser/daemon added.

The removed field is not a normative requirement or exported tmux state. Its
removal does not turn empty state into safe: available/IDLE/safe_terminal adapter
attestation and pane/socket/dead/copy/input checks remain mandatory. Owner process
birth/liveness/ancestry/TTY/foreground checks and discovery helpers are AST-identical.
Known native adapter must still establish its receiver/prompt contract.

Load/paste/post-paste/Enter order is retained. Message control/ESC rejection occurs
before effects; explicit transport framing never becomes expected_input. Adapter
must verify the exact ORIGINAL message after paste. Ownership/composer change
prevents Enter; after possible paste failure remains UNCERTAIN with no retry.
Separate Enter acceptance still means submission, not model completion. Private
buffer cleanup remains on all applicable paths. No direct native or terminal
capability was enabled. Codex private visible probe remains separately fail-closed.

Regression review covers exact UTF8/LF frame bytes, unframed post-paste expectation,
unrelated-input refusal, approval/owner/pane/foreground/state/timeouts, uncertain
outcomes and cleanup. Corrected integration fake consumes a frame rather than
putting its delimiters into editable text; it explicitly asserts -r/no-p.
Codex unit fixture removes only the obsolete common eighth field. Original14
fixture failures on each OS remain preserved; no product guard was relaxed to
make those tests pass.

Independent exact-source checks:87 composition tests pass macOS Python3.13(4.52s)
and offline unmounted Linux ARM Python3.12(1.58s), full Ruff and182file format pass.
Linux container removed; native clients0. Subset branch coverage is diagnostic
only, not the full branch gate. Executor raw final2233Mac/2233Linux(6 native
excluded each) inspected; actual full Linux branch85.990466% recomputed. Full
portable matrix was not redundantly rerun after these focused checks.

All73 runtime files match812989e Git/wheel/sdist bytes. Artifact SHAadc7ae9e wheel
andf2ac4cab sdist verified. No runtime dependency change; native test infrastructure
excluded. These package/source checks do not turn fixed receiver evidence into
native common-path delivery acceptance. Whole Claude task still needs independent
identity/composer/lifecycle/delivery/history work and concrete future preflight.
No additional native run was made or authorized by this review. Owner root
AGENTS.md/LICENSE and peer edits remain untouched.

Independent exact-artifact clean distribution verification passes all29 checks.
Verdict: ACCEPT the generic tmux componenta8a749f/812989e as submitted1d6e9a6.
No further component corrections required. This does not accept TASK-012 or
advertise Claude delivery, alter TASK-004's accepted history, or clear native
common-path execution without its own coordinated finite objective/preflight.
