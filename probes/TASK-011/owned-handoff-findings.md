# Registration-only same-SID successor implementation

TASK-011 / owner-approved CHANGE008. Precise condition coordinated by manager/1
and reviewer/1 (owned-launch-review/handoff-source-assessment.md and follow-up
FD condition record). No new owner permission, common operation or guard change.

The original problem is reproduced with actual Core lease, launch.json publication,
parent/direct-child birth proof, register service and old captured metadata, plus
an owned Python candidate holding the selected native-format SID flock. Generic
OwnedAdapter correctly reports the new writer active, so register refuses. The
private RegistrationAdapter supplies a narrow predecessor answer only within
this one register call. Core then accepts and retires that exact launch intent,
creates a fresh label for the same SID and captures the new context. Ordinary
probe still sees the writer active afterwards. This is a fake-native/Core test,
not a full Core.launch.run or actual Codex handoff proof.

All conditions for the exception:
- Same predecessor/candidate H/SID, exact opaque captured origin/version and cwd;
  predecessor positively dead with its exact selected Core owner, never unknown.
  Incoming process differs, has no invented Core label/enrollment, and remains
  inside the existing real Core parent/child/digest/boot handoff.
- Existing Core handoff and selected NativeSession checked before/after. Exact
  intent snapshot is compared afterwards; descriptor change cannot be repaired.
- Incoming pinned native process/birth/argv/selected file/cwd/home, Unix peer/native
  version/home, sole loaded direct non-ephemeral root and local rollout path are
  checked. Advertised alias/physical endpoint and process/root are rechecked.
- Under native coordination, the CURRENT canonical SID lock is held AND only the
  known incoming PID's own fdinfo attributes that exact inode/device to its WRITE
  FLOCK, matching PID and full0..EOF range. Matching file descriptor stat must
  identify the same object; deadline/birth checked. At most4096FD entries and8192
  bytes per FD metadata read. No /proc/locks or global process scan, saved witness,
  new token, inode continuity/generation claim or PID exclusion.

Missing/mismatch/unlock/changed evidence yields unknown, not predecessor inactivity.
InMemory/read-only loaded metadata is insufficient. Pinned source trace from
ThreadManager publication to successful LiveThread persistence and exclusive
local writer acquisition is recorded in owned-runtime-source-notes.md; native
writer FD attribution is still required as a real integration proof later.
Different source SIDs use the unchanged generic probe. The helper supplies this
adapter only to register; finalization/ordinary APIs retain generic OwnedAdapter.
Core prelaunch/all known-source probes, leases/CAS/receipt cleanup remain intact.
No public Adapter/capability/default/config/protocol/metadata field is added.

Verification:245targetedPASS7.37s:30new handoff +215prior runtime/supervisor/API/
storage/context checks. Unit tests use actual disposable Python children/flocks,
actual Core owner and launch proof IO, and current Linux FD metadata on Linux;
macOS supplies only the unavailable Linux fdinfo surface in a private tree.
Native platform flag and native peer/RPC are fakes; no Codex/Claude/owner state.
Includes old generic self-conflict/new scoped success, alive/unknown old process,
wrong/missing origin/owner/handoff, wrong SID/unloaded/readonly/ephemeral/subagent/
pathless root, loaded InMemory-style no-writer case, foreign PID holding sameSID,
changed root/descriptor/intent/endpoint/new process, wrong peer, exact kernel-lock
shape/device/inode/FD target/range, deadline and finite FD inventory. Ordinary
probe still busy and public registry untouched. All Python children ended.

First combined113 tests:112PASS1FAIL. The positive fixture published a live child
intent before taking launch_lease, so existing Core correctly rejected an already
active prior launch. Corrected fixture takes Core lease before publishing intent,
as real launcher does; no product guard weakened. Initial test imports/long lines
corrected. Original failed log owned-handoff-focused-first.txt retained. Final245
PASS/log owned-handoff-focused-second.txt, Ruff173files/format/workflow PASS.

Reproduce from works/: uv run --locked pytest -q tests/unit/test_codex_handoff.py
tests/unit/test_codex_owned_runtime.py tests/unit/test_codex_owned_launch.py
tests/unit/test_codex_api.py tests/unit/test_codex_storage.py
 tests/unit/test_native_contexts.py --cov-fail-under=0.

Prior2148macOS/Linux full portable evidence is only source010cc5c, not this new
handoff source. No new full matrix/build/installed-wheel/native composition claim
yet. Request original reviewer source/fake assessment, then exact frozen bounded
LinuxDocker installed-wheel fixture preflight. That fixture must exercise actual
Core.launch.run/launch.json, actual native backend SID flock attribution, idle
registration without inference, queue wake/busy and original-receipt cleanup.
No direct-register-only substitute. Native tests ONLY fresh Linux Docker/private
unmounted home/config/state/workspace, pinned clients/local mock endpoints. No
host native help/version or owner native root/home/config/session access.

## Frozen successor source portable matrix

Exact a2f225c:2178macOS3.13 checks PASS71.42s and2178LinuxARM3.12.12 PASS75.79s,
5native deselected each/no warnings/RuffPASS. Actual branches macOS
85.69511540526034%, Linux85.88298443370907%.
Linux uses real owned Python process FDinfo for the positive/foreign/unlocked
writer controls; still no native Codex/Claude. No mounts/networknone/container
removed and both checks ended. Exact source/image/archive/driver recorded in
owned-handoff-verification.json; no build/native/Core.launch.run acceptance.
