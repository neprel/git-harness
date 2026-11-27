# TASK-010 implementation and verification

Developer/1. Product `6359bb5d798de21a3d1ebf7346b219211943bc4c`.
Independent acceptance is pending. Dependencies TASK-003/TASK-005 are accepted;
TASK-009 is independently accepted at 2beae6d and its corrections remain intact.

## Implemented scope

Separate config/prime commands use the existing Harness interface. Common config
owns only a 51-word managed AGENTS.md block in the command launch directory,
artifact ignore rules and generic orchestration. Native paths/schema/fragments,
resource access/installation and command quoting remain adapter-owned. No concrete
native installation branches or JSON configuration templates were added. All four
native scaffolds remain unsupported; no native hook loading or compatibility claim.

Default selection uses registry entries declaring CONFIGURE, as manager confirmed
under FEATURE-001 R6. Explicit selection is ordered/deduplicated and cannot force
an undeclared capability. Empty/default unsupported, explicit unsupported or failed
declared preflight returns failure before common writes. All selected adapter plans
and common files validate before installation. Invalid result shapes, overlapping,
relative/out-of-root native plans, invalid markers and incompatible data refuse.

The generic configuration.py helpers snapshot file bytes/mode/physical alias,
revalidate before atomic referent replacement, preserve symlink objects and existing
modes, clean only their own temporary files and leave identical files byte/mtime
unchanged. Missing files are distinct from existing empty/invalid JSON. Strict JSON
object I/O rejects duplicate keys, nonfinite values and invalid UTF-8/structures.
Owned-entry replacement targets one array at a time; it is not a recursive merge.
Adapters identify owned commands by the documented stable bootstrap signature.
Signature-protected resource upgrades refuse user-owned conflicting TypeScript.
Unrelated hooks, nested action entries, matchers, order, plugins and settings stay
intact. Tests use an external synthetic adapter and its own importlib.resources
asset, not guessed native format/loading behavior.

Installed hooks receive an absolute installed interpreter with isolated -I -B
resolution. The bootstrap checks expected distribution version, exact package
origin and Python/TypeScript package bytes before import/dispatch. It downloads
nothing, ignores cwd/PYTHONPATH shadow modules and fails clearly on missing/moved/
replaced/mismatched installation. Config performs a bounded installed version smoke
check and reports the path/version and required trust. No trust or approval is
granted. Upgrades/moves require rerun config. This is operational installation
pinning, not a hostile-account security boundary.

Ignore blocks honor literal configured directory/file names, direct/conventional
worker PID/runtime/temp artifacts and config temporary files. They do not add
persistent agent.json/history ignores or override existing user ignore choices.
Shared integration roots work with independent normal/nested launch instructions;
no arbitrary recursive install, global native configuration or last-cwd target
binding. Actual native startup must derive verified per-runtime launch evidence,
not the config root. Native-specific inheritance/link/timeout behavior remains
subject to the adapter tasks. Prime is 131 words with all ten commands and help,
default target, foreground/background, sender/reply examples; it is read-only and
makes no model calls.

## Portable evidence

macOS arm64/Python 3.12.13: all 807 portable tests pass, zero skips/one explicit
native deselection; combined coverage 92.81%, actual branch coverage 87.81%.
Existing report_ci.py separately verifies the actual 85% branch floor. Ruff,
formatting, requirement-map and product diff checks pass. Builds and all 29
expanded clean wheel/sdist checks pass, including installed prime, isolated guard,
synthetic configuration and packaged-resource/interface checks. Wheel's 39 product
files and 12 sdist documentation/metadata inputs equal the checkout.

[macOS summary](macos-verification.json), [suite](macos-full.log),
[build](macos-build.log), [distribution](macos-distribution.log),
[artifact hashes/equality](package-verification.json).

The exact-commit [Docker driver](linux-verify.py) records linux-verification.json,
linux-portable.log, linux-coverage.json, linux-commands.json and linux-ruff.log.
It uses a pinned image and Git archive, no host mounts, bounded CPU/memory/PIDs,
no capabilities/no-new-privileges. Git is an existing product/test prerequisite
omitted by the minimal base, so the driver provisions it in a disposable image build
using signed Debian packages, records its image/version/package/binary hash, and installs
locked Python dependencies before disconnecting all test networks. Tests must meet the actual branch floor and the container is
removed. Do not infer native compatibility or hosted matrix completion from it.
The [first attempt](linux-attempt1/README.md) is retained: 805 tests passed and the
two actual Git-ignore checks failed because the base had no Git executable. The
container was removed. No product code or assertion was changed; final verification
reruns the exact same revision with that existing test prerequisite provisioned.
The [second setup design](linux-attempt2/README.md) could not install apt packages
inside a capless container; no tests ran there. The final driver keeps provisioning
in the image build and all restrictions on the actual test container.

Final Linux aarch64/Python 3.12.12: **807 tests pass**, zero skips/one native
deselection, actual branch coverage **87.73%** (1072/1222), combined **92.75%**.
Linux Ruff passes. Git 2.39.5 is recorded with its Debian package/binary hash.
[Final runtime/isolation summary](linux-verification.json),
[suite](linux-portable.log), [coverage](linux-coverage.json),
[commands](linux-commands.json), [Ruff](linux-ruff.log),
[locked setup](linux-sync.log), [Git image recipe](linux-git-base.Dockerfile)
and [build log](linux-git-build.log). Test networks and mounts are empty and the
container is confirmed removed. No product source/assertion changed between
failed prerequisite attempts and this passing exact-revision run.

## Requirement checks

- First/repeated/upgrade configuration; raw-byte/no-mtime no-op and selective
  owned-hook replacement preserving mixed unrelated actions/matchers/order.
- Invalid/empty/duplicate/nonfinite/native-incompatible JSON, conflicting resources,
  malformed common text, bad layouts and plan/result/unsupported failures: no
  unsafe common writes, no config contents in diagnostic output.
- Symlink instruction/ignore/native file/resource/directory preservation, modes,
  changed bytes/modes/alias refusal and temporary cleanup after failed replacement.
- Read-only dry-run with missing custom directories; nested role/1 and /2 use
  shared integrations, independent AGENTS and fixed invocation directories,
  without rewriting shared files with the last cwd.
- Actual private Git check-ignore tests for default/custom metacharacter names,
  runtime/PID/temp exclusions and persistent descriptor/history visibility.
- Correct runtime guard, replaced origin/code/version, clean missing distribution,
  missing/nonexecutable interpreter, timeout/failure diagnostics and shadow package
  refusal. Failed guards dispatch no init operation or filesystem mutation.
- <=200-word prime with parser-checked examples, all commands, reply/default and
  foreground/background instructions; primary output survives quiet mode.

Reproduce from works/:

```sh
uv sync --locked --dev
uv run --locked pytest --junitxml=/tmp/task010.xml --cov-report=json:/tmp/task010-coverage.json
uv run --locked python scripts/report_ci.py --junit /tmp/task010.xml --coverage /tmp/task010-coverage.json --output /tmp/task010-summary.json
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/report_ci.py --requirements
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-010/linux-verify.py
```

## Limits and preserved state

Native adapters must still verify real configuration schema, trust, native timeout,
startup/resume/shutdown, stdout protocol and nested loading. No real harness,
provider inference, credentials or owner/global configuration was used. No new
runtime dependency, tag, push or publication. Windows native integration/ACL behavior
is not verified; only portable missing-fchmod handling is unit-tested. Atomicity is
per file, not a cross-adapter rollback transaction: a later error/concurrent edit
can leave earlier owned installs in place, but new user data is not rolled back.
See [product guide](../../works/docs/configuration.md) for trust/operational limits.

The earlier unverified three-file draft is preserved at 2bc9408 with exact patch/
hashes, and restored only on those paths at a0b9490 during TASK-009 priority work.
[Initial plan](design.md), [draft state](draft-state.json), [resume notes](resume-notes.md)
are historical planning evidence, superseded by this verified product report.
TASK-006 remains incomplete pending owner policy; TASK-018 native/hosted gates stay
open. Root owner LICENSE was preserved and excluded from implementation commits.
Submit to original reviewer/1; do not treat developer verification as acceptance.
