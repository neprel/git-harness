# Exact launch selection and managed native connection

Qualified component product `7d1cf41b4a8bfb70c8ea1dcb4ecbff038dfa1a60`;
documentation-only follow-through `a3ff2f2`. TASK-013 remains work/incomplete.

## Result and scope

The installed Linux ARM OpenCode2.0.23 first-start public `run` enrolls the
selected explicit `one.json` in its actual cwd. The native TUI is the launcher's
verified direct child; the enrollment binds that process and exact file. A
conflicting inherited private selection is stripped and replaced; the default
registration is not created. `run --print` creates neither target nor runtime.
Public check returns0/availableTrue. Core/TUI exits0 normally, backend survives
view exit, official native service stop returns0.2 fixed loopback-provider calls,
no paid inference; full child audit, positive egress denials and container removal.

This is not full launch/resume/history/macOS or TASK-018 acceptance. Native two-file
same-cwd, default/custom directory cases and saved-session resume still require
their remaining scoped verification. Ordinary tests distinguish two files with
one cwd, configured non-JSON FILE, invalid selections, unchanged parent environment,
stripped inherited context, manual native startup and platform capability gates.

## Minimal implementation

- `4b5a1ef`: owner-approved LaunchRequest.registration_path and callers; OpenCode
  private child selection via existing LaunchPlan.environment. Prepare consumes
  an exact canonical file, never completes it again or falls back when malformed.
  Absent private context retains ordinary configured lookup. Existing Core
  launch.json/native-owner checks remain at their existing applicable phase;
  fresh empty targets do not fabricate predecessor authority.50 focused tests pass.
- `6d548f5`: public Linux adapter launch wiring, native --session argument;
  Mac remains unsupported.51 focused checks pass.
- `10f4145`: create the target runtime0700 before creating the nested launch lease.
  Previously mkdir(parents=True) created that ancestor0755 under umask022, which
  accepted activation privacy checks correctly refused. Existing directories are
  not chmodded; unsuitable existing0755 still fails that guard.141 focused tests
  and independent reviewer assessment pass (launch-runtime-review/review.md).
- `7d1cf41`: managed native connection compatibility inside the owning package.
  Captured backend UID/birth are checked first. For actual serve --service, use
  its own XDG state/HOME profile's existing private native Service.Info; require
  exact captured PID/URL and2.0.23. Missing/mismatched information fails closed,
  with no caller-profile/environment fallback. Stdio/default serve retains its
  captured backend environment credential, including the native legacy variable.
  Reuses existing bounded regular-file reader; no new dependency or file format.

Generated native credentials remain only in the private native file inside the
removed container and local client memory. No credential is added to agent.json,
ownership/responder records, CLI output, logs or evidence. The fixture records
only service PID/URL/version and credential-presence booleans; Endpoint repr
redacts auth. No new public setting, Core field, broker or authentication protocol.

## Causal native comparison and preserved failures

Every output directory below is a separate invocation; none is relabeled passing.

| Evidence directory | Exact source | Observation |
|---|---|---|
| native-managed-first |6d548f5|Target publication times out; normal Core/TUI/service stop.|
| native-managed-second |6d548f5|Same failure; records native generated credential present and backend initial environment absent.|
| native-managed-third |6d548f5|Observer captures actual refusal: activation runtime directory is not private and owned.|
| native-managed-private-runtime |10f4145|Fixture typed before prompt ready; stayed home, zero provider calls, no registration observation.|
| native-managed-private-runtime-second |10f4145|Unintended identical control after local reconstruction assertion failed; same capsule hash, same input-loss result, zero provider calls. Preserved.|
| native-managed-prompt-gated |10f4145|Rendered prompt and fixed-input echo gate; actual enrollment succeeds, public check5/unknown, Core/TUI/service stop0.|
| native-managed-fixed |7d1cf41|SAME gated controller; actual enrollment and public check0/availableTrue, normal cleanup.|

The last two controllers have identical SHA256
`e668d1e2160ef12b5e7be41d9c57db4728ad9c86a82e9459e485e81abaf6766d`.
Their only Python/TS wheel implementation difference is witness.py. This isolates
the managed connection correction from prompt readiness and directory creation.
The first two runtime-fixed failures do not demonstrate a product failure; no
guard, timeout or provider behavior was weakened to correct that fixture.

Exact capsules: managed-first-exact.py, managed-second-exact.py,
managed-third-exact.py, managed-private-runtime-exact.py (both identical controls),
managed-prompt-gated-exact.py; final ../native-managed-launch.py. Third capsule was
reconstructed from unchanged controller/archive/original embedded wheel and its
original385fe5e3 SHA256 was verified; a local reconstruction assertion first caught
an extra import before restoring the exact bytes. That failed local assertion
started no native code itself; the following shell command caused the duplicate
unchanged control described above.

## Verification and reproduction

1496 portable tests pass on macOS3.12.13 and isolated Linux ARM3.12.12; no skips,
one deliberate native deselection. Actual branch coverage85.3191%/85.5319%.
Ruff/format/workflow lint pass. Wheel/sdist build and29 distribution checks pass
at7d1cf41; all56 package Python/TS files match installed native archive, wheel
and sdist. WheelSHA b02e47c39a651fdbf55356557196bc04e0b87a7ce502631fb6a682a78de349b5.
See verification.json, mac-full.log/mac-coverage.json, linux/, distribution.log.
Documentation-only a3ff2f2 changes no runtime Python/TS bytes; prior build/native
reports retain their exact7d1cf41 qualification.

From works/, `uv build` at the exact product revision, then
`uv run --locked python ../probes/TASK-013/launch/generate-managed.py REVISION`
freezes matching committed source, wheel and controller. Run
`uv run --locked python ../probes/TASK-013/run-native-probe.py
native-managed-launch.py UNIQUE_UNUSED_DEST`. The immutable final capsule can
instead be replayed unchanged without regenerating it. Same accepted native image,
binary/source/lock/audit pins as prior TASK-013 evidence; no mounts or networking
beyond the isolated loopback fixture. Source contract is in source-contract.md.

All executor checks ended; native slot clear. Original reviewer must assess this
qualified component. Root AGENTS.md/LICENSE and other agents' work are preserved.
