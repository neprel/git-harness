# TASK-041 R1 correction

Corrected source: `bc11fae946c0ea59877ffda86c4cd617bbb42009`.
Exactly four files change from the tested snapshot base: embedded registration,
private probe and their two existing test modules. Original source `9e5e8f44`,
submission `6e6b37fd` and the original reviewer finding/evidence remain unchanged.
This is an executor correction submission, not independent acceptance.

## Defect and correction

Removing the fixed executable digest left the embedded paths validating regular
files but not actual executable/entry agreement. `_mode` intentionally inspects
argv after the entry. The reviewer's contradictory actual-executable snapshots
therefore passed registration and presentation capture. R1 is confirmed.

Both paths now verify the actual process executable and argv entry identify the
same OS file. Absolute/relative aliases and bare entries resolved through that
process's captured PATH/cwd work. Missing native PATH never falls back to the
observer's environment. Repeated registration validation rechecks the entry;
private capture retains its repeated full native checks. No wrapper discovery,
fixed build hash, application release or CPU allowlist is added. Existing
owned-server argv binding is unchanged. Changed-build positives remain valid.

## Exact isolated candidate

TASK-043 is paused with its unverified provisioning draft left byte-for-byte in
the shared worktree, SHA256
`6f68716fe80faef2a89a681a5eda4178313f191743b106919a3da1f60b8a0911`.
It was neither reset/stashed nor included in this candidate or these results.

The verification snapshot was extracted from committed base `4da0b85d` with only
the four correction files overlaid. Historical probe symlinks were not extracted
(some are deliberate absolute-link negative evidence); their names are recorded
in [snapshot receipt](snapshot-source.json). Shared upstream evidence was not
changed. All **434 tracked regular works/ files** in corrected commit `bc11fae9`
were then compared byte-for-byte to the tested snapshot. No uncommitted TASK-043
code entered the full-suite or wheel checks. [Verification](verification.json)
records exact source hashes, commit/tree correspondence and WIP preservation.

## Verification

All commands ran from the snapshot's works/ with locked, offline cached ordinary
dependencies. No native client or inference was run.

- Original reviewer reproducer copied unchanged into the snapshot's unit-test
  directory: **2 passed**, [raw output](reviewer-repro-green.log). Its SHA256
  matches the original review file. The temporary test copy was removed before
  normal full collection; original shared evidence was not edited.
- `uv run --locked --offline pytest --no-cov -q tests/unit/test_codex*.py`:
  **652 passed**, [raw output](codex-focused.log). Includes both wrong-executable
  refusals, absolute/relative/process-PATH alias positives, missing-native-PATH
  refusal despite observer PATH, retained changed-release/build positives and
  existing identity/contract/prefix/callback/admission controls.
- `uv run --locked --offline pytest`: **5042 passed,18 native deselected,
  61 warnings; branch90.95%**, [raw output](portable-macos.log).
- Ruff check/format of the four corrected files pass.
- Rebuilt wheel from the same snapshot; all Codex module bytes match it. Private
  installed ARM configuration probe passes dry-run/idempotence/user hooks and
  instructions/installed-invocation checks with **zero native calls**:
  [receipt](installed-config.json). Wheel SHA256 is
  `4fc3c0bc1b93c5406dae5007113a1fe86c71fc3142c56be67651b3ed39da200b`.

The installed probe is the already submitted `installed_config.py` one directory
above. Reproduce by extracting the corrected Git revision into a private snapshot,
running the unchanged reviewer reproducer there with its ordinary fixtures, then
running the commands above and building/installing the private wheel. No new test
framework, workflow, dependency or process monitoring was added.

## Limits

No live native compatibility, managed fleet readiness, user configuration change,
extra session, hosted CI, push or publication is claimed. Actual latest-native
verification remains TASK-044. Codex runtime pin removal from CHANGE-012 remains;
R1 restores the required existing actual-entry identity check. TASK-043 remains
independent paused WIP until this correction is submitted for original review.
