# Antigravity integration under verification

The `antigravity` choice is present, but advertises no supported capabilities
until the native/Core gates pass. The current artifact pin is Linux ARM64
Antigravity CLI1.5.20. Other platforms/builds refuse native operations. No extra
runtime dependency is used.

The implementation uses the existing TUI's native local API and a managed native
status command for current conversation identity. It captures the native
process, workspace and HOME independently of later callers. Configuration merges
only the statusLine definition, preserves other settings and the user's original
status command/output, and leaves native hooks unchanged. Disabled status-line
configuration stays disabled and cannot attest an active conversation.

Direct native launch requires the normal native variables
`ANTIGRAVITY_SERVER_CSRF_TOKEN` and `ANTIGRAVITY_CSRF_TOKEN` to contain the same
nonempty local value before `agy` starts. Values are read from the target process
for delivery, never saved in a descriptor or credential store. Optional exact-ID
launch uses the native `--conversation ID` form. Fresh `run` is unsupported: this
CLI exposes an empty conversation ID until the first natural user turn; Git
Harness does not manufacture a prompt for registration.

Legacy registration remains conservative on same-process clear/fork/switch:
changed/empty identity withdraws the old view; an unpaired callback cannot adopt
a newer Core owner. No terminal safety is attested. Unconfirmed admission remains
uncertain with no resend. Native Stop means an execution loop stopped, not process
exit. Existing workers check their original process binding; explicit sync/stop
and stop --gc remain available. Automatic final checkpoint/clear/switch/lifecycle
parity is not yet accepted.

History reads use complete coherent SQLite backups, exact native-row cursors,
portable provenance and explicit losses. Strict WAL previews remain unsupported.
The private summary/cache publisher supports fresh files and selective insertion
into an existing inactive native index. It preserves existing records, extra
tables and unknown cache entries, and requires checks of known Native/Core
writers. It does not establish Core writer authority or native admission.
`write_history` remains unsupported pending complete native import/admission,
recovery and reuse verification. No lossless tool/image/compaction or complete
adapter claim follows from text codec tests.
