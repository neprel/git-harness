# Codex integration

## R1 - Native integration

Use Native app-server/remote-TUI interfaces for managed launch, resume and
attachment in the selected canonical directory/profile. After the FEATURE-003
live-session advisory and Continue, use supported Native resume/attachment for the
selected conversation; do not automatically fork or replace its SID. A Native
active-writer refusal remains a clear Native result, not permission to bypass its
lock or create a replacement conversation. Distinguish an embedded/independent
runtime from multiple clients of one app-server. Same cwd/SID alone does not prove
shared execution or safe independent writing.

Discover SID, native process, launch directory/profile, endpoint and actual existing
conversation through hooks/native metadata. Bind current actions to that observed
session and the managed parent's in-process association. Do not retain a duplicate
owner/activation ledger, admission lease, launch/exit receipt or attachment registry.
A historical absent/unknown process does not veto a chosen launch or durable history
read. An unknown operation-essential current endpoint/session remains an error for
that action. No arbitrary loaded-thread selection or exact loaded-thread count is
an eligibility rule; auxiliary title threads do not invalidate the selected user
conversation. Register on actual Native identity, without an initialization/model
prompt, endpoint-ready handshake or per-turn process attestation.

Support direct ordinary Codex TUI registration through cwd-resolved configured
DIR/FILE and live official queue delivery. Keep this mode distinct from managed
attachment. A surviving server, loaded thread or queue capability alone does not
prove an attached TUI or inactive writer. Do not start, stop or reconfigure a user's
shared daemon during probe/message, and do not present offline queue storage as a
live receiving turn. No sender-side model invocation is introduced.

Queue exact Unicode/multiline/from text to the selected existing session using the
official supported command/API, including its explicit session UUID and actual
endpoint. Preserve Native idle/busy/admission behavior. Report completed submission
and failures under FEATURE-003; submission is not model completion. Unknown/partial
submission is not retried. No automatic start/resume to manufacture a receiver, no
terminal fallback, broker or process census. Shared tmux remains reserved for future
adapters without native SEND. Preserve no-daemon/custom-profile limitations.

Distinguish a frontend/view from the backend it uses. Closing an attached managed
view MUST NOT stop/reset its shared server, interrupt another view's work or close
other clients. Stop a backend only when it belongs exclusively to this managed
launch and is not reused by another view; otherwise detach this view and preserve
Native execution. Explicit session-stop semantics remain distinct from view exit.
Native signals/status remain visible. After exit/detach, checkpoint the captured
source/read context and clean only this launch's workers under FEATURE-005 R5;
a superseded parent cannot overwrite the latest selection. Do not require the old
process to remain live or provide an exit receipt to read durable history.

Preserve native codecs, source/cursor/provenance validation, compaction handling,
new-session import/readback and branch-conflict reporting. Use the actual receiving
provider configuration, not copied source provider/model or test settings. A
positively ended zero-turn session with no persisted conversation may start fresh
only when no canonical or previously known nonempty conversation would be lost.
Known missing/corrupt history remains a clear scoped limitation under FEATURE-005,
not authority to erase it or permanently veto an unrelated requested launch.

Verify ordinary first/later prompt progress, native queue receiving turn, same-SID
resume/attachment, history and normal exits on both Linux and macOS with isolated
mocks. Verify shared-view detach separately from independent-writer refusal and
exclusive-backend cleanup; no new all-pairs concurrency matrix is required. Two
ordinary prompts with a pending mock response prove functional UI progress without
a runner-speed threshold. Existing direct callback/configuration rules remain.

Reference: [official queue command](https://learn.chatgpt.com/docs/developer-commands#codex-queue).
Document actual tested mode/version limits; source documentation alone is not
receiving-turn or lifecycle qualification.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Refuse an action when its required current identity, liveness or delivery safety cannot be established; do not turn historical process uncertainty into launch or durable-read admission. Document unsupported features; do not advertise unverified behavior.

Historical TASK-011 and TASK-028 reports record tested native builds and OSes.
Keep their evidence unchanged. Current acceptance uses the latest published
Codex release and the required native contracts under FEATURE-003 R6 and
FEATURE-011 R7-R8. Do not use historical build hashes or CPU labels as runtime
capability gates. Unsupported attachment/terminal modes remain explicit limits.

## R3 - Package boundary

Implement the common Harness interface in harnesses/codex/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's hooks.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.
