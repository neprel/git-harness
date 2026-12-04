# TASK-016 R5: private fixture rejection and bounded BUSY proof

Developer/1 submits a fixture-only correction against accepted source `8e344535`.
This is not a new Native result or acceptance of TASK-016. Exact normal CI39
remains failed; the manager selects one coherent reviewed head for the next CI.

## Evidence and change

The [original CI packet](../hosted-main39/result.md) retains both imported cases'
strict three-option MCP-menu failure. The Mac frame has option counts 1/1/0 and
an owned-helper startup warning in the third-option row. Linux has no decisive
retained frame, so the same physical cause is not claimed. The helper warning
comes from a separate guarded interpreter, not the Core Python stderr object.
No warning suppression, helper wrapping or fd2 change is made.

Both ordinary and imported private project settings now persist only
`disabledMcpjsonServers: ["git-harness"]`. The full public configuration still
writes the exact guarded MCP entry, preserving the registration/configuration
oracles; the unused server is declined just as the existing fixture UI selected
decline. [Official setting semantics](https://code.claude.com/docs/en/settings-reference#disabledmcpjsonservers)
document rejection of named project servers without a connect/consent prompt.
[Pinned DATA-only facts](pinned-setting-source.json) record the key's presence in
the exact Mac executable and bounded embedded-JS digest/offsets. These facts and
real configuration-merge counters do not prove execution by Native. The original
strict menu oracle still rejects the retained malformed frame if a dialog occurs.
Channels opt-in and its separate acceptance fixture are unchanged.

Linux ordinary CI reached MAIN receipt at original line1017, then failed the
full-BUSY assertion at1019. The retained observation is unknown/unavailable;
its underlying cause is unretained. Cached geometry/foreground/equality flags
are not an atomic explanation. The new fixture wait reuses the original `end`
created before MAIN receipt, clamps each probe to remaining phase/controller
time, and accepts only the unchanged available/BUSY/not-safe-terminal predicate
with the same session and owner. Late success fails. The existing 20s phase,
63s provider hold, one MESSAGE, negative BUSY send and release are unchanged.
No retry of message delivery, new deadline or product behavior is introduced.

## Verification

[Verification](verification.json) and [source controls](source-controls.json)
record six whole-source/scope controls. Both capsules differ only in the seed
and preservation assertion; the controller differs only in the optional probe
clamp and bounded wait. All other tracked product/runtime/tests, Channels/cycle,
helper argv, warnings/fd2, pins, workflows, specifications and dependencies match
the accepted baseline. The committed root LICENSE matches; owner worktree bytes
are separately hashed and preserved.

- Mac: [209 focused tests](mac-focused.log), 9.61s, zero skips.
- Linux: [209 focused tests](linux-focused.log), 21.58s, zero skips; one pytest
  cache permission warning. Existing ordinary Linux ARM image, network disabled,
  accepted wheel installed offline/no-deps so parent/guarded-child origins agree.
- [Mac](mac-configuration-counter.json)/[Linux](linux-configuration-counter.json)
  configuration counters preserve user settings and exact guarded MCP bytes,
  keep original 13 helper arguments, and reject the malformed menu. New unit
  cases cover both direct public configure and owned-hooks then public configure.
- [Mac](mac-busy-counter.json)/[Linux](linux-busy-counter.json) controlled counters
  run actual `managed.probe` and fixture wait. Unknown then fully verified BUSY
  passes within the original end; permanent unknown and unsafe BUSY fail. Eighteen
  unit cases also cover idle/offline/unknown, late/expired results, wrong owner/SID,
  original exception propagation, defaults and shorter controller limits.
- Ruff/check-format on five changed files, acceptance map and `uv pip check` pass.
  Collection only: Mac4748 portable/18Native deselected. Linux expected4742 after
  six Darwin-kernel deselections; no new full suite or Native run was performed.

Controlled callbacks can return after their requested bound; the wait rejects
late success rather than claiming hard wall-clock non-overrun. The counters do
not establish that the historical unknown was transient. Initial unit fixture
setup mistakes were corrected before the final runs. The initial Linux standalone
busy counter lacked Git history; only that counter was rerun with a frozen
baseline source file and exact SHA check. No guard/assertion was weakened.
[Owned container removal and absence](linux-cleanup.json) are verified.

## Reproduce without Native

From `works/`, use `uv run --locked python` with:

1. `../probes/TASK-016/check_claude_fixture_correction_source.py`
2. `../probes/TASK-016/check_claude_mcp_rejection.py`
3. `../probes/TASK-016/check_claude_busy_phase.py`

The source checks need repository baseline history; a clean archive can use a
read-only Git-history pointer. The busy counter alternatively accepts a file
containing exact `git show 8e344535:works/tests/native/claude/controller.py` bytes,
verified by its hard-coded SHA. No executable extraction or Native launch.

Focused pytest files are `test_claude_busy_fixture.py`,
`test_claude_configuration.py`, `test_claude_composer.py`,
`test_claude_observation.py`, `test_claude_channel_native_suite.py` and
`test_claude_native_gate.py` under `tests/unit/`; use `-o addopts='' -q`.

Original independent source review is required before the manager's next push.
TASK-016 remains WORK with exact CI and release/archive gates open; earlier
failures, R1-R4 acceptances and owner changes remain preserved.
