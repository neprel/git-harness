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
not a saved change or replacement of the HOME configuration. Configuration removes
only its recognized obsolete bulk-checkpoint Stop command from `.agents/hooks.json`,
preserving user hooks and other events; it does not create a new hook file. Launch Native with the exact absolute
`agy --settings PATH` command printed by configuration; use that same path from
nested directories. Run configuration in each actual Native launch directory
so its local status integration is selected. Optional run selects the closest configured ancestor file.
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
Before that first SID, managed launch may save only the actual endpoint. This
pending address is not a registered conversation and cannot start workers or
supply SEND authority. A status observation from that selected standalone
frontend supplies its actual SID/model/state; a different endpoint cannot take
over. Shared same-endpoint frontends without a Native discriminator are not
qualified by this standalone route.

The TUI also runs with only the server token, but the native sender then has no
client credential and returns definite non-delivery. Messaging remains native-only;
a saved pane never permits terminal injection or composer parsing. Keep the native
client configured for its supported send interface. Native admission uncertainty
never permits fallback or an automatic retry.

Native status from the selected standalone frontend can update its SID after
clear/switch, without a private epoch or owner file. Empty SID withdraws current
conversation/model/state; missing model/state does not inherit another SID's
values. Native Stop means an execution loop stopped, not process exit.

Optional run retains its actual child and original source in memory. After child
exit it attempts guarded final sync; its parent separately cleans only the exact
workers it created. Exact-ID resume uses the saved read origin's workspace/HOME.
Old callbacks cannot fetch today's worker handles, including same-process A→B→A.
Explicit `sync`, `stop` and `stop --gc` remain available.

Managed run exports a stable completed prefix every five seconds and on observable
exit, without stopping the UI or a shared backend to force inactivity. Startup
catches up persisted records after a missed exit. Status callbacks only publish
actual same-frontend selection/model/state; they perform no bulk history or worker
lookup. For direct Native sessions use explicit `sync` or a later managed run.
An incomplete abrupt-exit turn may remain unavailable if Native did not persist it.
The changed parent/callback paths require actual Native TASK-108 qualification.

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
