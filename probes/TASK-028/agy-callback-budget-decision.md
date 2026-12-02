# Internal Antigravity callback budget: source decision proposal

Source-only response to manager after actual46904095756. No product edit/native
launch/push/dispatch. Latest evidence bfdbca11 retains FAILED2/2 and all older
failed runs. Reviewer independently assesses the decision; this is not acceptance
or authorization for a material interface change.

## Requirements and provenance

- FEATURE-006 R3 requires deterministic lifecycle integration, respect for native
  timeout, captured original ownership and protocol-conforming output. It does
  not specify a1s internal callback budget.
- FEATURE-012 R1/R2/R6 requires actual configured existing-TUI registration,
  best-effort completed-turn enabled-history checkpoints and preserved user
  status output/settings/hooks. Best effort is not a guarantee every turn is
  durable. No numeric1s requirement exists there or in approved CHANGE-011.
- FEATURE-001 R2/R6 gives public15s per transport operation (stop5s). These public
  semantics are distinct from internal Native callbacks; no change is proposed.
- Status main's min(DEFAULT15,1) originates85d67dbe (initial implementation).
  probes/TASK-026/interface-findings.md records it as a shared observation/
  registration cap inside Native's5s status-command lifetime, not owner policy.
  probes/TASK-026/source-checkpoint.md records the independently checked official
  statusline docs:300ms throttle/5s lifetime/repeated-failure disabling. This is
  retained source evidence; no new local Native or deleted source copy was read.
- completed_turn's same1s cap originates150f9c8b;0a0b9b39 adds diagnostics but
  retains it. Current configuration.merge_hooks generates managed Stop timeout3;
  existing test-only SessionStart/Stop observations also use3. These are separate
  envelopes, not proof that status main currently has3s available internally.

Repeated actual parent validation elapsed1054/1544/1336ms exceeds the internal1s
before mutation_lock, with full mandatory validation preserved. This establishes
a concrete mismatch, not an isolated hash benchmark. It does not measure the
whole registration/checkpoint duration or prove a larger allowance will pass.

## Minimum proposed implementation decision

Replace ONLY both min(duration(DEFAULTS.timeout),1.0) caps in registration.py with
min(duration(DEFAULTS.timeout),3.0), on both OSes. Reuse the existing managed-hook
allowance, without a new configuration option or budget framework. Main keeps
ONE shared Budget across observe/register/capture/after_status and passes only
remaining time; completed_turn passes the same finite cap to on_stop. No reset
between phases. Native status's existing5s envelope and configured Stop3 remain;
status delegation still executes in the same process with exact stdin/output.
The3s internal status allowance leaves nominal2s of the Native5s envelope for
startup/delegation, compared with the historical4s nominal reserve. This changes
internal allocation and must be reviewed explicitly; no guarantee about arbitrary
user-command duration or scheduler delays is inferred. Native remains the outer
hard limit. Stop's3s outer includes process startup/output, so best-effort refusal
or native timeout remains possible; no guaranteed completed-turn durability.

Keep exact full executable hash, native process/birth/workspace/profile/model,
owner/source/generation, stale callback, pending receipt and history guards.
Keep all public timeouts/uncertainty/no retry/fallback semantics and all test
watchdogs, request quotas and functional assertions. No optimization/cache,
weakened check, duplicate-hash removal, new helper process or extra native call.

The observed parent block fits3s, but after_status/on_stop/runtime.current can
perform additional mandatory executable validation. This proposal does NOT prove
whole callback completion within3s; that requires the existing actual functional
cases. Raising the public/default15s or merely the fixture deadline would not
remove the private1s bottleneck. Using DEFAULT15 unbounded by existing Native5/3
would instead conflict with the native envelopes and user output preservation.
Changing Native/hook5/3 or adding a public budget option would require a separate
concrete interface decision; it is not part of this proposal.

## Focused verification if manager authorizes source implementation

Use deterministic clocks/private mocks to show a parent block over1s but under3s
can reach registration without a budget reset; verify decreasing remaining values
through all phases and expired budget still refuses/delegates exact original
input. Verify completed_turn passes min(DEFAULT,3), honors a smaller default,
keeps unchanged error/JSON output, and on_stop preserves all original guards.
Source controls limit the product delta to these two cap arguments; configuration,
public defaults, native identity/transport/checkpoint and functional fixtures must
remain byte-unchanged. Run existing affected Agy unit controls/Ruff, then original
reviewer before any manager-coordinated actual validation. No test claims3s is
sufficient for the whole real callback or turns best effort into guaranteed sync.

## Authorized implementation and executor verification

Manager authorized exactly these two internal cap replacements on both OSes,
explicitly preserving all external envelopes and guards. Reviewer independently
confirms1s is an implementation allocation and proposed3s is permissible, not a
new normative SLA or guaranteed completion window. No new change document or
owner gate was requested. The source delta is exactly those two arguments.

569 focused checks PASS12.09s; Ruff/format3files PASS. Source controls compare the
whole registration.py bytes against6ba03c8f with only these two substitutions and
confirm all other product files, workflows, Native/hook protocol, fixture bounds,
configuration and public defaults unchanged. New controls use deterministic clocks:
status1.6s observation reaches registration then capture/after_status with strictly
decreasing remaining3s,0.5s smaller-default allowance is honored, and3.1s expiration
prevents registration while delegating the exact original command/stdin. Actual
on_stop/Core private-file path after1.5s parent work records its original pending
Stop on working state without syncing; smaller0.5s and exceeded3s budgets refuse
that publication and preserve protocol JSON output/history. Existing exception,
original-owner/generation/model/uncertainty and callback tests also pass.

Reproduction from works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_callback_budget_controls.py
uv run --locked ruff check src/git_harness/harnesses/antigravity/registration.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_checkpoint.py
uv run --locked ruff format --check src/git_harness/harnesses/antigravity/registration.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_checkpoint.py
```

Log agy-callback-budget-controls.log and agy-callback-budget-source-controls.json
retain bounded executor evidence. Initial Ruff import grouping findings corrected
before final checks. No local Native/process/full-suite/build/hosted test was run.
Return coherent source to original reviewer before manager's next actual test.
All actual failed runs remain failed; TASK028WORK/all-five+cycle pending/016held.
