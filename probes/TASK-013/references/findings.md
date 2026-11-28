# TASK-013 configured references and captured context

Code `3c8a108b0d79d7cb70b5e53001af16df7a282ba4`; documentation
`65ae30e2d96f09a2e910caf6e5989cee99677794`. The latter changes only two
product documentation files; source/tests/workflows equality is verified.
Owner clarification in FEATURE-002 R1/FEATURE-003 R2 and approved CHANGE-004 D1
authorizes this shared correction inside current TASK-013.

The resolver uses frozen Environment.session_dir/session_file. It selects the
first regular file, completes absent directory prefixes, appends only FILE to
configured DIR, and preserves explicit configured FILE/JSON paths. No lookup
mkdir/init/process creation. Missing registration reads retain invalid exit2.
Init/new launch keep existing creation and launch-directory restrictions.

Existing runtime reads take the launch context only from the exact descriptor-
keyed parsed enrollment entry, then apply the unchanged strict entry validator
against that captured Target. NativeSession carries that validated context.
New invocation/successor checks still compare requested launch identity; intent
predecessor validation uses its own captured context. Retained enrollment entries
are checked for canonical target and typed tuples, not caller-derived future
launch context. They remain negative lost-proof/writer evidence only. No proof
repair or new persisted field/protocol. Worker status validates its captured
full typed enrollment/owner and canonical file; caller path spelling does not
replace worker context. Actual PID birth/argv/lease and callback proof remain.
GC keeps bounded recovery of removed direct/nested registrations and uses the
same configured completion for explicit non-JSON filenames.

Ordinary real Core registration/worker tests cover default/custom non-JSON names,
directory/file/symlink aliases, offline sender/absolute-file replies, current and
unknown native proof, missing exact entry despite retained ledger, unchanged
strict invocation guard/new launch rules, distinct predecessor/successor contexts,
worker status/current ownership/GC classification, missing paths and no creation.
These use neutral fake native adapters, real isolated process identity and held
worker lease; they are not OpenCode-native acceptance or inference.

Full tests at code revision:1449 pass on macOS Python3.12.13 and isolated offline
LinuxARM Python3.12.12, no skips/one native deselection. Actual branch coverage
85.308908%/85.524425%. Ruff/format/workflow lint/build/29 distribution checks pass.
The initial full run's missing-registration exit regression is retained in
mac/first-failure.log and corrected at the read boundary. Initial focused log
176 passes; the full final runs include all later alias/unknown regressions.
Linux container had no mounts/network and was removed. No native runs.

Reproduce from works/:

```
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py 3c8a108b0d79d7cb70b5e53001af16df7a282ba4 /absolute/unused-output-directory
```

Verification.json records package source hashes and exact evidence revisions.
Earlier native3ea7dcb/803527b observations remain unchanged and revision-qualified;
this correction does not reclassify them or enable public/native capabilities.
TASK-013 stays incomplete/work, TASK-018 open. Independent normal source assessment
requested from original reviewer. Root AGENTS.md/LICENSE changes preserved.
