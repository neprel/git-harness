# Installed extension/Core bridge source checkpoint

Source/fakes only. No Pi launch, real SDK execution, model request or native
integration acceptance. Public adapter and capability advertisement remain
unsupported. Core history/launch/probe composition is still incomplete.

The generated project-local extension captures SDK SID/file/cwd/profile and opens
its own bounded Unix socket. Native-owned subprocess pipes invoke the isolated,
installed Python guard and Pi-local prepare/register/finalize functions. The
Python helper verifies the direct native parent, pinned Node/CLI/root JS bytes,
explicit extension path, installed extension bytes, captured profile and process
birth. Pins are unchanged. The root JS aggregate is the sorted165 exact records
from retained native-initial.py EXPECTED_MODULES, not an upgraded package.

Core returns the original legacy owner label to the extension. The extension
freezes that receipt in memory. Same-SID reload retires the old endpoint without
quit cleanup; new registration preserves Core's exact owner. Different-SID live
replacement still refuses. Finalization carries the original owner/source into
Core sync/stop guards and attempts stop after sync failure. It never adopts a
newer descriptor label. Captured file/profile origin does not assert writer
inactivity, file existence, or an active branch leaf.

Python checks from works/:

```
uv run --locked pytest -q --no-cov tests/unit/test_pi_native.py tests/unit/test_pi_registration.py tests/unit/test_pi_protocol.py tests/unit/test_pi_read_context.py tests/unit/test_pi_configuration.py
```

73 pass in installed-bridge-focused-r1.log. Synthetic file/process fixtures test
the native-parent checks without executing Node/Pi. Real Core registration tests
preserve labels and reject live different SID. Real local sockets use Linux
SO_PEERCRED or explicitly fake the unavailable Mac PID credential; no Mac Pi
support follows. Pipe tests require EOF, one unambiguous frame and a total deadline.
Ruff passes in installed-bridge-lint.log. Earlier failed logs remain unchanged:
context decoder str/bytes error, missing Path import, reserved pytest fixture name,
and overly long pytest temporary socket path were corrected before this result.

Extension-only source check from works/:

```
uv run --locked python ../probes/TASK-014/run-extension-fake.py
```

extension-fake-result/report.json records source/transformed/fake resource hashes,
the existing pinned private ARM image, network none/no mounts, exit0 and container
removal. Pinned Node22.19 built-in type stripping executes the actual extension
source with exactly two substitutions: synthetic SDK import and synthetic helper
argument array. No actual Pi SDK, Core registry, client CLI or provider executes.
The fake SDK deliberately leaves its old getter callable after reload. Checks
cover0600/0700 paths, exact owner refusal, explicit leaf, absent pre-persistence
file, literal Unicode idle/busy followUp calls returning only uncertain, malformed
frames, old socket cleanup, reload preservation and final original receipt. The
fake helper writes its inputs; these are synthetic records, not native evidence.

Remaining: complete and test actual common adapter launch/probe/history methods,
known writer/reference safety and installed package composition. Then freeze one
finite integrated native scope for original reviewer and manager approval. No
native replay or new native scope is authorized by these source checks.
