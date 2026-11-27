# AS-003 implementation evidence

Executor: developer/1. Date: 2026-11-27. Scope: approved FEATURE-001,
FEATURE-002 R1-R3/R5-R6 registration/check core and FEATURE-003 adapter boundary.
AS-002 and AS-017 are accepted. Owner continuation and native manager round trip
were verified before implementation. AS-018 remains open.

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

48 new isolated tests extend the accepted 308-test suite. They cover the three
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

[verification.json](verification.json) records 356 passes, no skips, one explicit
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
until AS-005/AS-008 implement those stores. This task makes no native support or
native acceptance claim. Locks have actual macOS process tests; Windows integration
is not claimed. Public behavior and the proof protocol are documented in
works/docs/registration.md for subsequent adapter tasks.
