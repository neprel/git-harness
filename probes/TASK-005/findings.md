# TASK-005 worker and stop evidence

Executor developer/1, 2026-11-27. TASK-003 is independently accepted. TASK-004
correction was prioritized and accepted before this task resumed. The owner naming
migration was paused for, independently accepted as TASK-020, and explicit manager
continuation was received. Task IDs, assignments and review history are preserved.

## Scope and implementation

Shared worker management is in works/src/git_harness/processes.py; stop remains a
separate command module. The APIs initialize foreground/detached workers, publish
actual worker PID/creation time/cwd/public arguments, hold equivalence leases, and
verify readiness before background success. UUID4 hex filenames are independent of
optional duplicate names. Name/log/background do not change execution equivalence.
Private bootstrap arguments are removed from public metadata; recorded commands
are never automatically executed. Explicit logs append; no default log is created.

Publication uses atomic exclusive hard-link creation and private files. Existing
ignore rules are preserved. Stop and publication serialize under the canonical
target lock. Closed contexts mark private proof closed before releasing the lease;
cleanup does not deadlock with a stopping parent holding that lock. Main-thread
workers receive graceful default SIGTERM handling without replacing custom
handlers. Foreground Ctrl+C and startup failures release leases and metadata.

Check lists IDs, names, PID, running/stale/unknown and optional metadata without
rewriting files. Unknown/malformed/unreadable records are preserved. Selectors
support exact names (all matches) or unambiguous UUID prefixes, reject ID/name
collisions, and never silently treat unknown selection as success. Stop rechecks
boot/process/arguments/ownership immediately before psutil's PID-reuse-protected
terminate. It waits within the bounded budget and preserves records on timeout.
It preserves agent.json, native IDs, history and native runtime endpoints; it
never terminates the harness. Hook guards include exact runtime process proof,
so delayed same-native-ID cleanup cannot stop a new runtime.

The common API and its caller obligations are documented in works/docs/workers.md.
Watcher/timer scheduling, event batching, native availability policy and delivery
loops remain their owning tasks; their CLI execution remains unsupported here.

## Distinct OS ownership correction

Commit `ef85ef4` contains the narrow existing ownership defect correction and
standalone regression tests. See [boot-identity.md](boot-identity.md), original
[reproduction](boot-identity-repro.json) and [fixed evidence](boot-identity-fixed.json).
Minimal PATH made uuid.getnode choose different random nodes across processes.
The new versioned OS boot proof is stable across actual macOS parent/child
processes, strict about legacy/malformed proof, and fails closed on unprovable
identity. Linux kernel source semantics are documented; actual Linux execution
is left to the hosted matrix. Windows runtime proof remains unverified. No actual
OS boot proof, native transcript, credentials or sensitive session data is stored
in this probe.

## Verification

43 new isolated regressions extend the accepted 406-test suite. Ten standalone
boot tests cover real minimal-PATH parent/child identity and parent registration
verification, old/malformed proof, foreign boot, unsupported platforms and invalid/
nil Linux source. Worker tests use actual disposable Python processes and synthetic
native owners: actual PID/timestamp/cwd, private UUID publication, name/ID selection,
duplicate equivalence, collision fault injection, logs, initialization failure,
startup readiness/deadline, graceful/timeout stop, PID reuse, owner death/change,
delayed hook/new process with the same native ID, concurrent initialization/stop,
closed context races, metadata snapshots and unknown inspection preservation.
No native harness or inference is involved.

The reusable test cleanup helper was hardened for macOS EPERM on already reaped
private process groups. It still fails if a live child cannot be signaled. The
regression verifies both cases; no product signal policy was relaxed.

Reproduce from works/:

```sh
uv sync --locked --dev
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
```

[verification.json](verification.json): actual uv interpreter Python 3.12.13,
449 passes, no skips, one native deselection, 94.57% combined coverage and branch
coverage above 85%. Ruff/format/workflow lint and wheel/sdist builds pass.
[distribution.json](distribution.json): 23 clean install/API/uvx/tool/native-Git
checks pass. Built wheel source bytes equal the final working product source.
[portable-tests.log](portable-tests.log) retains test output. TASK-018 remains open
for native lifecycle/delivery/resume/all-route gates. No dependencies, root
LICENSE, current requirements, release tags, publication, agents or threads added.

The historical processes-draft.py is unverified checkpoint material, not runtime
code or final evidence. Current implementation and tests are only in works/.
