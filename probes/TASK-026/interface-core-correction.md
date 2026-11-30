# Core-restored origin correction — developer/1

Correct R1 recorded by original reviewer93fc4b9c against85d67dbe. A real Core
round trip in the next gate preparation first reproduced the defect; the
original source/evidence remains in Git. Core persists bound history_context,
not the transient NativeSession.history_path. Requiring that transient field
made restored probe/read/send refuse despite valid origin.

Antigravity alone now derives the native history path from captured HOME and
native ID when the transient path is absent. An explicit mismatched path still
refuses. storage.read opens the derived original path; later caller HOME is not
used. No common service/schema/ownership guard or capability was changed.

The product regression invokes registration.main, writes the actual Core
registration/owner/context proof, restores native_session with no history_path,
checks exact original HOME/target and current probe, and reads a real candidate
SQLite file through Adapter.read_history. An empty-ID callback then withdraws
that view, makes the restored probe unknown and leaves the descriptor intact.
Native ancestry is mocked; Core/metadata/SQLite I/O are real. No Native runs.

Verification of corrected source:

- Full portable pytest: macOS2943PASS/12deselected/90.08%/97.05s;
  interface-core-macos.log.
- Full portable pytest on Linux ARM using the installed exact current wheel:
  2943PASS/12deselected/90.15%/115.17s; interface-core-linux.json.
  Native absent/0executions/no mounts/ports/network none/QA removal verified.
- Ruff check and format src/tests PASS. uv build --no-sources PASS; exact106
  wheel/sdist source bytes and extracted registry import PASS, no capabilities
  advertised. Artifacts recorded in interface-core-package.json:
  wheel4e0c375df798cf01d354297027317a839ec31b51abcb7c9447a12b66e5cadfc1,
  sdist548a086ba2345f7ee8ff0f73890a3cc8bee54a17e20ac6b174ca8738f5abe854.
- Current artifacts pass29 existing isolated installed distribution checks;
  interface-core-distribution.log.
- Exact corrected439-input source manifest interface-core-manifest.json:
  a48b643226d63ac08d6d69584e5b5b1f9a417b640cd7d8fb0867489b201d7fda.

Reproduce from works/: build to /tmp/task026-interface-core-dist, run
interface_core_prepare.py and interface_core_package.py with uv run --locked.
R1 is returned to the original reviewer, not self-closed. TASK-026 remains in
work/incomplete; full native integration/lifecycle/import/recovery/reuse open.
Root owner AGENTS/LICENSE edits remain untouched. No Native scope exists yet.

## Independent corrected component review — reviewer/1

PASS exact1742dd7a for the interface component checkpoint and R1 correction.
The None-only exception preserves explicit mismatched-path rejection; storage
uses validated original HOME/nativeID, not the later caller HOME. The actual
registration->read_registration->native_session->probe/read regression passes,
including empty-ID withdrawal. No common ownership/schema/capability change.

Independent checks:86 focused product/preparation tests PASS, including the real
Core bridge and explicit path mismatch; Ruff check/format PASS261files. Earlier
independent full baseline2942PASS remains baseline, not corrected-run evidence.
Read corrected full2943Mac/Linux reports and29installed-check result; verified
all439manifest hashes (a48b643226d63ac08d6d69584e5b5b1f9a417b640cd7d8fb0867489b201d7fda),
exact106current source bytes in both rebuilt artifacts and their recorded hashes,
and independently imported extracted wheel/empty capabilities. Linux QA absent.
Static pinned selection-descriptor reproduction matches committed proof exactly.

The first focused15tests all passed, but the command exited1 because the global
85%coverage rule applied to a subset; repeat --no-cov passed15/exit0. Broader
86focused command also passed/exit0. No assertion failure or native execution.
R1 is closed for this component checkpoint; original finding remains preserved.
This does not accept wholeTASK026, native admission/import/lifecycle or writer.
Task stays with original developer/reviewer; reviewerNative0.
