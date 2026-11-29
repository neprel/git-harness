# Private owned-server supervisor source checkpoint

Scope: owner-approved CHANGE-008, TASK-011. Public adapter remains unsupported;
no capability, native composition or task acceptance is claimed.

New private owned.py verifies the standalone backend's exact PID/birth/UID,
argv/cwd/home/selected-file context and pinned Linux ARM executable bytes, then
rechecks process facts. This is separate from unchanged embedded SessionStart
argv verification. It never executes version/help. The already-reviewed RPC
client verifies kernel peer, native version/home and complete loaded inventory.
Idle bootstrap selects exactly one loaded direct root at the expected cwd and
requested resume SID, without a prompt/thread-start/inference. Empty inventory
waits within one total startup budget; ambiguity and wrong roots refuse.

Private launch.py produces the installed isolated version/origin/digest guarded
helper invocation. Core retains its outer cwd and exact selected path. Resume
routes only a validated existing captured/proven opaque home/cwd (including
checkpoint context), never an unrelated caller home. No home clone or config edit.
The helper starts exactly the explicit native server and remote TUI argv from
CHANGE-008. Server stdio is DEVNULL; native TUI inherits terminal I/O. Private Unix
endpoint directory is short,0700 and per-run. It is never a shared daemon endpoint.
The current private resolver accepts only the pinned direct native binary on
PATH; npm launcher routing has not been added or claimed.

After root verification, direct Core.register(return_receipt=True) freezes the
returned label plus already verified native process/runtime/SID and target once.
Interactive wait has no total deadline and treats terminal Ctrl+C as native turn
cancellation. Foreground SIGTERM/startup interrupts enter bounded finally.
Cleanup ignores further SIGINT/SIGTERM while each owned child has a bounded
terminate/kill/reap phase; it does not stop global daemons or enumerate clients.
Normal server termination precedes guarded final history synchronization. Forced
or nonzero backend exit remains uncertain, not proof of a flush. Worker stop uses
only the frozen original receipt and is always attempted after sync failure.
No shutdown current-label lookup, unguarded stop fallback or paired End inference.
Only the saved socket inode is unlinked after both children exit; changed endpoint
or unrelated private-directory contents are retained with an uncertain result.
SIGKILL/helper crashes cannot run finally and are not claimed to do so.

Source basis: managed-routing-source/manifest.json and existing cleanup decision
brief document native listen/remote/drain/shutdown_threads behavior. Native process
and RPC implementations are reused, not copied upstream code. New files add no
common operation, NativeSession field, registry, framework, dependency or pin.

Verification: owned-launch-focused-final.txt:123PASS,44new supervisor +53API+
26context checks. No native Codex/Claude, owner state or provider calls. Tests cover
ambiguity, exact process fields/recheck, digest refusal without execution, startup
partial failures, exactly two child argv/I/O, idle root/no history, immutable receipt,
interrupt restoration, actual bounded Python SIGTERM-ignore child kill/reap,
forced-backend uncertainty, cleanup failure ordering, changed Core owner refusal,
sync-failure-to-stop, endpoint replacement/unrelated file retention and captured
resume home/cwd with disabled history. Ruff169files/format/workflow lint PASS.
First30-test run28PASS2FAIL: fake _endpoint_identity made missing socket appear
present during cleanup, and endpoint test used an overlong pytest tmp path. Both
fixture issues fixed using real short private Unix socket paths; original failure
log retained. Second30PASS, final123PASS. No runtime guard loosened for failures.

Reproduce from works/: uv run --locked pytest -q tests/unit/test_codex_owned_launch.py
tests/unit/test_codex_api.py tests/unit/test_native_contexts.py --cov-fail-under=0.
Standard Ruff and scripts/lint_workflows.py checks; logs alongside this report.
Full portable matrix/build/wheel verification not claimed at this checkpoint.

Remaining work: private adapter probe/send/history integration and native writer
inactivity checks, normal npm executable selection if supported by inspected
upstream source, then exact reviewed installed-wheel Docker fixture preflight.
The helper currently uses the existing registry, whose public Codex methods stay
Unsupported. Therefore this private source checkpoint does not establish resume,
final history success, real pre-inference registration, queue wake/busy behavior,
native flush/child descendants cleanup, import or overall lifecycle support.
Native tests remain ONLY fresh Linux Docker/pinned clients/local mock APIs, with
no host native invocation/version/help or owner home/config/session accesses/mounts.

## R1 native rendezvous correction

Reviewer found bc6161c rejected the pinned native Unix alias. Confirmed:
transport/unix_socket.rs binds a protected physical socket,0700 fixed root,
0600 socket, then symlinks the advertised --listen path. The original plain
synthetic socket fixture missed this native behavior. Review/source/old failure:
owned-launch-review/review.md and upstream/manifest.json; unchanged originals.

Corrected owned.py preserves the advertised argv/path, verifies canonical parent,
and recognizes only the pinned deterministic physical address: canonical /tmp /
codex-daemon-EUID / SHA256(canonical advertised parent joined with its filename).
Additional official source bytes are owned-server-source/uds-{lib,daemon-directory}.rs,
with verified Git blobs/SHA256 in its existing manifest and retained MIT notices.
First attempted source path utils/uds was404; actual crate uds fetched/verified.
No native execution was used to discover these facts.

Transient Endpoint captures alias inode and exact physical socket inode/path.
It validates the native alias target, owner,0700 protected directory and0600
physical socket; existing native PID/birth/executable/version/home and kernel
peer verification remain. Bootstrap compares the captured endpoint again after
root discovery, before Core registration. No new descriptor/proof field/token.
Cleanup checks both captured objects before removing either, only after both
owned children exit. Native normal unlink of either/both is accepted; changed
alias/physical object or unrelated files are preserved. No directory/global scan,
blind symlink follow or global native cleanup is introduced. Physical shared root
is never removed; forced shutdown remains uncertain as before.

133 targeted portable tests PASS2.44s:54supervisor+53API+26contexts, with10 new
native-shaped UDS/alias/process/capture/replacement/normal-unlink controls. Ruff
changed source/tests and formatting PASS. Logs owned-launch-R1-*.txt. Every
supervisor test uses an explicitly monkeypatched private protected root; none
accesses the host's native Codex socket directory or user state. The original
reviewer generic physical-name fixture demonstrates the old shape failure;
new regressions additionally enforce the source-exact hash/root and intentionally
refuse arbitrary aliases. Use the source-shaped private fixture for corrected
replay, not an unmodified generic physical-name fixture that would reference a
real host-native root in the new implementation.

Public adapter still Unsupported. Runtime integration draft and its first fake
checks are uncommitted and excluded from this correction. No corrected full
matrix/build/package/native-composition claim. Return to original reviewer;
continue approved runtime source after this checkpoint. NativeCodex/Claude0,
Docker-only/private-home/mock-provider constraint unchanged.
