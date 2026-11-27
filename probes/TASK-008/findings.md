# TASK-008 storage verification

Product revision: `c10da1ce215dca8f0f5e2397211ae85e2aaa0e2d`.
Executor: developer/1. Independent review is required.

The pre-implementation [version-1 mapping](serialization-v1.md) defines the
neutral codec, identity, index, native cursor/projection boundaries and durable
publication rules. [reference.json](reference.json) records the pinned upstream
hashes; the reference files remain unchanged. Product attribution lists the
adapted model, JSONL/publication patterns and neutral validation, with the complete
MIT notice. No native format reader/writer was added to shared code.

## Implemented behavior

- Strict deterministic UTF-8/LF JSONL, source-qualified canonical identity and
  independent payload digests; duplicate text remains distinct. Allowlisted
  messages, supported images, complete linked tools/results and compaction
  summaries persist without raw reasoning/runtime/native envelopes.
- Explicit opt-in index; exact per-session validated cursors, verified import
  projection boundaries (including omissions), content-free losses and conflict
  detection. Imported native prefixes do not become new canonical events.
- Startup-frozen default/override segment limit, UTC publication dates, numeric
  sequence ordering, whole oversized records and rollback rejection. Closed
  canonical segments remain immutable; active appends preserve their exact prefix.
- One history-path OS mutation lease, private fsynced staging and journal, durable
  data before index, exact-boundary recovery and unresolved native-import intent.
  Unknown tails/edits/stages remain conflicts with bytes preserved. A journal
  published immediately before fsync failure retains its staged data for recovery.
  Stored cursors must still cover all canonical provenance, including prior sources.
  New history/runtime directory entries are fsynced before opt-in publication;
  directory fsync failures do not publish an index.
- Read-only `check` history status/counts; no transcript output or implicit
  enablement/recovery. Documentation covers API scope, retention/privacy and costs.

## Host verification

[verification.json](verification.json) records interpreter, coverage, artifact
hashes and source/wheel equality. macOS Python 3.12.13: 555 portable tests pass,
zero skips, one deliberate native deselection; combined coverage 92.51%, actual
branch coverage 85.86%. [portable.log](portable.log) retains the test result.
Ruff lint/format, workflow lint and diff whitespace checks pass. Wheel/sdist build
and all 23 clean-install/distribution checks pass; see [build.log](build.log) and
[distribution.log](distribution.log).

From `works/`, reproduce with locked uv:

```sh
uv sync --locked --dev
uv run --locked pytest
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
```

The requirement map is `works/docs/testing.md`. Tests cover malformed codecs,
source/cursor/payload conflicts, lossy imported prefixes, repeated messages,
tools/images/compaction, opt-in/read-only inspection, size/date/rollback rotation,
journal/data/index/import interruptions, corrupt indexes/staging and a real
cross-process shared lease across different registration filenames.

## Docker Linux verification

[linux-verification.json](linux-verification.json), [linux-commands.json](linux-commands.json)
and [linux-coverage.json](linux-coverage.json) record the exact final revision and
snapshot hash, pinned uv image, Linux aarch64 Python 3.12.12/kernel, empty mounts,
disconnected test network, actual coverage and confirmed container removal.
555 portable tests and 106 focused history tests pass without skips; one native
test is deliberately deselected. Combined coverage is 92.42%; actual branch
coverage is 85.73%. Linux Ruff passes. See [linux-portable.log](linux-portable.log),
[linux-focused.log](linux-focused.log) and [linux-ruff.log](linux-ruff.log).

Reproduce from `works/`: `uv run --locked python ../probes/TASK-008/linux-verify.py`.
The script archives only `works/` and root workflow files from final product
revision c10da1c into a disposable container; it never mounts the host checkout or
virtualenv. Locked dependency preparation uses bridge networking; tests run only
after disconnecting it. CPU/memory/PID/capability limits remain in force. No native
client or model is provisioned. Root LICENSE is outside the archived paths.

Earlier successful snapshots remain in `interim-3675311/` and `interim-cb8b420/`.
The first final-snapshot setup attempt exceeded its 180-second dependency download
budget before tests; `setup-timeout-c10da1c/` preserves its incomplete status and
container removal. The successful retry allows 420 seconds for setup only; tests
remain bounded at 180 seconds. No failed setup is counted as test success.

## Limits

This task implements storage APIs. Sync/run orchestration and native adapters are
later tasks. Shared storage trusts adapters to validate native prefix/lineage and
filter private content; it never opens native transcripts. No native resume,
cross-provider restoration, Windows durability, hosted gate or release claim.
TASK-018 remains open. No dependencies, inference calls, new agents/threads,
publication, tags or root LICENSE changes were introduced.
