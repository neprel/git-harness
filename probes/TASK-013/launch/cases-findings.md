# Remaining first-start launch cases

Exact installed product archive `a3ff2f271868a35e93832e33d0cb4868b7d7feb7`
(same runtime Python/TS as accepted7d1cf41). `native-cases-second` passes all four
first-start cases with one shared root plugin and one persistent native backend:

| Case | Selected file | Native launch cwd |
|---|---|---|
| First explicit |ROOT/one.json|ROOT|
| Second explicit |ROOT/two.json|ROOT|
| Nested default |ROOT/agents/default/1/.harness/agent.json|ROOT/agents/default/1|
| Nested custom |ROOT/agents/custom/1/state/record|ROOT/agents/custom/1|

Each public Core run creates a distinct native root SID and Core label. Actual
native PID is the launcher's child; the enrollment captures exact file and cwd.
Conflicting inherited private selection is replaced, parent environment stays
unchanged, public preview creates no target/runtime, check returns0 and a public
Core message reaches that root once. Official export verifies the typed native
input followed by that Core message; no transcript or native credential is copied
to evidence. First file/proof bytes remain unchanged during second-file launch.
The nonexistent root default target is not created. Non-JSON FILE is not completed
again as a directory prefix. Absolute-file check/message preserve captured cwd.

All four Core/TUI exits0; backend stays alive across views. Official native service
stop0,12 fixed local provider calls, no rejections/paid inference; accepted full
child audit/positive external denials/no mounts/network/container removal.
All56 package Python/TS files match wheel/native source. See cases-verification.json,
cases-snapshot-second.json and native-cases-second/. WheelSHA
0b50d67fcc7053a145a23b98b4b23a02e25f5727460e6b89257b02b693b6dfe5.

## Preserved first failure and discovery classification

`native-cases-first` passes both non-Git root explicit-file cases, then cannot
observe the nested default plugin. Overall failure remains failure. The controller
omitted the Git project boundary used by the earlier accepted shared-root fixture.
The nested integration is not observed; cleanup does not force a TUI and native
service stop returns0. Six fixed provider calls, container removed. First capsule
is cases-first-exact.py. No product edit occurred between attempts; second adds
only isolated git init/project-boundary metadata to the fixture.

Pinned [config-directories.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/tui/src/util/config-directories.ts)
chooses a Git/Hg ancestor project boundary, otherwise the actual cwd;
[plugin discovery](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/tui/src/plugin/discovery.ts)
searches those project configuration directories. Therefore a non-Git nested cwd
does not inherit an arbitrary ancestor's project-local plugin. This is a native
inheritance limit, not a Git prerequisite for Git Harness. Non-Git local-cwd config
is verified by the first attempt's two successful root cases. When inheritance
does not apply, use config in the actual launch cwd; do not recursively install
arbitrary nested copies or change native trust.

FEATURE-006R1/R4 already requires local-setup guidance. Owning config warning/docs
`1fdb5d8` condition that advice on native non-inheritance, with exact command
`git-harness config --harness opencode` in the actual launch directory. Inherited
project setups require no per-directory copy. Four existing configuration tests
and Ruff/format pass after this diagnostic-only change; no new native/full suite
claim at that later revision. Earlier1496 portable/build/29dist evidence keeps its
7d1cf41 qualifier. No new public setting, link mode or global configuration.

## Resume observation and limits

After all four views exit and the same backend remains alive, public
`run --target ROOT/one.json --print` returns5, `uncertain_owner: native activity is
unknown`, no plan or spawn. This is an observation, not proof of a new defect or
policy. Existing guards remain unchanged. No saved-session resume acceptance,
history adapter/native macOS/full TASK-013/TASK-018 acceptance follows.

Reproduce unchanged final capsule from works/: `uv run --locked python
../probes/TASK-013/run-native-probe.py native-launch-cases.py UNIQUE_UNUSED_DEST`.
To regenerate, build the exact archive's wheel and use launch/generate-cases.py
with that revision; it embeds controller, observation-only TUI fixture and exact
wheel/source bytes. Existing native image/binary/lock/audit pins are unchanged.
No full-suite repeat for this controller-only correction. All executor checks
ended; native slot clear. Original reviewer assessment required. Root
AGENTS.md/LICENSE and other agents' work are preserved.
