# TASK-003 independent review, round 2

Reviewer: reviewer/1. Date: 2026-11-27. Result: accepted.
Exact corrected implementation: `0288a703ee97c4cc2076b96033c97ed18ca83f22`.
Reviewed isolated `git archive` extraction `/tmp/git-harness-review-TASK-003-round2`.
All product verification ran from its `works/`. Dependencies TASK-002 and TASK-017
are in `tasks/done/developer/`. Round 1 history remains in `review.md`.

## Corrections verified

- Default `.harness` and custom session-directory targets resolve the project
  launch root. Added integration tests verify project and session-directory
  targets and discovered launch directories. Explicit file targets retain their
  own parent. Documentation now matches FEATURE-002 R1.
- Selected harness records require a nonempty session ID; tmux is rejected as
  the current harness. The malformed input from round 1 returns exit 2, a short
  stderr error and no stdout or filesystem mutation. No uncaught KeyError.
- `verification.json` correctly identifies Python 3.12.13, matching the supplied
  portable test log. Collection uses uv. Original incorrect metadata and original
  test output are retained in round1 files, with the error explained in findings.

Independent `review-repro.py` output on the corrected revision:

```text
directory=.harness; expected launch=PROJECT; actual=.
directory=custom-state; expected launch=PROJECT; actual=.
malformed selected harness: exit=2
```

## Acceptance and checks

All task criteria pass. Target resolution covers project/session-directory/file
forms, custom names, precedence, invalid names, aliases and ambiguous layouts.
Atomic registration preserves saved native IDs, strips obsolete runtime endpoints
and rejects ambiguous/unverified ownership. Same-runtime idempotence, same-native-ID
resume, stale hooks, PID reuse, boot mismatch, lock contention/process death and
publication faults have passing synthetic/OS tests. Check is read-only and reports
unknown availability honestly. Init/check use separate command modules; shared
registration stays in session.py with adapter-specific discovery behind its interface.
No dependency change or product modification was made during review.

Independent commands and results, Python 3.13.0 on macOS:

- `uv sync --locked --dev`: passed.
- `uv run --locked pytest -q`: 359 passed, no skips, one native deselection;
  98.97% combined coverage, 176/180 branches covered.
- `uv run --locked python /PATH/TO/probes/TASK-003/review-repro.py`: corrections
  reproduced as above, expected invalid-registration stderr.
- `uv run --locked ruff check src tests scripts`: passed.
- `uv run --locked ruff format --check src tests scripts`: 65 files formatted.
- `uv run --locked python scripts/lint_workflows.py`: passed.
- `uv build`: wheel and sdist built.
- `uv run --locked python scripts/verify_distribution.py`: 23 checks passed.

Accepted scope is registration/check core. Native discovery/probe adapters and
trigger/history inspection remain explicitly unsupported or unknown pending their
own tasks. No native acceptance or release claim is made; TASK-018 remains open.
The owner root LICENSE modification is untouched.
