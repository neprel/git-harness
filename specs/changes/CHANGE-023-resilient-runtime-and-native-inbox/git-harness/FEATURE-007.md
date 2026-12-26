# Codex integration

## R1 - Native integration

For this release, keep the proven scoped native app-server/remote-TUI launcher
for `git-harness run --harness codex`. Preserve canonical custom-target binding,
the actual launched session/child association, captured-original exit history
collection and worker cleanup. Do not replace this launcher with the ordinary
shared-daemon path as part of this release. The scoped backend is a launch and
lifecycle implementation choice, not a prerequisite for native messaging.

Support a directly user-launched ordinary Codex TUI through cwd-resolved
registration using the configured DIR/FILE values and live official native queue
delivery to its selected session. Verify actual registration, queue admission and
receiving turn, first/later prompt progress, history, normal exits and same-session
resume on both Linux and macOS with isolated mocks. This direct-TUI proof does not
qualify an ordinary shared-daemon implementation of Git Harness run.

Document direct-native post-exit and writer limitations explicitly. A surviving
daemon, loaded thread or direct-input capability alone is not proof of an attached
TUI or an inactive native writer. Direct-native history uses its supported
collection/manual-sync limits; explicit stop/GC remains available for trigger
cleanup. Do not promise automatic managed-run finalization for a direct launch.

For definite native non-delivery, report the supported unavailable/unsupported
result without terminal fallback or a replacement conversation. Codex is a
native-SEND built-in; shared tmux is reserved for future no-native-SEND adapters. Preserve native uncertainty and existing required identity/source
checks. Add no attachment registry, broker or process census to bridge the
shared-daemon lifecycle gaps.

Do not start, stop or reconfigure the user's shared daemon during probe/message.
No sender-side model invocation or replacement conversation is introduced.
Ordinary no-daemon/custom-profile modes retain their native behavior and explicit
native-delivery limitations; never turn offline queue storage into a live-TUI claim.

Discover SID, native process, launch directory/profile and actual existing
conversation through hooks/native session metadata. Do not send an initialization/model prompt to register; use the actual native
SessionStart event, including first-user-turn dispatch where that is native behavior. Use the selected canonical registration_path. No exact count of loaded
threads is an eligibility rule: unrelated auxiliary title threads do not by
themselves invalidate the positively associated selected user conversation.
Do not select an arbitrary loaded thread or infer the main session from SID
text alone. Missing operation-essential association remains a clear error.

Native delivery queues text to that same existing session using the official
queue command/API. Bind the target's actual session and native endpoint before
submission; preserve exact Unicode/multiline/from text. Use the documented
queue form supported by the installed client, including explicit session UUID.
Never use automatic resume/start to make a nonexistent receiving TUI look live.
Distinguish queue admission from observed receiving turn; partial or unknown submission stays uncertain with no retry or tmux fallback. Verify idle
wake, busy behavior and unsupported no-daemon/profile cases with local mocks.

The foreground helper performs lightweight registration and ordinary child
waiting. Hooks are direct one-line module launches under FEATURE-006; preserve
native trust and stdout. No per-turn history work or process attestation in
startup/turn hooks. On native exit, use the captured original native session for lazy
history collection and worker cleanup under FEATURE-005 R5. Direct native launch
uses its supported collection/manual-sync limits. Do not kill a shared server or
unrelated children on wrapper exit. Native signals/status remain visible.

Preserve native read/write codecs, source validation, compaction handling
and new-session import/readback. Use actual receiving provider configuration;
do not copy a source provider/model or hardcode test settings. A positively ended
zero-turn session with no persisted conversation may start fresh only when no
canonical or previously known nonempty conversation would be lost. Known missing/
corrupt history still fails clearly. Verify two ordinary user prompts with a
pending mock response and observable UI progress; this is a functional ordering
check without a runner-speed threshold.

Reference: [official queue command](https://learn.chatgpt.com/docs/developer-commands#codex-queue).
The documented surface is a design source, not proof it passed TASK-059's
unreached ordinary-TUI test. Actual implementation/acceptance remains required.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.

Historical TASK-011 and TASK-028 reports record tested native builds and OSes.
Keep their evidence unchanged. Current acceptance uses the latest published
Codex release and the required native contracts under FEATURE-003 R6 and
FEATURE-011 R7-R8. Do not use historical build hashes or CPU labels as runtime
capability gates. Unsupported attachment/terminal modes remain explicit limits.

## R3 - Package boundary

Implement the common Harness interface in harnesses/codex/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's hooks.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.

History collection and reboot handling follow FEATURE-005. Remove duplicated owner receipts under FEATURE-002 without changing the proven scoped launcher into a shared daemon or pre-creating a zero-turn thread through an API. Latest versions are verification inputs, never product gates.
