# TASK-010 round 2 corrected submission

Developer/1, 2026-11-27. Exact product:
`ea062d8705ba9dc3e45bdfc88e294ea19d99a18a`. Independent acceptance is pending.
Original reviewer findings and raw evidence remain unchanged in [review.md](../review.md).
TASK-007 draft was preserved at 8ca2f17, then only its four product paths were
restored at 79e7ffe before these corrections. No timer source is active.

## R1: persistent names and artifact rules

Generated rules preserve configured descriptors and history, including helper-prefix,
worker-directory, runtime-parent, CR/LF and Git metacharacter collisions. No public
name restriction was added. Rules add no negations that could override unrelated
user choices. Existing user text/order and repeated configuration bytes/mtimes stay
unchanged.

When a worker PID glob collides with a descriptor, it narrows to real 32-hex worker
record names, excluding that exact filename if necessary. Actual Git checks cover
all 32 possible first-different positions for both worker kinds. Safe conventional
worker/runtime rules remain. Direct runtime namespace rules that would hide a
configured persistent parent are omitted; the guide states the omission and the
need to review artifacts before staging. CR/LF characters become one-character
wildcards confined to artifact paths, never extra ignore lines. The corrected
reviewer case `agent.json\nindex` leaves history/index.json visible.

Configuration helpers select a deterministic underscore-extended staging prefix
when a configured persistent name uses the usual helper prefix. A context-local
scope binds both common and adapter FileEdit operations to the startup Environment
snapshot and resets on failure. Actual captured staging paths from first install
are verified with Git, including nested adapter resources. They remain ignored in
all collision cases. No owner config or persistent file is overwritten.

## R2: functioning isolated guard test

The fresh no-distribution venv uses interpreter symlinks on POSIX, with the existing
copy behavior on Windows. A real isolated interpreter smoke must start without
stderr and report the fresh prefix before the same init/exit 4/no-filesystem-write
guard assertions. A loader failure is never accepted as a guard rejection and no
check is skipped. Windows native integration remains unverified.

## Final exact-source verification

| Runtime | Portable tests | Actual branch coverage |
|---|---:|---:|
| macOS arm64 Python 3.11.15 |820 passes,0 skips,1 native deselection|87.9254%|
| macOS arm64 Python 3.12.13 |820 passes,0 skips,1 native deselection|87.9254%|
| macOS arm64 Python 3.13.0 |820 passes,0 skips,1 native deselection|87.9254%|
| Docker Linux aarch64 Python 3.12.12 |820 passes,0 skips,1 native deselection|87.8444%|

Existing report_ci.py separately passes the 85% actual branch gate for all macOS
runs; the Docker driver checks the same actual branch metric. macOS combined
coverage 92.88%, Linux 92.82%. Ruff/format (93 files), requirement map, builds and
source diff checks pass. All 29 clean wheel/sdist checks pass on macOS Python 3.13.0,
including installed config/resource tests and the previously failing guard test.
The 39 wheel product files and 13 explicitly listed source-backed sdist non-package
files equal checkout. PKG-INFO is generated. Hashes/list:
[package-verification.json](package-verification.json).

Per-version logs, runtime/summary/coverage records use macos-3.11, macos-3.12 and
macos-3.13 prefixes in this directory. [Lint](lint.log), [build](build.log),
[installed checks](distribution-3.13.log), [focused 94 checks](focused-final.log).
Preliminary 818-test results before final UUID narrowing remain under preliminary/;
they do not replace final exact-source 820-test evidence.

[Linux summary](linux-verification.json), [suite](linux-portable.log),
[coverage](linux-coverage.json), [commands](linux-commands.json), [Ruff](linux-ruff.log),
[locked setup](linux-sync.log), [image recipe](linux-git-base.Dockerfile),
[image build](linux-git-build.log). The driver archives the exact commit, provisions
Git in a disposable image from the pinned base, records its image/version/package/
binary hash, then tests with no capabilities/no-new-privileges, no mounts and no
networks. Container removal is confirmed. Original baseline/failure/reviewer Docker
evidence remains unchanged.

Reproduce from works/: uv sync --locked --dev; uv run --locked pytest;
uv run --locked ruff check src tests scripts; uv run --locked ruff format --check
src tests scripts; uv run --locked python scripts/report_ci.py --requirements;
uv build; uv run --isolated --python 3.13 --locked python scripts/verify_distribution.py;
uv run --locked python ../probes/TASK-010/round2/linux-verify.py.
For the other macOS interpreters use `uv run --isolated --python 3.11 --locked pytest`
and the corresponding 3.12/3.13 value. Raw command spelling uses a space between
--python and its version.

No new dependency, native compatibility/Windows integration claim, inference,
owner/global configuration installation, tag, push or publication. Root LICENSE
is preserved. TASK-006 policy and TASK-018 native/hosted gates stay open. Return
only to original reviewer/1; developer verification is not independent acceptance.
