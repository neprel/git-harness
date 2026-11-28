# TASK-011 private terminal component and process policy review

Reviewer: reviewer/1. Runtime18b19e1; test correction78a915a. Scoped component
accepted with its explicit presentation-only boundary. No blocking defect found.
TASK-011 stays in work; public adapter/capabilities remain unsupported and unchanged.

Independent isolated snapshot: /tmp/git-harness-review-TASK-011-78a915a/works.
Commands execute there with locked uv and Python3.13.0:

- pytest of test_codex_terminal/api/history/storage.py:197 pass in2.16s. Process
  exit1 is the expected repository-wide coverage floor applied to a subset
  (15.85%), not a failing test. No whole-suite coverage pass is claimed from it.
- pytest test_codex_terminal.py with module-only coverage/reset/fail-under100:
  96 pass; coverage report115 statements/56 branches, all covered.
- Ruff on terminal.py and terminal/storage test modules: pass.

All12 copied native plain/styled frames independently match original second-run
probe bytes. Built wheel2da97555 hash and all64 runtime files match exact78a915a
source. Runtime source has no difference between18b19e1 and78a915a. The latter
only closes two test SQLite connections after transactional commit; it changes
no storage implementation. Executor's1888 Mac/Linux full-suite and distribution
reports remain executor evidence; reviewer did not repeat that full matrix for
this isolated private addition. No native client/tmux or paid inference executed.

Source inspection checks exact full canonical SID, plain/styled agreement,
geometry/cursor, one supported single-line layout and attribute-aware placeholder
versus literal text. It returns VisibleInput only and performs no I/O. Unknown
formats, other harness/SID, narrow/ended/incoherent frames, controls, styled or
mismatching draft and unsupported Unicode/modes are refused. No public adapter
uses it. Actual Ready-with-draft matches only expected draft, never empty; the
actual restored composer row30 with metadata cursor21 correctly returns None.
That negative control preserves evidence rather than repairing an inconsistent
snapshot. Visible text matching cannot establish whole composer, attachments,
modal absence, actual OS ownership or native activation identity.

fresh-process-policy.md agrees with the approved conservative path: ordinary
launch/default unchanged, legacy exact process/birth and one SID/target,
no same-process activation replacement, no first-target predecessor gate,
selection separate from authority, managed daemon reuse unknown without proof.
An unpaired End refuses all automatic mutations and still reaches its refusing
stop step after sync failure; it never falls back to expected_owner=None user
stop. Explicit stop/gc does not satisfy automatic lifecycle acceptance. A-B-A
focus return is not a new-label or optional004 activation-support claim.

This policy is suitable as a safe implementation boundary. It does not authorize
mode changes, a hook protocol or public capability; its unsupported automatic
finalization remains an open task acceptance item. Next implementation may reuse
existing config/history/owner boundaries under manager scope. Public terminal
admission needs independently verified native process/SID, whole supported input
state and existing shared pre/post-paste checks. No new framework or broad native
campaign is required or authorized by this review. Prior findings remain intact.
