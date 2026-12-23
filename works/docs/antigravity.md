# Antigravity integration

See the [CLI reference](cli.md) for public command options, results and errors.

The `antigravity` adapter supports configured discovery, probe, launch/resume,
native delivery, history read/write and selective configuration through the
required Linux/macOS interfaces. Compatible releases are not gated by binary
hashes, sizes or the CPUs chosen for CI. Unknown native contracts refuse. The modes and limitations below bound that support. No extra runtime
dependency is used.

The implementation uses the existing TUI's native local API and a managed native
status command for current conversation identity. It captures the native
process, workspace and HOME independently of later callers. Configuration merges
only the statusLine definition in local `.agents/git-harness-antigravity-settings.json`,
preserves other settings and the user's original status command/output, and leaves
native HOME settings unchanged. Native `--settings` is a session-only JSON overlay,
not a saved change or replacement of the HOME configuration. It selectively adds a managed completed-turn
Stop command in the launch directory's `.agents/hooks.json`, preserving user hooks. Launch Native with the exact absolute
`agy --settings PATH` command printed by configuration; use that same path from
nested directories. Run configuration in each actual Native launch directory
so its local completed-turn hook is installed. Optional run selects the closest configured ancestor file.
The local session-settings path is verified from regular and nested Native launch
directories. Disabled status-line
configuration stays disabled and cannot attest an active conversation.

General CLI tools have a separate project-local `git-harness-tools` entry in
`.agents/mcp_config.json`. Configuration preserves unrelated servers and requires
normal native server/tool approval; it does not change global trust or credentials.
See [MCP setup and lifetime](mcp.md). This entry does not replace the status/Stop
integration or initialize an unused history profile.

Primary native API delivery requires the normal native variables
`ANTIGRAVITY_SERVER_CSRF_TOKEN` and `ANTIGRAVITY_CSRF_TOKEN` to contain the same
nonempty local value before `agy` starts. Values are read from the target process
for delivery, never saved in a descriptor or credential store. Optional exact-ID
launch uses the native `--conversation ID` form. A fresh launch starts the ordinary
TUI without a fabricated ID or prompt. Native exposes an empty conversation ID
until the first natural user turn; registration waits for that actual ID.
The first completed turn can precede its original registration receipt. That
unpaired Stop cannot authorize a checkpoint. Its context can remain only in
Native history until explicit `sync` or a later paired completed turn, including
when the TUI exits normally first. Registration alone does not backfill it.

The TUI also runs with only the server token, but the native sender then has no
client credential and returns definite non-delivery. An owning tmux pane can be
bound through the existing shared discovery checks. Narrow terminal fallback is independently verified on the captured supported layout: it requires the exact current composer, end cursor, normal footer
and stable original Native identity, not only an idle backend report. The current
matcher recognizes the captured 120x40 blue-prompt Gemini 3.1 Pro (Low) layout
(default/accept-edits); unknown themes, wrapping or layouts remain unverified.
An existing draft or permission popup must not receive terminal input. Native
admission uncertainty never permits fallback or an automatic retry.

Legacy registration remains conservative on same-process clear/fork/switch:
changed/empty identity withdraws the old view; an unpaired callback cannot adopt
a newer Core owner. Unconfirmed admission remains
uncertain with no resend. Native Stop means an execution loop stopped, not process
exit. Optional run now uses one foreground child and an in-memory original receipt;
after actual child exit it attempts final sync, then original-owner stop even when
sync fails. This foreground exit composition is independently verified in the configured native mode. Exact-ID
resume restores the single captured workspace/HOME instead of a later caller's
profile. Existing workers check their original process binding; explicit sync/stop
and stop --gc remain available. For direct manual `agy` without running watcher/timer workers, the managed
fully-idle Stop command attempts a checkpoint only when history is already enabled.
It uses the original captured owner/source and does not stop live workers. A
verified paired completed Stop hands its receipt to a newer idle status callback
for the guarded checkpoint. Publication, original ownership, history and worker
checks can refuse the attempt; completed-turn durability is best effort. There is
no separate guaranteed exit-time checkpoint; an incomplete turn on abrupt closure
may be absent from portable history. Existing owned-run and worker exit finalizers remain.
Verification also observed a missed checkpoint in an already registered session:
Native history advanced while portable history retained its prior prefix despite
a later idle publication. Its cause is unresolved; a separate regular/nested case
passed. Use explicit `sync` to export retained Native context; a later paired
completed turn can also attempt the checkpoint again. A normal exit alone does
not guarantee recovery of a missed attempt.
After same-process clear/switch, an old captured generation cannot revive merely
because the original native ID returns.

History reads use complete coherent SQLite backups, exact native-row cursors,
portable provenance and explicit losses. Strict WAL previews remain unsupported.
The private summary/cache publisher supports fresh files and selective insertion
into an existing inactive native index. It preserves existing records, extra
tables and unknown cache entries, and requires checks of known Native/Core
writers. The private writer/Core integration has independently verified recorded-result
recovery, same-candidate reuse and receiving prior context/new-turn completion.
Supported completed linked tools, user/tool inline images and compatible
summaries have independent receiving-context verification. Unsupported native
fields have explicit omission counters; original native files and canonical
prefixes remain preserved. These bounded checks do not establish cross-route
acceptance. Actual automatic-compaction identity has not
been observed; compatible-summary continuation is a separate verified behavior.

The native default serializer omits assistant images from model context. The
history writer retains their original portable data and native inline bytes,
and reports `antigravity.default_assistant_image_context_omitted` per image.
Storage readback does not prove model visibility. In the isolated receiving
case, user and linked tool-result PNGs reached the model with exact MIME and
bytes; the assistant PNG did not. This limitation concerns that verified default
mode; it does not establish that every native format or serializer omits them.

Before importing portable history into Antigravity, the selected native HOME must
already contain the normally initialized native conversation index. Start `agy`
normally and complete its own setup first, then close sessions using that profile
before importing. Git Harness does not initialize an unused profile or overwrite
an active writer. A preflight refusal names the unavailable executable, profile,
selection or inactivity check; a post-publication uncertainty still forbids retry.
