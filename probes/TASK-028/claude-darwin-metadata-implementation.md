# TASK-028 Claude Darwin metadata source component — developer/1

Manager authorized the minimum pinned known-PID metadata/domain/pin port and
existing ordinary/import fixture preparation. This component implements the
runtime reader first; native fixtures and job selection are not changed here.
It is not actual Claude/macOS acceptance or a completed coherent adapter port.

The existing metadata reader selects a Darwin known-PID branch. It captures
process birth, executable and cwd with existing psutil, hashes only that
executable, requires the pinned Intel bytes, and obtains the exact native birth
string through system ps lstart with C/UTC and the pinned1000ms command bound
inside the existing caller deadline. The same PID/birth must remain current.
The returned private four-tuple and Observation shape remain unchanged.

The literal Darwin domain and C-locale birth grammar come from the integrity-
verified pinned source [inventory](claude-macos-metadata-inventory.md). Fresh
region hashes also map native session publication to the same birth/domain
functions. No native file emission is claimed. The selected profile/session
readers, stable rereads, ownership/mode/namespace checks, version/kind/entrypoint,
SID/status/cwd checks and existing captured owner/receipt logic are retained.
The token remains process metadata, not activation or cleanup authority.

The import activity reader uses the platform's native domain/token grammar and
its existing bounded published-record/PID checks. Live matching writer still
refuses overwrite, a dead known record remains inactive, and mismatched token/
domain remains unknown. Linux token/domain behavior is equivalent to the prior
conditions. The supervisor and exact binary hash selectors add only Mac Intel;
unknown platform/build refuses. No new dependency, process census, interface,
history layout, Channels mechanism or native request is added.

Verification from `works/`, ordinary Python/system ps only:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_claude*
uv run --locked ruff check src/git_harness/harnesses/claude/metadata.py src/git_harness/harnesses/claude/supervisor.py src/git_harness/harnesses/claude/import_activity.py tests/unit/test_claude_darwin_metadata.py tests/unit/test_claude_metadata.py tests/unit/test_claude_supervisor.py tests/unit/test_claude_import_activity.py
uv run --locked ruff format --check src/git_harness/harnesses/claude/metadata.py src/git_harness/harnesses/claude/supervisor.py src/git_harness/harnesses/claude/import_activity.py tests/unit/test_claude_darwin_metadata.py tests/unit/test_claude_metadata.py tests/unit/test_claude_supervisor.py tests/unit/test_claude_import_activity.py
```

598 PASS13.57s/Ruff+format7 PASS. New controls exercise exact known PID/pin/cwd/
native string/domain, malformed/absent/wrong-platform output, command failure,
permission/timeout, changed process birth, expired deadline, file publication
with native token/domain, and live/dead/foreign import activity. The real ordinary
Darwin test refuses the current Python binary until its synthetic pin is selected,
then verifies the actual product reader against system ps without a Claude
process. Existing Linux fixtures explicitly select their original token/domain
model on every host. [Controls](claude-darwin-metadata-controls.json) preserve
profile readers and Observation AST, plus the private tuple shape.

Next: existing ordinary/import OS fixture controls and source timing audit;
mapped acceptance also contains Channels, which must not be silently omitted or
counted as proved. Coherent source goes to the original reviewer before any
manager-selected Claude actual execution. Codex reviewed24e3deee actual47069871873
is independent and explicitly excludes this component. TASK-028 WORK, TASK-016
held; Pi2567ca8d/Agy90245489/OC11878ce1 retained. No local native client, extra
session, run/retry, push, dispatch, release or archive.
