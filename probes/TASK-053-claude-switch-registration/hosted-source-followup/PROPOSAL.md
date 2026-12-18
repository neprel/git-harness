# TASK053/054 harvested failures: source-only follow-up

Developer/1, 2026-12-17. Source-only response to manager/reviewer terminal facts. No source changes beyond the separately granted two-file provisioning correction; no tests, Native, CI query/retry, observer or owner data. Independent source review is pending.

## Codex: configuration-path mismatch precedes cardinality

Reviewer reports both hosted OS cases fail at `tests/native/codex/capsule.py:267`, `len(merged["hooks"][event]) == 2`, before audited controller. Actual merged lengths are not in the safe report; do not invent them as observed facts.

Frozen source establishes a path mismatch:

1. The distinct-custom fixture sets `CODEX_HOME = workspace.root / "custom-native-codex"` and writes config.toml and seeded user hooks into that profile. `hook_path` is this custom root's hooks.json.
2. Public config is invoked with `--config-dir env["HOME"]` and succeeds. `commands/config.py` passes that explicit directory unchanged into ConfigureRequest.
3. `codex/configuration.py::hook_edit` writes **request.config_directory / ".codex/hooks.json"**. It does not route integration configuration through CODEX_HOME; FEATURE006 R1 and configuration.md define --config-dir as the integration directory.
4. The assertion reopens the *custom profile* hooks.json, a different file from the configured HOME/.codex/hooks.json. Its seeded description/first user hook can still match while the appended managed group is elsewhere. Static execution of these exact statements predicts the custom seed remains one group, but that is an inference, not a retained hosted length observation.

The exact two-group expectation is appropriate for the controlled seed of one user group plus one managed group. Do not weaken it to nonempty, accept arbitrary lengths, or label this a product duplicate-merge defect. The owning merge removes only recognized commands, preserves user/group settings and appends one managed group. Existing selective-merge/idempotence tests exercise that behavior. No malformed/duplicate actual output is demonstrated here.

Smallest proposed correction, awaiting manager grant: keep CODEX_HOME/config.toml genuinely distinct for Native profile qualification, but seed/read hooks in the **same selected project integration directory that public config edits**. Use workspace.work as --config-dir and workspace.work/.codex/hooks.json as hook_path, creating its parent for the user seed. Retain description/user-hook/other-event/config.toml-byte checks, exact two groups, normal Native trust/review and all lifecycle/delivery/history/cleanup oracles. This follows the existing project-config contract; do not change product config to globally redirect hooks through ambient CODEX_HOME or copy managed files into the profile after config.

Proposed scope is the existing Codex capsule and necessary existing native-gate/configuration unit home only. A meaningful ordinary control must capture the actual ConfigureRequest/public config destination with distinct custom profile and prove the seed/assertion refer to that destination while custom Native config stays unchanged. No synthetic controller or Native retry is authorized. Actual Native loading/trust behavior after the correction still needs separately sequenced acceptance; source analysis does not establish it.

## OpenCode: exact exported case, still coarse call boundary

The two harvested existing artifacts are exactly `{"result":"incomplete","case":"opencode-cases","phase":"startup"}`. Reviewer supplies Linux native-case start08:30:58Z/cancellation11:26:41Z. This identifies the cases composition, not the precise blocked call or a Native error. Cancellation remains incomplete qualification. Do not replace it with a timeout failure or infer a provider/registration/backend cause.

In cases_controller.py::launch_case, startup is published **after** per-case public run --print succeeds and confirms descriptor/runtime absent, and **before** pty.fork. The next readiness publication occurs only after all of:

- fork/exec actual Core run, PTY geometry setup and drainer start;
- wait for cases.jsonl containing a row with Native PID and directory from existing cases_fixture.ts setup, then exact PID/parent/cwd/selected-target checks;
- wait for literal `Ask anything` and `Build` in collected TUI bytes;
- type the fixed LAUNCH_INPUT_<label>, wait for its echo, then send Enter;
- wait for the selected descriptor file.

Each of the four launch cases overwrites the same coarse startup phase. Exported state has no label, completed-case count, route, pane frame or last predicate. Thus it cannot distinguish a missing plugin row, missing TUI text, input echo, selected registration, earlier fork/exec/I/O, or which launch case. Cases fixture rows are observation only; PID/directory absence can also prevent the first predicate despite some plugin activity. These are alternatives from source, not diagnoses.

`wait_for` repeatedly evaluates its predicate and raises if the TUI closes; it has no aggregate deadline. Existing Core errors/output could be present before a closed-pane result, but no raw private transcript or cases rows were exported in these artifacts. The project deliberately uses event-driven waits. The correct response to coarse evidence is an unknown exact phase, not new timecaps, relaxed text/PID/registration proof, arbitrary Enter or new instrumentation.

No concrete OpenCode correction is established by these safe facts. Preserve existing source/guards; ask manager to sequence any later focused evidence-bearing acceptance if the already-harvested original logs contain no finer facts. No automatic full-CI retry or additional Native attempt follows this proposal.

## Scope reconciliation

Reviewer reports all three Claude cases PASS on each OS. That supports their actual scoped modes at the harvested source; it does not prove universal fallback or fix original owner-state recovery. Codex failed before its actual controller, OpenCode is incomplete and remaining aggregate qualification is not passing. The separately demonstrated single-client elf_machine correction is a different test-preparation defect and cannot explain these hosted results.

Adjacent verification records the two safe OpenCode artifact hashes, relevant source hashes and preservation against the exact submitted provisioning-correction440-file receipt. Candidate archives/root LICENSE/index and prior evidence remain unchanged. TASK053/054 remain WORK; manager owns implementation grants and further qualification.
