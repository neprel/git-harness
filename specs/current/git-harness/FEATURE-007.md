# Codex integration

## R1 - Native integration

For Git Harness run, use one foreground adapter helper owning a native
`codex app-server --listen unix:///PRIVATE-RUN-DIRECTORY/control.sock` and a native
`codex --remote unix:///PRIVATE-RUN-DIRECTORY/control.sock [resume SID]` TUI.
Use the selected canonical registration file, existing Core child/lease/intent
proof and actual launch cwd, CODEX_HOME, configuration and hooks. Do not clone
home, stop a shared daemon or add a custom broker, persistent service, public
mode or common startup operation. Interactive terminal I/O has no total session
deadline; startup and teardown remain bounded.

Register without an initialization prompt or inference. Verify the owned native
executable/process birth/peer/home and exactly one ready direct-input
root with expected cwd and requested SID. A fresh-process resume gets a new Core
owner label. This does not promise an atomic barrier against immediate user
input. Optional codex.socket is routing data, not authority. Probe and send must
verify exact owner/root and never start a backend. Use the native queue API and
its actual admission receipt; test idle wake, busy queue and uncertainty. Do not
retry or fall back after possible admission, or infer safe terminal input from
presentation alone.

For ordinary Codex run with no recorded common history, including a newly enabled
empty store, if the previous captured
owner and native writer are verified inactive and absence of saved native history
is positively established, start a new empty native session at the same canonical
registration file and retain the existing warning in available diagnostics under
the quiet-warning policy, explaining the new session. Do not
attempt to resume an ID that has no saved conversation. Existing saved native
history must still resume normally. This exception does not apply when common history contains canonical conversation
or previously verified native history, to explicit requested-session/history operations, or an unreadable,
corrupt, ambiguous or missing previously known history source. Live or unknown
owners/writers and failed observations remain blockers. Preserve prior receipts
and history; absence alone does not prove inactivity or that no earlier turn ever
occurred. Do not add an inference turn, alternate registration filename, native
release pin or generic recovery service for this case.

Capture the original Target, SID, Core label and RuntimeOwner receipt once at
registration. On foreground termination or launch failure, guarded final sync
uses that receipt, followed by guarded worker stop even if sync fails. Never
reconstruct callback authority from the current descriptor or fall back to
unguarded user stop. Drain/terminate only owned children and remove only their
verified endpoint; forced exit does not prove a flush. Report missing receipts,
interruptions and uncertain cleanup truthfully. Manual stop/--gc remain available;
do not promise finalization after an unhandled process kill.

Keep official SessionStart/SessionEnd command-hook configuration in
.codex/hooks.json with selective merge. Direct native launches retain their own
mode and its documented support limits; an unpaired SessionEnd cannot invent
cleanup authority. Do not infer a loaded root from CODEX_THREAD_ID alone or
weaken same-process SID replacement checks. This owned launch does not enable
optional activation epochs. Use `codex resume ID` for ordinary native resume;
never use resume or a headless turn for message delivery.

Reuse adapted native history readers/writers, captured home/cwd, opaque context
and sealed prefix receipts. Keep native writer locks and required known-writer
checks; an RPC endpoint alone proves no file inactivity. Generate new native
history without overwriting existing files. Resolve the destination provider
through native configuration when publishing an import, preserving native
configuration precedence, so ordinary native resume can load it. A bounded
scoped native backend for this actual history operation follows FEATURE-005 R5;
preview and probe/send cannot initialize one. Do not copy source configuration
or hardcode a test provider. Account for compaction and replaced rollouts.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.

Historical TASK-011 and TASK-028 reports record tested native builds and OSes.
Keep their evidence unchanged. Current acceptance uses the latest published
Codex release and the required native contracts under FEATURE-003 R6 and
FEATURE-011 R7-R8. Do not use historical build hashes or CPU labels as runtime
capability gates. Unsupported attachment/terminal modes remain explicit limits.

## R3 - Package boundary

Implement the common Harness interface in harnesses/codex/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's hooks.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.

