# TASK-024 independent acceptance, round 2

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`, 2026-11-28.
Product `f8d9be81d79f9757802989b8dcd2e0565a2bcd61`, evidence `f8863d9`.
**Accepted. R1 launcher misclassification resolved.**

## Correction verified

Recognition now examines the executed git-harness program or actual Python/PyPy
script/module/managed-code operand. uv/uvx and python -m uv parents do not count
as workers. Existing interpreter flags and managed invocation remain supported;
no cleanup/identity/CLI behavior changed in this correction.

Unchanged [original reproduction](../review/reproduce-uv-launcher.py) now returns
exit0, cleaned1/skipped0/failed0 and no remaining records, with distinct real uv
launcher/worker PIDs: [result](original-repro.log). Owned processes are reaped.
The new real uv+worker+CLI regression and three launcher-argv cases pass; actual
unrecorded workers still report unknown. Prior failed evidence remains unchanged.

## Acceptance criteria verified

Combined initial source review and final correction cover the stated local scope:

- Current-user actual worker discovery across two targets; explicit target
  including . restricts scope; no registry, daemon or filesystem crawl.
- Old/different owner, ended/restarted owner and removed registration cleanup
  without native availability. Current worker/native/unrelated processes remain.
- Existing record/proof/PID/birth/argv/lease checks, final recheck under target
  lock, shared finite graceful deadline and confirmed-exit/stale removal.
- Missing/unreadable evidence and uncertain inspection reported/skipped;
  partial stop failure preserves records and continues independent cleanup.
- Ordinary targeted stop/callback paths and selector behavior remain compatible;
  gc+hook/owner/worker selectors rejected. Counts/IDs/quiet/verbose and exit5/1
  incomplete-cleanup behavior verified. History/registration/native IDs preserved.
- Actual disposable-worker CLI smoke and uv launcher regression pass on both
  platforms in the full suite. No native client or inference required.

## Independent exact-revision checks

Exported product with git archive to `/tmp/git-harness-review-TASK-024-r2`;
all product checks execute from works/ with uv.

- macOS CPython3.13: **1436 passed**, one deliberate native deselection,
  8 warnings; actual branch **85.62407132%**.
  [Full log](full-portable.log), [coverage](coverage.json).
- Actual Docker LinuxARM/Python3.12.12: **1436 passed**, actual branch
  **85.80980684%**, Ruff passes. [Report](linux/report.json),
  [commands](linux/commands.json), [full log](linux/full.log). Exact image/archive/
  driver match submitted evidence; network none, no mounts, cap-drop ALL,
  no-new-privileges and finite bounds. Container removed.
- Ruff check/format, workflow lint, build and **29 installed distribution
  checks pass**: [commands](checks.json), [distribution](distribution.log).
- Three changed wheel modules and four sdist source/README files match exact
  snapshot bytes; both artifact hashes equal developer evidence.
  [Artifact verification](artifact-verification.json),
  [source/platform verification](verification.json).

No runtime dependency/pin/native capability, native execution, product edits,
publication or current-spec/archive changes by review. LICENSE and peer source
changes preserved. All review checks/resources ended. TASK-024 moves to
done/developer; manager handles CHANGE-005/current-spec synchronization.
