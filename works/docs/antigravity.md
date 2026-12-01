# Antigravity integration under verification

The `antigravity` choice advertises verified local configuration only on Linux
ARM64; other capabilities remain under native/Core verification. The artifact pin is Linux ARM64
Antigravity CLI1.5.20. Other platforms/builds refuse native operations. No extra
runtime dependency is used.

The implementation uses the existing TUI's native local API and a managed native
status command for current conversation identity. It captures the native
process, workspace and HOME independently of later callers. Configuration merges
only the statusLine definition in local `.agents/git-harness-antigravity-settings.json`,
preserves other settings and the user's original status command/output, and leaves
native HOME settings and hooks unchanged. Launch Native with the exact absolute
`agy --settings PATH` command printed by configuration; use that same path from
nested directories. Optional run selects the closest configured ancestor file.
The local session-settings path is verified from regular and nested Native launch
directories; whole adapter lifecycle acceptance remains pending. Disabled status-line
configuration stays disabled and cannot attest an active conversation.

Primary native API delivery requires the normal native variables
`ANTIGRAVITY_SERVER_CSRF_TOKEN` and `ANTIGRAVITY_CSRF_TOKEN` to contain the same
nonempty local value before `agy` starts. Values are read from the target process
for delivery, never saved in a descriptor or credential store. Optional exact-ID
launch uses the native `--conversation ID` form. A fresh launch starts the ordinary
TUI without a fabricated ID or prompt. Native exposes an empty conversation ID
until the first natural user turn; registration waits for that actual ID.

The TUI also runs with only the server token, but the native sender then has no
client credential and returns definite non-delivery. An owning tmux pane can be
bound through the existing shared discovery checks. Terminal fallback is under
verification: it requires the exact current composer, end cursor, normal footer
and stable original Native identity, not only an idle backend report. The current
matcher recognizes the captured120x40 blue-prompt Gemini3.1 Pro (Low) layout
(default/accept-edits); unknown themes, wrapping or layouts remain unverified.
An existing draft or permission popup must not receive terminal input. Native
admission uncertainty never permits fallback or an automatic retry.

Legacy registration remains conservative on same-process clear/fork/switch:
changed/empty identity withdraws the old view; an unpaired callback cannot adopt
a newer Core owner. Unconfirmed admission remains
uncertain with no resend. Native Stop means an execution loop stopped, not process
exit. Optional run now uses one foreground child and an in-memory original receipt;
after actual child exit it attempts final sync, then original-owner stop even when
sync fails. This foreground composition is under native verification. Exact-ID
resume restores the single captured workspace/HOME instead of a later caller's
profile. Existing workers check their original process binding; explicit sync/stop
and stop --gc remain available. Automatic final checkpoint/clear/switch/lifecycle
parity is not yet accepted.

History reads use complete coherent SQLite backups, exact native-row cursors,
portable provenance and explicit losses. Strict WAL previews remain unsupported.
The private summary/cache publisher supports fresh files and selective insertion
into an existing inactive native index. It preserves existing records, extra
tables and unknown cache entries, and requires checks of known Native/Core
writers. The private writer/Core integration has independently verified recorded-result
recovery, same-candidate reuse and receiving prior context/new-turn completion.
These narrow checks do not establish complete adapter or cross-route acceptance. No lossless tool/image/compaction or complete
adapter claim follows from text codec tests.

The pinned default serializer omits assistant images from model context. The
history writer retains their original portable data and native inline bytes,
and reports `antigravity.default_assistant_image_context_omitted` per image.
Storage readback does not prove model visibility. In the isolated receiving
case, user and linked tool-result PNGs reached the model with exact MIME and
bytes; the assistant PNG did not. This limitation concerns that verified default
mode; it does not establish that every native format or serializer omits them.
