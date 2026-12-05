# TASK-016: documented Agy exit through the existing cycle path

Exact source `304f8704f760b060ad29da90b1b5bcb29ba91815`.
Manager selected the minimum fixture-only change after current aeb cycle failure:
Antigravity now uses existing `Cycle.enter(...,"/exit",paste=False)` and the
common normal-close tail. Other harnesses use exactly their previous code.
This is not a proved cause of the earlier CtrlD failure or actual Native/exit
acceptance; next exact normalCI and original independent review remain required.

## Native contract and history

[Exact pin DATA facts](exact-pin-data-facts.json): existing Mac1.5.20 DATA239817072B,
SHA3fb6ce2be2e39af040edb59e80ad8e975e2d9a6eba7892f99741f5543bfdc86d
matches approved pin. Read-only/no download/execution/modification. Embedded
reference at75345791 states: `Exit: Ctrl+D Ctrl+D (or /exit or /quit)`.
Compiled command type/method symbols Name/Aliases/Description/Execute are present;
method bodies were not interpreted or executed. Actual normal exit remains a gate.
No new undocumented command, capability or public product behavior is introduced.

Historical TASK026 `initialized-sidecar-results.md` /92986a6/ec9bf8c:
/exit was typed, but composer_candidate rejected the slash-menu/esc footer BEFORE
CR; exit_enter was absent. The failed initialization/forcedcleanup is preserved,
not a demonstrated failed/exit dispatch. Manager later selected CtrlD to avoid
that inherited probe guard. The present cycle already has an accepted command
path that checks emptyinput BEFORE typing, then literal echo and ONEEnter; it
does not reapply that old no-overlay composer predicate after typing.
No old manifest/experiment authority or physical cause is inferred.

## Change, safeguards and verification

[Whole-source controls](source-controls.json): new close prefix is exactly the
old non-Agy branch, and entire common tail/remaining module/enter/View are exact.
Thus original expected0, noforcedcleanup, original owner disappearance, history/
canonical prefix, provider counts, finalCodex reentry and final acceptance gates
remain. No retry or CtrlD fallback. Existing allowed/exit input, empty20/echo5/
oneEnter/close35 stays within old Agy empty20+confirmation20+close35 reservation;
all global/controller/capsule/phase bounds unchanged. No new framework/query.
Accepted standalone Antigravity CtrlD recipe remains unchanged.

[Verification](verification.json): Mac242PASS7.26s/Linux242PASS6.72s, no skips;
Ruff/format334/mapPASS. Seven REAL ordinaryPythonPTY cases perOS use current
Cycle.enter/wait/close, View/pump and actual private cat-only tmux renderer:
normal/delayed/chunked/slash-menu each/exit thenoneEnter, root0/nonforced;
missingecho sendsNOEnter/refuses; nonzero7 refuses; simulatedforcedcleanup refuses
even with root0. All actors reaped/private renderers removed, no Native binary.
Countercap1 is a decreased allowance within original limits, not a fixture change.
Ordinary model proves sequence/guards, not actual Native UI or historical cause.

Probe initial missingserverstub/raw actor escapes were corrected before final
runs. Simulated negative forcedcleanup initially double-closed the already closed
PTY; local closed tracker fixed the counter, not product cleanup/oracles. Failed
actors/renderers were cleaned; final7 cases pass eachOS.

Linux clean source archive/current hashes/acceptedwheel334e/runtime111 equal;
offline/no-deps install, networknone/init/022/UID1000, container removed and absence
verified. Collection remains4812Mac/4806Linux/Native12eachOS. Runtime, workflows,
lock/deps, pins, specifications, providers and original oracles unchanged. No
fullsuite/build/Native/retry/Release/tagpublish/settings action. OwnerLICENSEfac6
and old failedCI packets/finalized collectors remain intact. Task016WORK.

From `works/`:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_cycle_controller.py tests/unit/test_cycle_claude_observation.py tests/unit/test_cycle_protocol.py tests/unit/test_cycle_pi_probe_pump.py tests/unit/test_cycle_macos.py tests/unit/test_antigravity_foreground.py tests/unit/test_antigravity_acceptance_protocol.py
uv run --locked python ../probes/TASK-016/check_antigravity_cycle_exit.py
```

Linux uses identical selection with --no-sync, installed acceptedwheel and root-
only PYTHONPATH. No Native/provision/image build is part of this reproduction.
