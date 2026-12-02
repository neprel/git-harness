# Product interface and fresh selection component — developer/1

Source-only partial implementation under approved CHANGE-010/FEATURE-012 R1-R5.
TASK-026 remains incomplete. No native execution or capability claim follows.

The common registry now exposes `antigravity`; supported capabilities are empty.
The adapter delegates to its own configuration/current-view/registration, native
receipt delivery and coherent SQLite reader. Common services are unchanged.
The native status command captures its pinned original ancestor, PID/birth,
workspace, HOME and configured DIR/FILE or explicit canonical Core target.
Delayed observations cannot replace a newer view; empty/changed IDs withdraw the
old generation. Legacy Core refuses live-process replacement. Probe/send compare
the captured original view and owner; a changed view after possible admission is
uncertain and is not retried. No terminal submission authority is asserted.

Configuration selectively wraps the user's status command with the installed
Python guard, preserves unrelated settings/hooks and disabled status settings,
and execs the user's original shell command with the native stdin/output.
One shared observation/registration budget is capped at1s inside the native5s
status-command lifetime. Process loss/refusal still delegates original output.
Native hooks are unchanged; Stop is not treated as End. Existing worker process
bindings and manual sync/stop/GC remain. Lifecycle/final-checkpoint acceptance is
open. Fresh run and strict WAL dry-run are explicitly unsupported. Exact-ID
launch uses the normal native server/client environment pair, kept in process
memory and never written into Core state. Wrong pin/config refuses clearly.

`selection.py` adapts applicable MIT session-migrate summary/cache construction
with notices. The actual captured21-column SQLite schema is retained as a test
fixture. Pinned1.5.20 descriptors verify the summary/map fields and CLI17,
CASCADE4, IDLE1 enums: see inspect_selection_schema.py and
selection-schema-proof.json. This verifies source shape, NOT native admission.
The private publisher creates whole, exclusive candidate DB/summary/cache files
only for a caller-owned fresh inactive profile; it preserves every existing
file and rolls back only its own created inodes. Full existing-profile
transaction, Core writer admission, recovery/reuse and native receiving context
remain open. Public write_history remains unsupported.

## Verification

- `uv run --locked pytest`: macOS2942PASS/12native deselected,89.90% coverage;
  full output interface-macos.log. Prior full unit2616PASS preceded four added
  generation/uncertainty/launch/delegation regressions.
- Same full portable command in isolated Linux ARM:2942PASS/12deselected,
  90.04% coverage,111.03s; interface-linux.json. No skips/native binary/native
  execution. Network none, no mounts/ports, container removal verified.
- First Linux attempt had36 failures: stale image-installed package metadata
  rejected installed guards, and workflow files were absent from the snapshot.
  Preserve interface-linux-first.json. Corrected QA snapshot includes workflows
  and installs the exact current wheel offline with --no-deps before testing.
  No product behavior was changed to relax those checks.
- `uv run --locked ruff check src tests` and format check:PASS.
- `uv build --no-sources --out-dir /tmp/task026-interface-dist`:PASS.
  All106 package .py/.ts files match wheel and sdist exactly; extracted-wheel
  registry import verifies empty Antigravity capabilities. interface-package.json
  records artifact hashes. MIT notice packaged. Root LICENSE unchanged.
- Existing verify_distribution.py in an isolated works/ tree with only these two
  artifacts:29PASS; interface-distribution.log. The first direct invocation
  refused because the shared dist/ also contains old0.1.0 artifacts; none were
  removed. No publication/install into user environment.
- Pi's current-source acceptance input count changed95->106 to include the
  actual package; historical native evidence/fixtures are unchanged.

Reproduce from works/: build to /tmp/task026-interface-dist, then
`uv run --locked python ../probes/TASK-026/interface_prepare.py` and
`uv run --locked python ../probes/TASK-026/interface_package.py`.
The exact tested439-input source snapshot is interface-manifest.json,
SHA256504e3d52998a8b53c22db00f1a5be1f87c659eb737123c819e6aeae742248ca4.
The preparation driver verifies every input before extraction/use. Builds and
QA do not execute Native. Next: original source review and a separately reviewed,
finite fresh complete-selection + installed PRODUCT Core resume case. No native
scope is currently available; old case drivers are consumed.

## Independent partial review R1 — reviewer/1

Required correction to85d67dbe before component acceptance. Developer reported
the Core restore defect during indexed-gate preparation; reviewer independently
confirmed exact committed85d67dbe runtime module loaded separately from Git,
without modifying the developer's in-progress correction or product files.

P1: common native_session restores captured history_context but intentionally
omits transient history_path. Original Antigravity context() requires exact
non-None history_path, so a Core-restored registration cannot pass current probe/
read/send integration. Exact-source reproduction with otherwise valid captured
HOME/ID/view/owner and history_pathNone raises 'captured history path differs'.
Passing direct-session tests do not establish actual Core restoration behavior.

Minimum adapter-only correction: derive missing path from validated captured
HOME/nativeID for restored sessions; still reject any explicitly different path.
Verify real registration->read_registration->native_session->adapter probe/read
roundtrip, not only the transient discovered object. No common relaxation/new
framework or Native replay. Developer's current working edits are preserved.

Independent baseline portable run completed2942PASS/12deselected,89.82% coverage,
32ResourceWarnings/94.31s. It began before correction and is baseline evidence,
not acceptance of the pending corrected binding. No product checks failed, but
full passing suite missed this Core boundary. ReviewerNative0; task remains with
original developer/1 and same reviewer for corrected exact source/package review.
No new Native authority/whole026acceptance; prior findings/raw evidence preserved.
