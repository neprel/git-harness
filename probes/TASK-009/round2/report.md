# TASK-009 corrected submission, round 2

Developer/1. Corrected product: `b3f6e70ccc28b126019283b46a26f491b25d6e65`.
Original product and independent review evidence remain unchanged.

## Confirmed defects and correction

[Independent review](../review.md) returned R1 and R2. The unchanged reviewer
reproduction showed both failures on the old code; [before](before-correction.log)
and [after](after-correction.log) retain its output.

R1: init now freshly probes the exact old native session through its own adapter
for a valid run handoff even when the old local process proof is dead or from a
foreign boot. Confirmed live still conflicts. A present invalid/stale launch intent
cannot fall through to the direct-init stale-owner path. Native active, unknown,
unsupported or failed proof refuses before descriptor/owner publication. Existing
intent lifetime, request/process/digest and after-probe checks remain in force.

R2: run's preflight includes the validated canonical authoritative source and
relevant mapped destination even when agent.json is absent. Active or uncertain
proof refuses before destination native writes or launch planning. Source/mapping
snapshot changes during proof conflict. Run supplies a neutral callback at shared
synchronize's pre-materialization boundary to recheck exact source/destination
activity after final source reads and before native writing. Final launch guard
also includes canonical source. Explicit sync checkpoint behavior is unchanged.
Dry-run/print remain read-only.

## Verification

New regressions use real owned old/new process proof and synthetic adapters:

- Dead and foreign-boot local proof with successful preflight, followed by old
  native active/unknown/unsupported/transport-error refusal or verified offline
  success. Refusal preserves descriptor and ownership proof bytes.
- Invalid requested session, reused child or expired parent cannot bypass the
  handoff check merely because old local proof is stale.
- Missing descriptor with canonical source active/unknown/unsupported/error:
  refusal precedes native writer/launch calls. Print leaves all files unchanged.
- Missing descriptor with verified inactive canonical source restores and launches
  the exact returned native ID; a mapped active destination is also refused.
- Native source reactivation during its final read is caught before materializing;
  canonical source changes during proof invalidate planning without overwriting them.

All 708 macOS portable tests pass, zero skips/one explicit native deselection.
Actual branch coverage 87.20%, combined 92.60%; existing report_ci branch gate,
Ruff, format, requirement-map and diff checks pass. Builds and all 23 clean
installed-distribution checks pass. Wheel product bytes and sdist docs/metadata
match the checkout. [Summary](macos-verification.json), [suite](macos-full.log),
[build](macos-build.log), [distribution](macos-distribution.log),
[artifact hashes/equality](package-verification.json).

The exact-commit Docker Linux aarch64/Python 3.12.12 rerun passes all 708 portable
tests, zero skips/one native deselection; actual branch 87.11%, combined 92.53%.
Ruff passes and container removal is confirmed. [Driver](linux-verify.py),
[summary](linux-verification.json), [suite](linux-portable.log),
[coverage](linux-coverage.json), [commands](linux-commands.json),
[lint](linux-ruff.log). It requires the actual branch floor,
no mounts/test-time networks and disposable-container removal. Do not infer native
compatibility from these portable checks.

Reproduce from works/:

```sh
uv run --locked pytest --junitxml=/tmp/task009-r2.xml --cov-report=json:/tmp/task009-r2-coverage.json
uv run --locked python scripts/report_ci.py --junit /tmp/task009-r2.xml --coverage /tmp/task009-r2-coverage.json --output /tmp/task009-r2-summary.json
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/report_ci.py --requirements
uv run --locked python ../probes/TASK-009/review-repro.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-009/round2/linux-verify.py
```

TASK-010 stayed at a clean planning-only boundary during correction. The separate
TASK-018 CI boundary tests are included in this full test count; no gate/workflow
was changed and TASK-018 remains open. TASK-006 remains incomplete pending owner
policy. Root owner LICENSE is unchanged. No native support, dependency, paid
inference, Windows validation, release tag, push or publication claim. Return to
original reviewer/1; independent acceptance is pending.
