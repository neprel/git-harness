# Writer/Core source review — reviewer/1

Source `fc8f0b5169c36bd654ca2660c58a462b4c109f00`: correction required.
This is a component review; TASK-026 remains with original developer/1 and its
previous receiving-case acceptance456af888 remains unchanged.

## R1 (P2): owner-bearing history reads bypass original proof validation

`works/src/git_harness/harnesses/antigravity/storage.py:17` replaces the old
runtime.context validation with read_context.resolve/home only. Stable saved
context is needed for ownerless imports, but an owner-bearing session now reads
history and returns an imported projection even when its original runtime proof
is absent. Existing runtime.context correctly rejects exactly that session.
The same omitted call also removes its owner process/home consistency checks.
FEATURE-005 R4 requires exact selected binding/proof validation to take precedence
over stored context; context must not repair a missing selected proof.

[Reproducer](review_writer_owner.py), [actual output](review-writer-owner.log):
use the submitted synthetic writer fixture, verify ordinary ownerless read, then
supply RuntimeOwner with lost original proof. runtime.context raises HistoryConflict;
storage.read nevertheless returns2events/projection. No Native run or host mutation.
Reproduce from exact source works/ with:
`uv run --locked python /absolute/repository/probes/TASK-026/review_writer_owner.py`
Expected current exit1; corrected owner-bearing read must reject the invalid
proof while preserving ownerless saved import/recovery/file-alias reads. Restore
existing proof checks conditionally when an owner is provided; no new common
interface or authentication mechanism is requested.

## Independent verification

Isolated exact Git snapshot under /tmp/git-harness-review-fc8f0b51/works:
37 focused writer/integration tests pass6.01s; Ruff and format264files pass.
[Full macOS output](review-writer-full-macos.log):3016pass/1failure/12deselected,
89.82% coverage102.30s. The one failure was review setup: initial archive included
works/ but omitted root.github workflows. After extracting exactfc8f0b51.github,
that exact CI release test passes1/4.76s. Thus every collected test passed with
the required repository fixtures; no product regression is attributed to that
setup failure. The focused independent reproducer exposes R1 outside those tests.
Reviewer Native executions0. Developer final Linux/package evidence is pending;
not accepted by inference. No product edits. RootAGENTS/LICENSE/peer changes intact.

## R1 closed at b575e986 — reviewer/1

Exact `b575e986ec7e3219a5eb64a4ed3f5c892fd52503` restores runtime.context when
owner is present, before receipt/profile reads. The ownerless stable saved-read
path remains available. Independently reran the original reproduction:
[corrected output](review-writer-owner-corrected.log), exit0.38 writer/integration
tests pass4.93s (including recovery/reuse/deleted restore/unknown-result no-repeat,
Native enrollment context, saved alias and negative missing-owner proof);
270 Antigravity/history checks pass3.78s. Ruff/format14files pass.

[Binding/check record](review-writer-corrected.json): independently compared all
352 tracked works/ files in the tested isolated snapshot with committed b575e986
bytes. R1 is closed; no further source finding. This accepts the reviewed writer/
Core source component only. Developer final corrected Linux/package QA and actual
Core-to-Native writer/recovery/reuse/suffix evidence remain separately pending;
prior manually assembled receiving evidence is not transferred to those gates.
FullTASK026/capabilities/lifecycle remain open. Routine verification proceeds under
9b39973a without another binding/manager pause. ReviewerNative0/product unmodified.

## Corrected final QA bound at 8a7fd4ad — reviewer/1

[Independent QA binding](review-writer-final-qa.json): all485 QA and490 Native-case
input SHA-256 values independently match exact committed8a7fd4ad bytes. Manifest
SHA25626048124c89c3889d0f08c6c2d68505f166a83ea2d303cab06c52b0990df2169
and afeed85072ccd98a2fed692f9314371ced7932c688c8cbb297a14b96049d120c.
Both package artifact SHA-256 values match; every108 product source file in wheel
and sdist equals committed source. Final3018macOS/89.84%/96.09s and
3018Linux/89.97%/116.47s reports inspected,12native deselections;29distribution
report PASS. Linux commands all succeed through test/import/removal, final inspect
confirms absence; reviewer independently confirms that same QA container absent.

Independent offline core_candidate test passes1/0.17s with actual Core/writer/files,
including recorded-result recovery/reuse and suffix/no-op helper. No Native run by
reviewer. Corrected source/package QA accepted narrowly. Actual receiving Core
composition is running with developer and remains pending independent evidence;
no transfer of the prior hand-built candidate proof and no whole-task acceptance.
