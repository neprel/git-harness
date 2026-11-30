# TASK-027 truthful maintained native-case mapping

Reviewer/1 source assessment: tests/support/acceptance.py CASES and FEATURE-011
R4 require discovery/config/start/end/registration/native delivery/idle wake/
busy queue/check/run-resume/safe cleanup/nested layout. acceptance_nodes requires
all cases (and routes unless explicitlyexcluded), not a version gate. Existing
Claude mapping lacks native_delivery,busy_queue,nested_layout.

Qualified r7/r8 proves actual native delivery to the existing ordinary TUI with
exact payload/from and eventual MAIN/fixedreply, while publicsend remains
UNCERTAIN. A formal native receipt is not invented; actual consumption suffices
for the native_delivery evidence category. After the promoted implementation is
exactly reviewed, the proposed tests/native/test_claude.py::test_channels_existing_tui
can truthfully fill native_delivery only. This is a recommendation, not review
acceptance of currently mutable promotion files or a newNative execution scope.

BusyDEFERRED/no secondMAIN is a safe refusal, not busy queueing/admission. Do not
map it to busy_queue, rename CASES, add exemptions or weaken the genericgate.
The selected/ auxiliary registration path is not a nested native-agent launch or
nested settings-inheritance experiment. Do not map it to nested_layout. Existing
accepted owned/fallback mappings can stay unchanged; no unrelated evidence replay.

With only native_delivery filled, acceptance_nodes(claude,include_routes=False)
must still fail busy_queue+nested_layout. TASK018 full hosted/release and missing
cross-harness routes remain open. This does not prevent qualified TASK027 primary
Channels scope from completing once its own final source/test/docs audit passes.
Keep the promoted current-runtime node directly opt-in under existing strong
native confinement; no extra gate API/framework is needed. Wholeadapter/allroute
or hostedrelease acceptance is not implied and needs no invented pass.
