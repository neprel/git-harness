# Initial read-only findings

Manager2026-12-17 inspected current config staging/ignore and supervisor history metadata. FileEdit.apply uses tempfile.mkstemp with .git-harness-config- prefix, writes/fsyncs, atomically replaces destination and unlinks temporary in finally. Absence after successful config is expected. artifact_ignores emits patterns from snapshotted GIT_HARNESS_DIR/GIT_HARNESS_FILE, covering bare explicit descriptors and conventional subdirectories.

Actual git check-ignore --no-index confirms .git-harness-config-example, .harness/.agent.json.runtime/owners.json and history/.index.json.runtime/mutation.lock ignored. agent.json, history/index.json and the canonical JSONL segment are not ignored. No file changes were made.

Metadata-only traversal of actual supervisor index found absolute home/launch_directory only inside the two opaque session history_context objects; no conversation content was copied. Existing Codex/Claude/Pi/Antigravity context decoders require canonical absolute paths and native-origin matching. Simply replacing strings would fail current contracts. OpenCode origin/profile/database references require corresponding investigation. The owner wants machine-neutral shared metadata and usable context across computers. Exact portable/local binding design and old-format treatment are not yet approved.
