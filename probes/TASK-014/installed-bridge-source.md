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

## Live composition source checkpoint

Private ManagedAdapter now supplies live probe, one-shot uncertain send,
SDK-leaf/file-bound read, existing owned-session discovery, selective config and
direct Node/CLI launch with explicit generated extension. Public Adapter still
returns Unsupported for every operation; native capabilities/tested versions
remain empty. Source composition is not a native support claim.

Launch arrays preserve the exact selected custom registration file and strip
inherited Pi selection. Nested launch cwd stays the nested directory; explicit
extension search chooses the closest configured ancestor and refuses a changed
closest file. Native pin/installed-resource checks execute no client. Captured
resume uses its original profile/file and verified header; a missing saved file
never becomes a fresh native session. Pinned resource-loader.js:594-608 deduplicates
explicit/default extension paths by canonical path; user extensions stay enabled.

Live reads compare SDK SID/file/profile/explicit leaf before/after file capture
and after decoding, with stable regular-file inode/size/mtime/ctime. A leaf move
without bytes, in-memory-only branch, missing pre-persistence file, origin change
or late transcript mutation stays a conflict. No tail-derived live leaf. Shutdown
HistoryStore receives the typed Environment, rather than a raw mapping.

93 focused source tests pass in live-launch-focused.log. Full portable run after
the package marker correction:2508 pass,8 native deselected in
installed-source-portable-r1.log; full Ruff/format223 files pass. Initial full run
had only the old placeholder-resource expectation failure; retained log records
it, resource-marker-correction.log passes7 and the full corrected rerun passes.
Actual branch coverage is3556/4180=85.0717703%, distinct from combined90.3776445%;
raw coverage data is live-source-coverage.json. No native Pi launch occurred.

Offline build in dist/task014-source preserves prior tested Claude artifacts.
live-source-distributions.json verifies all11 Pi source files exactly match wheel
and sdist, with artifact hashes. These are source-checkpoint artifacts, not a
final accepted native release.

The extension now binds mutators to the captured origin and enforces its helper
deadline by rejecting and killing only that owned child. Revised fake results in
extension-fake-origin-bound and extension-fake-helper-deadline retain their exact
source/script hashes and exports. Latest synthetic stalled helper is stopped
after5024ms and startup retires its socket. Both runs execute Node only, no Pi,
actual SDK, Core registry or model. Earlier passing fake run is unchanged.

Remaining cold/import known-writer attribution is tracked in
writer-interface-question.md. Manager is preparing owner review of a possible
optional ProbeRequest registration selector; no common interface change is
approved or implemented here. No partial task submission/native scope requested.
