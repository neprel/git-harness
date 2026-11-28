# TASK-011 installed API fixture bootstrap correction

Product source remains34169514dd058f0918b389245ca83a86cc8a60e0. No runtime,
controller, native pin, dependency, timeout, public capability or scenario change.
The corrected capsule only retains setup stdout/stderr and uses bounded setup.
Execute it with explicit existing image51, never the driver default image.

## Preserved failures

- `resumed-api-native-first/`: original fc73 capsule from ca55f5f failed before
  any audited root/client invocation. Existing isolation, child-audit and artifact
  checks passed; private venv creation failed. Container removed. This is not a
  product API failure or native RPC observation.
- `resumed-api-bootstrap-layout.json`: metadata-only inspection established that
  image3e has Python but no project venv or global runtime dependencies. Existing
  accepted image51 has the venv and identical pinned Codex binary/lock/Node/ps.
  Both inspected containers had no native processes and were removed.
- `resumed-api-bootstrap-smoke/`: first bootstrap failed; its wrapper asserted
  before exporting inner diagnostics. No detailed cause is claimed.
- `resumed-api-bootstrap-smoke-second/`: setup/install passed, guarded import
  rejected croniter's standard-library platform.architecture Python executable
  inspection through `file -b`. The exact failed capsule is retained as
  `resumed-api-bootstrap-smoke-second-exact.py` (ec403b45). No native client.

## Successful offline smoke

`resumed-api-bootstrap-smoke-third/verification.json` verifies all63 installed
runtime files against wheel6e4f3851 and four dependency versions against uv.lock.
Fresh private installation imports actual codex.api; guards reject sockets and
native execution, allowing only readonly `file -b` on the Python executable.
Driver exit0, networknone, no host mounts, container removed. This smoke is setup
only: no native client, provider or RPC success is claimed.

Image: sha256:51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad.
Existing Python: /workspace/works/.venv/bin/python. No dependency resolution,
new image, native pin or network installation. Codex0.165.0 binaryb32ece31,
lockee729335, ps9d20cb2f match prior fixture requirements. Full hashes are in
layout/smoke evidence and the native capsule assertions.

Driver `source` field is the repository metadata checkpoint at execution, not
product runtime authority. The capsule embeds exact341 source archiveb6d718a2,
wheel6e4f3851 and unchanged controller7636b28b; the native manifest records hashes.

## Reproduction and next gate

From works/:

```sh
uv run --locked python ../probes/TASK-011/run-native-probe.py resumed-api-bootstrap-smoke-capsule.py resumed-api-bootstrap-smoke-third --image sha256:51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad
```

Do not overwrite existing evidence directories. Manager authorized one corrected
same-scope native observation after original reviewer exact fixture preflight.
Use native-resumed-api.py and a fresh resumed-api-native-second evidence directory,
explicit image51 above. Existing55s invoke/120s outer/isolation/audit and fixed
local mocks remain. This proves only installed readonly metadata if successful;
lifecycle authority, delivery and full TASK-011 acceptance remain open.

## Corrected-image native result and counter correction

`resumed-api-native-second/` preserves exact dacace27 execution, one audited root,
mandatory denial/child audit/artifact checks passed, private setup0. Native fixed
turn completed and parent provider recorded2 actual local requests/no rejections.
Controller timed out waiting for its JSON counter (still0) before ANY product RPC:
the capsule instrumented Handler._chat but wire_api is Responses. Controller then
forced TUI cleanup; native daemon stop0 and exact owned updater cleanup completed;
driver exit1/container removed. No product API result is claimed. Exact failed
capsule remains in9f4a04e/3a4d52f; no evidence or failure is overwritten.

The corrected generator instruments Handler._responses; unchanged controller and
source/wheel/timeouts/scenario. `resumed-api-provider-counter-smoke.py` extracts
that exact function from the frozen capsule AST and makes actual local HTTP
Responses requests, nonstreaming then streaming. Both body checks and counter
increments1/2 equal actual provider requests. Smoke JSON records corrected capsule
hash0fff7599. No native client. First smoke launch had a test-support import path
error before HTTP; preserved as first.txt, corrected script explicitly adds works
cwd for importing tests.support.

Remaining completion path cross-check: native-second reached the fixed-reply/done
terminal marker, while prior qualified API2 controller uses the same rollout
session_id, UDS peer, read/loaded metadata. Product unit tests cover actual local
UDS framing and four expected RPC methods. The installed native client path must
still demonstrate exact four methods, unchanged provider count, normal quit/daemon
stop and exported trace/controller evidence. These are assertions of the unchanged
controller, not passed native outcomes. Original reviewer must assess the entire
readiness/RPC/export/cleanup path before manager-authorized ONE same-scope retry.

## Installed readonly product observation passed

After original reviewer full-path preflightf13a848, exact0fff7599/explicit51 run
`resumed-api-native-third/` passed. Source341/archiveb6d718/wheel6e4/controller7636
remain exact. Private installed module hashfbed51f1 equals source. Actual native
peer PID/UID/birth/executable/version/home and exact SID/cwd/path verified; loaded
idle direct-input root nonephemeral metadata returned. Exactly initialize,
initialized, thread/read, thread/loaded/list; provider baseline2 and RPC delta0.
Native TUI exit0, daemon stop0, no forced TUI, exact owned updater cleanup; driver
exit0 and container removed. Mandatory external denial/positive child audit and
final local connection audit passed. Optional announcements proxy rejected external
CONNECT without opening a tunnel. No real credentials or inference.

verification.json records immutable artifact hashes including raw terminal bytes,
RPC controller/stdout/stderr and trace. Previous failures remain unchanged. This
verifies only the private installed readonly component on Linux ARM64 with pinned
Codex0.165.0. No activation/lifecycle/delivery/capability/full TASK-011 acceptance.
Next: original reviewer scoped evidence assessment, then simplest process-owned
route source assessment in resumed-embedded-source-assessment.md. No additional
native launch is authorized by this successful result alone.
