# Codex contract compatibility

Current correction source `bc11fae9` addresses independent R1 actual executable/
entry binding. See [correction evidence](correction-round1/README.md). Initial
submission and results below are historical; independent re-review is pending.

Executor developer/1. Source `9e5e8f44` contains exactly nine Codex runtime files,
nine affected test files and the private installed-wheel reproducer. Task TASK-041
uses owner-approved CHANGE-012 artifacts at `6180aaa7`; dependencies TASK-011 and
TASK-028 were confirmed in close/developer before work. No other adapter, common
ownership/history guard, public option, dependency, workflow or native provisioning
was changed. Independent review and manager closure are pending.

## Changed behavior

Codex capabilities and registration now select required Linux/macOS interfaces
without a CI CPU tuple. Owned executable verification still resolves a real
executable regular file; embedded discovery and private presentation probe retain
regular-file/process checks. Preselected binary SHA allowlists and their platform
digest selector are removed. Existing process PID/birth/UID/executable/argv/cwd,
peer, native home, selected registration, root/session and repeated snapshot
checks remain. No native client is started by probe/send/configuration.

RPC, rollout/index and opaque-context handling no longer reject a different
application release. Release observations are diagnostic: a changed release may
pass the same actual contract, and absent/unusable release metadata stays unknown.
Actual required RPC fields and malformed protocol/identity failures still refuse;
no failed/uncertain admission is retried or converted to success.

New thread, SessionStart and history origins retain observed release metadata.
Actual import configuration resolves both the existing provider and observed
backend release in the same already-authorized bounded backend operation; fresh
rollouts use that observation instead of stamping the old constant. A direct
serializer with no observed release records unknown. No extra backend is added.

Existing opaque history contexts are Core's immutable receipts. Reads preserve
validated existing bytes exactly, including their original observation; only new
contexts capture new provenance. An old release string is not a veto. Source,
SID/cwd/home, internal context schema, codec identifiers and prefix/cursor proofs
remain binding. The existing legacy/paginated codec IDs remain unchanged; updating
application metadata cannot bypass a previously sealed prefix. No history migration
or historical fixture rewrite is included. The old VERSION constant remains only
historical tested-version information/internal codec naming, not runtime policy.

## Verification

Environment: Darwin arm64, Python3.13.0, existing locked uv dependencies. All product
commands ran from works/. Exact hashes and results: [verification.json](verification.json).

```
uv run --locked pytest --no-cov -q tests/unit/test_codex*.py
# Final642 passed in6.74s
uv run --locked pytest
# Final5032 passed,18native deselected,61warnings in115.36s; branch90.95%
uv run --locked ruff check src/git_harness/harnesses/codex tests/unit/test_codex*.py tests/conftest.py ../probes/TASK-041-codex-contract-compatibility/installed_config.py
uv run --locked ruff format --check src/git_harness/harnesses/codex tests/unit/test_codex*.py tests/conftest.py ../probes/TASK-041-codex-contract-compatibility/installed_config.py
# Ruff pass;32files already formatted
```

[Final portable output](portable-macos.log) preserves test and coverage results.
[Initial portable output](portable-macos-initial.log) records5031pass before the
final immutable-context preservation regression. No required test was skipped;
the18 native tests are explicitly outside this ordinary portable execution.

Regressions cover changed RPC/thread/rollout application releases, changed native
build bytes, platform support independent of CPU, actual release provenance in
imports/origins, unknown observations, changed index release and existing opaque
receipt bytes, fresh contexts, both existing codec modes and unchanged sealed
prefix refusal. Existing peer/process/root/foreign-session/malformed RPC/stale
callback/uncertain admission and installed helper guards remain exercised by the
focused suite; the full suite checks affected configuration/history composition.

Installed-wheel reproduction (no publication or global installation):

```
uv build --wheel --out-dir /tmp/task041-codex-final-dist
uv run --locked python ../probes/TASK-041-codex-contract-compatibility/installed_config.py /tmp/task041-codex-final-dist/git_harness-1.0.0-py3-none-any.whl
```

[Final receipt](installed-config.json) verifies the private wheel's origin is
inside its temporary venv, Codex config dry-run leaves every file unchanged,
normal installation is idempotent, user AGENTS/hooks/settings are preserved and
the existing installed Git Harness invocation verifies successfully. All Codex
module bytes in that wheel were compared to final source. The probe uses offline
cached ordinary dependencies, private HOME/config/launch directories and a fake
Codex sentinel which would fail and record any native invocation; actual count0.
Its venv/processes are removed on completion. [Initial receipt](installed-config-initial.json)
is retained separately; it is not the final wheel's hash. Existing published1.0.0
and owner configuration were not modified by this private same-version build.

Only explicit owned paths were staged/committed after manager/reviewer index
coordination; exact committed set and empty index were verified. Root LICENSE
remains SHA256 fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
Owner overlay, migration files, other agent files and archived/upstream evidence
were preserved. No new task lifecycle transition occurred before authorization.

## Limits and next step

This proves ordinary contracts and private installed configuration on arm64,
not actual latest Codex native compatibility or live fleet readiness. No native
client, inference, user configuration, hosted CI, push, publication or new session
was used. Actual latest provisioning and isolated native integration follow the
separate tasks, including TASK-044. Legacy codec names, source provenance and
old test evidence remain historical/internal data, not current build allowlists.
