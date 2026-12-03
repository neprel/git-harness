# TASK-028 owner-approved Darwin optional-token reader — source ready

The minimal approved implementation passes4376portable tests/18Native deselected/90.70%126.09s and833Claude units14.03s. Fresh wheel/sdist contain all111exact runtime source files and pass29isolated distribution checks. This is a source submission for ORIGINAL reviewer, not Native compatibility acceptance. The owner-approved rare clock-rollback+PID-reuse stale-record limitation remains explicit and has a positive regression test.

## Approved behavior and source

[Existing CHANGE-011 owner-approved amendment](../../specs/changes/CHANGE-011-macos-native-parity/CHANGE.md#owner-approved-amendment-claude-optional-process-start-token) is the authority (proposal review42541d81/approval8e479277). The original [non-equivalence counter](claude-optional-start-clock-order-counter.json) and [owner decision](claude-optional-start-owner-decision.md) remain. Present invalid/mismatched procStart NEVER falls back; Linux keeps exact prior published-token behavior. Only the ABSENT key on Darwin may use the approved chronological generation check.

metadata._darwin_process derives the same C/UTC lstart text from its ALREADY captured full-precision kernel ProcessIdentity birth, replacing only the forbidden absolute/bin/ps subprocess. Original before/after full process liveness/identity, executable hash/cwd and budget checks remain. That same existing birth is retained as private tuple element5 so record ordering and process resnapshot do not round it to seconds. channel_binding's existing ending observation merely reads cwd index3 instead of unpacking4values; no parent/receipt/callback logic changes. Observation/public descriptors/interfaces remain unchanged; no Native field is filled or rewritten.

metadata._read_snapshot exposes the stat witness that the original bounded read ALREADY captured, alongside raw bytes. The existing _read wrapper still returns identical raw bytes to old callers. Whole original read primitive AST is retained except returning its existing witness; no extra open/fstat/read/stat, file scan or Native query. All bounded size, owner/path/no-follow/regular-file and stable identity/content checks remain. Darwin metadata.observe compares the same protected witness across its two existing reads and retains full kernel birth across its two process snapshots. Linux follows its original byte-read/guard path.

For an absent Darwin token, `_matches_start` requires a positive integer Native startedAt in milliseconds, already-captured positive finite full kernel birth, and captured file stamps. It proves `full_birth < generation <= min(mtime,ctime)` in explicit units using integer/rational comparison of every bit of the OS birth value. An equal observed floating millisecond boundary is ambiguous and refuses, with no tolerance/window or identity rounding. Missing/malformed/coarse/stale/post-write generation refuses. This predicate makes ZERO clock/PID/filesystem/client queries. Exact Native PID/SID/cwd/profile/domain/version/kind/entrypoint/status, owner/pin, stable directory/process/file checks and original receipt authority remain. Generation/idle data is never activation or safe-input authority.

import_activity uses the SAME predicate for matching live Darwin references and carries the existing read stamps in its private snapshot. Its existing before/after writer witness retains the full Darwin process tuple so fractional birth changes within one second are unknown. An absent-token reference with missing PID remains UNKNOWN, not offline/inactive. Exact sealed transcript/projection/sidecar/layout, repeated published-registry and retained-writer requirements stay intact; known absence still goes through those original rules. Linux full-module AST is unchanged after eliding only Mac branches and representational aliases.

## Scope and checks

[Verification](claude-optional-start-verification.json), [source controls/repro](check_claude_optional_start_source.py), [source results](claude-optional-start-source-controls.json), [distribution](claude-optional-start-distribution.json). Runtime changes are ONLY metadata.py/import_activity.py/channel_binding.py; owning unit tests cover approved behavior. Native runner/capsules/support, workflows, official pins, all existing clocks/budgets/oracles and Node/client configuration are byte-identical to baseline2915. No helper/compiler/C integration, profile relaxation, new dependency, public option/default, generic framework, Native process launch/input/query or metadata injection.

The53new optional-metadata cases cover current generation/read-only file behavior; stale same-PID record even touched; exact units and both write stamps; malformed/missing/future/coarse generation; present-invalid refusal/present-valid prior path/Linux strict behavior; file bytes/stamps/directory and full fractional process changes; all other record guards; zero added queries; equal millisecond-boundary ambiguity. Owning import tests cover the same fresh/stale/invalid/missing/live/dead and APPROVEDclock-limit cases, missing sealed evidence and fractional writer replacement. Existing ordinary Darwin Python/system-ps comparison independently verifies the derived C/UTC token with a SYNTHETIC Python pin only, no Native client. Prior3456C/UTC date/fraction/locale controls remain recorded separately.

Initial targeted failures reflected the intentional private fifth-value expectation update and a missed textual insertion of the coarse-boundary guard; both were corrected before the final full/source/package checks. These were ordinary source/test construction corrections, not a Native result. All earlier failed Python helper prerequisites, copied-system-ps rejection, withdrawn C probe and unmodified fake-tmux1s full-test failures remain historical evidence; final source does not contain those helper integrations.

## Withdrawn implementation history and remaining actual gate

The exact earlier OWNED helper integration is preserved in [withdrawn patch](withdrawn-python-ps-integration.patch)+[note](withdrawn-python-ps-integration.md), then excluded from the selected runner/three-capsule/unit/helper diff. Peer/root changes were not reverted. Prior prototype records are history, not execution instructions on this current tree; do not reapply them. C/helper escalation remains withdrawn and no build dependency is installed.

4376fullPASS/833focusPASS/Ruffformat6/workflowlint/acceptance-map/source controls/111exact-runtime29distribution checks are complete. Current support is not promoted: original reviewer must independently accept this coherent source, then manager selects the ONE actual Mac Claude three-case run. Prior47135916573 stays3FAIL253.72; Codex/Agy/OpenCode/Pi actual acceptances stay accepted without replay. Shared cycle actual remains gated Claude; TASK-028 WORK/TASK-016 held. Sync the exact current Claude limitation at implementation acceptance per manager instruction. Root LICENSEfac6/ownerAGENTS/managerhandoff and peer task history preserved.

Reproduce from works/ (ordinary verification only):

```sh
uv run --locked pytest
uv run --locked pytest -o addopts= -q tests/unit/test_claude*.py
uv run --locked python ../probes/TASK-028/check_claude_optional_start_source.py
uv run --locked python scripts/check_native_acceptance.py
uv run --locked python scripts/lint_workflows.py
```
