# TASK-003 implementation evidence

Executor: developer/1. Date: 2026-11-27. Scope: approved FEATURE-001,
FEATURE-002 R1-R3/R5-R6 registration/check core and FEATURE-003 adapter boundary.
TASK-002 and TASK-017 are accepted. Owner continuation and native manager round trip
were verified before implementation. TASK-018 remains open.

## Changes and proof

Target resolution freezes conventions and canonical paths, follows the first
regular registration file without fallback on invalid content, supports custom
names and explicit new JSON files, and rejects ambiguous directory layouts.
Init/check remain separate command modules. Common operations live in session.py.

Publication uses an OS per-target lock and atomic fsynced descriptor replacement.
Local digest-indexed ownership proof is published first and retains the prior
descriptor proof on publication failure. New runtime files are private and
ignored through their own .gitignore. Existing user configuration is preserved.
Other native IDs survive; obsolete runtime endpoints are removed.

Concrete runtime proof combines a verified adapter runtime identifier, PID,
psutil process creation timestamp, and a local machine/boot digest. The core
rechecks process evidence after lock acquisition. The same process/runtime/native
identity keeps its label. A different runtime with the same native ID cannot
replace a live owner. Dead/reused PIDs and foreign-boot records are stale.
Delayed hooks with dead process evidence fail before descriptor mutation.
The proof is operational local evidence, not an authentication mechanism.

51 new isolated tests extend the accepted 308-test suite. They cover the three
target forms, conventions/overrides and invalid environment values, malformed
first-file precedence, aliases and ambiguous symlinks, all four saved harness
IDs, stale endpoints, same-runtime idempotence, same-native-ID resume, stale hook
rejection, PID reuse and boot mismatch, publication fault injection, lock
contention, actual lock-owner process death, collision retry, explicit foreign
session endpoint isolation, ambiguous discovery, hook evidence, and read-only
checks with stable exit/status/JSON behavior. Filesystem snapshots include bytes
and modification times. Synthetic adapters exercise the public dispatcher.

## Verification

Run from works/:

```sh
uv sync --locked --dev
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
```

[verification.json](verification.json) records 359 passes, no skips, one explicit
native deselection, 98.97% combined coverage, lint/workflow passes, wheel/sdist
builds and 23 clean-install/API/uvx/tool/native-Git checks. Full portable output:
[portable-tests.log](portable-tests.log). No native client or paid inference was
used. No dependency, lockfile, root LICENSE, current specification, release or
publication change was made.

Relocation repair: the old .venv/bin/pytest shebang still referenced the previous
physical checkout, despite an earlier ordinary locked sync. `uv sync --locked
--dev --reinstall` rebuilt all installed entry points at the new path. Final
verification used `uv run --locked pytest` successfully after that repair.

## Limits and follow-on tasks

Built-in adapters still expose no verified native capabilities. Fully explicit
registration works; automatic discovery returns unsupported until adapter tasks
supply verified runtime evidence. A check with no verified probe returns null
availability/unknown and exit 5. Trigger/history inspection returns null/unknown
until TASK-005/TASK-008 implement those stores. This task makes no native support or
native acceptance claim. Locks have actual macOS process tests; Windows integration
is not claimed. Public behavior and the proof protocol are documented in
works/docs/registration.md for subsequent adapter tasks.

## Round 1 corrections, developer/1, 2026-11-27

All required findings in [review.md](review.md) are corrected. Conventional
session-directory targets now select the parent project as their launch root,
including custom names; direct file targets retain their own parent. Added
regression tests verify default/custom directory forms and the launch directory
passed through discovery. Selected harness session IDs are validated separately
from endpoint records; tmux cannot serve as a selected harness. Malformed input
returns exit 2 and stderr without an uncaught KeyError or filesystem mutation.
The reviewer reproduction now shows both project launch roots and invalid exit 2:
[review-repro-corrected.log](review-repro-corrected.log).

The original verification metadata mistakenly captured system Python 3.9.6
while summarizing evidence outside uv. The original retained test log records
the actual Python 3.12.13 run. Current verification.json is collected with
`uv run --locked python`, identifies the actual 3.12.13 interpreter and matches
the new 359-pass log. Original submitted metadata/output are preserved as
verification-round1.json and portable-tests-round1.log. Independent round 1
review's Python 3.13.0 results remain in review.md. Latest distribution proof:
[distribution-round2.json](distribution-round2.json), all 23 checks passed.
