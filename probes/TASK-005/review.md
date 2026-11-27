# TASK-005 independent review

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact product revision: `3b5130bd77d3ad46eee942fc715d7ba420bfc26a`, including
distinct boot correction `ef85ef4c1075ba948a8de55858934719507e22e8`.
Linux evidence commit: `8328b89`; submission: `6a3686b`.
Reviewed product code in isolated archive `/tmp/git-harness-review-TASK-005`.
All product commands ran from works/. TASK-003 and TASK-017 are accepted in done/.

## Acceptance verification

All task criteria pass. Inspected worker publication, proof/lease ownership,
selection, startup handshake, foreground cleanup, stop/check command boundaries,
boot identity, submitted probes and actual-process tests.

- UUID4 filenames use exclusive publication; optional duplicate names do not
  affect equivalence. Tests cover separate configurations, duplicate admission,
  ID-prefix ambiguity, ID/name collisions and failed exclusive publication.
- Actual PID, process creation time, cwd and observed public arguments are recorded.
  Private proof, OS leases, process argv and creation-time checks guard inspection
  and termination. PID-reuse regression preserves the unrelated process; stale
  records are reconciled and unknown records remain untouched.
- Foreground cleanup, Ctrl+C, graceful/default and custom signal behavior,
  detached readiness, duplicate startup, failure/deadline and log append paths
  pass. Publication and stop share a target lock; actual child initialization/stop
  and closed-context races pass without deadlock or missed publication.
- Stop rechecks ownership/identity and uses psutil's PID-reuse-checked termination
  with a total bounded wait. Timeout preserves the worker record. Exact hook
  process proof rejects delayed cleanup against a resumed same-native-ID runtime.
  Registration, history, native IDs/endpoints and harness process are preserved.
- Check reports worker state and metadata without changing file bytes or mtimes.
  Stop stays in its own command module; shared lifecycle stays in processes.py.
  Watcher/timer event loops remain the scope of their own tasks.

No blocking defect found. Root LICENSE, dependencies and user configuration were
not changed during review. Shared-checkout TASK-008 work was not used for tests.

## Boot proof correction

Independently reproduced actual minimal-PATH parent/child equality and parent
registration verification on both macOS and Linux. Legacy/malformed proof remains
unknown, valid foreign boot is stale, unprovable platform/source returns uncertain,
and PID/runtime proof is still required. No actual boot UUID or proof value was
retained in review artifacts. Caching is local to a running process/kernel boot.

Primary source checks confirm the selected OS interfaces: Apple's XNU exposes
the read-only kern.bootsessionuuid string in
[kern_sysctl.c](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/kern_sysctl.c).
Linux documents boot_id as stable after first generation in its
[kernel sysctl documentation](https://www.kernel.org/doc/html/latest/admin-guide/sysctl/kernel.html#random).
The product uses bounded absolute-path sysctl on macOS and validates non-nil UUID
syntax on both platforms. Unsupported platforms fail closed. Windows proof remains
unverified; this review accepts no Windows integration claim.

## Independent commands and results

From isolated works/, macOS/Python 3.13.0:

- `uv sync --locked --dev`: passed.
- `uv run --locked pytest -q`: 449 passed, no skips, one native deselection;
  94.57% combined coverage, 353/398 branches covered (88.69%).
- `uv run --locked ruff check src tests scripts`: passed.
- `uv run --locked ruff format --check src tests scripts`: 71 files formatted.
- `uv run --locked python scripts/lint_workflows.py`: passed.
- `uv build`: wheel and sdist built.
- `uv run --locked python scripts/verify_distribution.py`: 23 checks passed.

Independently reran submitted linux-verify.py with only EVIDENCE redirected to a
separate temporary review output directory, retaining the original evidence.
It archived the exact product commit from Git, then copied that snapshot into a
new disposable container. All setup/verification commands are retained in
[review-linux-commands.json](review-linux-commands.json).

Image: `ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58`.
Snapshot SHA-256: `40ff152ab042fc4eb4fad107d58f57e994282cb9f994bfdd07f540d1fc3e4de8`.
Both match the original submitted evidence. Actual Linux aarch64/Python 3.12.12,
OrbStack kernel 7.2.12-orbstack-00394-gbecdd6130068:

- Locked uv sync passed; 43 focused boot/worker tests passed.
- All 449 portable tests passed, no skips, one native deselection;
  94.42% combined coverage. Ruff passed.
- Actual minimal-PATH parent/child boot proof agrees and has the required format.
- Container inspection confirms no mounts and no connected networks during tests.
  Only dependency setup used bridge networking. No inherited credentials, native
  client or model was used. Container removal succeeded.

Independent metadata: [review-linux-verification.json](review-linux-verification.json).
Output: [focused](review-linux-focused.log), [portable](review-linux-portable.log),
[Ruff](review-linux-ruff.log) and [sync](review-linux-sync.log).
To reproduce, run linux-verify.py from works/ with a separate EVIDENCE directory;
the script pins the exact revision and image and removes its container in finally.

Docker verifies this Linux arm64 core runtime only. It does not establish bare-metal,
x86_64, every Python version, native adapters or hosted CI acceptance. TASK-018
and all native lifecycle/delivery/resume/migration gates remain open. No release
or publication is authorized by this review.
