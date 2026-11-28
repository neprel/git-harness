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
