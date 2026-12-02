# TASK-009 implementation and verification

Developer/1. Product revision: `8bd0f11958464f95a91f00b4080e8e15f379eedf`.
Independent acceptance is pending. No native support or release claim.

## Implemented behavior

- Separate sync/run commands call shared `history.synchronize`; no parser or CLI
  subprocess is used for internal reuse. Native formats remain adapter-owned.
- Exact native identities, cursors and canonical boundaries select direction.
  Unchanged checkpoints and verified imports are reused. Independently extended
  old branches conflict. Repeated identical portable messages remain distinct.
- Cross-harness materialization creates a new native session, preserves originals,
  warns before provider transfer, accounts omissions and updates only the history
  mapping after verified cursor/projection readback and inactive-state proof.
  Current harness changes only through verified init.
- MissingHistory is an exact-session adapter attestation, separate from empty,
  unsupported and failed reads. Canonical restoration is explicit; missing context
  without a validated canonical copy never becomes a fresh run fallback.
- Dry-run/print use the same storage validation in memory: no locks, temporary
  files, index publication, private intent or native writes. Concurrent index or
  private-intent changes conflict. Unknown destination ID/losses stay unknown.
- A durable content-free candidate records a verified created native ID before
  readback. Retry reads that candidate only. Unknown outcomes require an explicit
  exact session and trustworthy projection/prefix proof; no blind native rewrite.
  Lossless declared projections also require ordered portable payload digests.
- Enabled shutdown hooks require exact cached current owner/source and recheck
  after acquiring the history lease and before publication. Disabled hooks do not
  parse input, read native history or enable storage.
- New/saved independent launches and history-enabled switches use argument arrays,
  inherited terminal I/O and target cwd. Adapter-declared inherited identity keys
  are removed; other user/auth/configuration settings are preserved.
- A separate launch lease blocks duplicate attempts without blocking init. Durable
  spawn intent binds previous descriptor, boot, parent/child and requested identity.
  A restored cross-harness init requires that exact live handoff plus a fresh old
  native session probe through its own adapter under target lock. Unknown/live,
  unsupported/error, stale/PID-reused/unrelated proof and changed descriptors refuse.
- Missing init warns once but does not terminate/relaunch the child or bound its
  interactive lifetime. Run returns native exit status, mapping signal exits to
  128 + signal. Unknown spawn outcome remains a conservative conflict.

[Design and manager-coordinated contract decisions](design.md).

## Portable checks

macOS arm64, Python 3.12.13: 680 passed, zero skips, one explicit native test
intentionally deselected. Statement/branch combined coverage 92.54%; actual branch
coverage 86.96%. Existing `scripts/report_ci.py` checked the separate 85% branch
floor. Ruff, formatting, requirement-map validation and `git diff --check` pass.
Build and all 23 clean distribution checks pass. The wheel's 37 product files and
11 sdist documentation/metadata inputs match the checkout; artifact hashes are in
[package verification](package-verification.json).

macOS evidence: [summary](macos-verification.json), [suite](macos-full.log),
[build](macos-build.log), [distribution](macos-distribution.log).

Linux aarch64, Python 3.12.12: 680 passed, zero skips, one explicit native test
deselected; combined coverage 92.47%, actual branch coverage 86.86%. Lint passes.
The disposable container was removed. Evidence: [summary](linux-verification.json),
[suite](linux-portable.log), [coverage](linux-coverage.json),
[commands](linux-commands.json), [lint](linux-ruff.log) and
[the reproducible driver](linux-verify.py). The pinned image uses an exact
Git archive of the product revision, no host mounts, 2 CPU/2 GiB/256 PID limits,
no capabilities and no-new-privileges. Dependencies install before disconnecting
all container networks. Portable tests run with network disconnected. The driver
requires at least 85% actual branch coverage and removes its disposable container.

Reproduce from `works/`:

```sh
uv sync --locked --dev
uv run --locked pytest --junitxml=/tmp/task009-junit.xml --cov-report=json:/tmp/task009-coverage.json
uv run --locked python scripts/report_ci.py --junit /tmp/task009-junit.xml --coverage /tmp/task009-coverage.json --output /tmp/task009-summary.json
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/report_ci.py --requirements
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-009/linux-verify.py
```

## Test scope and limits

Synthetic file-backed adapters cover new/resumed/reused native IDs, full-source
prefix validation, divergence, deliberate empty first source, missing/failed/
unsupported history, image/compaction omissions, forged lossless readback,
known/unknown import recovery, activity changes and public-output privacy. Real
owned Python children cover cwd/environment, exit/signal status, missing init and
lifetime, duplicate launch, init lock independence, restored-owner handoff and
legitimate descendants versus unrelated siblings. Tests use no real harness,
provider inference, user transcript or credentials.

All four native adapters remain unsupported. Their only changes are additive
read-result annotations; no guessed identity keys, native formats or native
behavior are introduced. Windows boot/launch durability is not verified. TASK-018
native/hosted release gates remain open. No new dependency, tag, push or publication.
TASK-006 remains incomplete with its prior draft preserved; no watcher code is
included here. Root owner LICENSE changes were preserved and excluded from commits.
