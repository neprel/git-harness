# Missing-source component review — correction required

Reviewer reviewer/1. NOT ACCEPTED exact21a6c3ba9c69f385eb13dd04179e04a47bb0f0c7.
Submitted112 focused checks independently pass on frozen Mac3.13 snapshot, but
one additional meaningful shutdown-race regression fails. No native/client/
product edit or API/store expansion; TASK014 remains with original developer/1.

Defect M1: managed.ManagedAdapter.read_history catches FileNotFoundError around
the ENTIRE read operation, then returns MissingHistory if storage.ended is true.
A live path first calls current/protocol.exchange before opening the transcript.
protocol._endpoint.lstat/connect can itself raise FileNotFoundError for a retired
Unix socket. If owner exits between the initial ended check and the exception
handler, that socket error is incorrectly reclassified as absent native history.

Independent test_socket_absence.py reproduces exact sequence with existing real
native fixture transcript present, synthetic process observations True thenFalse,
and FileNotFoundError naming the socket from protocol.exchange. Returned value is
MissingHistory while native_file.is_file() is True. Actual private protocol source
can produce this error at endpoint lookup/connect; no invented native protocol or
global scenario is required. See socket-regression.log:1failed. This violates
FEATURE005R5 native-absence attestation: Core can select restore/newSID from the
canonical prefix without first reading an existing unsynced native suffix.

Minimum correction: classify only verified absence of the exact captured native
history file, not arbitrary endpoint/process/profile ENOENT. Narrow the catch at
the file-read boundary or independently re-attest that actual path absent after
validating ended origin. Socket-loss/existing-file and other unknown paths must
remain HistoryConflict/uncertain. Preserve legitimate missing-ended restore,
ownerless former-backend cold read, prefix/cursor identity and common replacement
guards. Add shutdown socket-loss regression; do not weaken MissingHistory or
common policy to pass. Existing supported real restore regression should remain.

Reproduce from frozen21a6c3b works snapshot:copy this experimental test into
works/tests/unit/test_review_socket_absence.py so existing workspace fixtures apply;
uv run --locked pytest -q --no-cov tests/unit/test_review_socket_absence.py.
The copied test is only in /tmp isolated snapshot; no product file was changed.
Submitted focused command in missing-source.md passes112 separately, demonstrating
the existing suite misses this case. Prior4cac2d9 component acceptance and all
history preserved. Correction must return to original reviewer before native
preflight; no native execution scope cleared by this review.

## M1 correction accepted as source component

Reviewer reviewer/1 PASS exactdbe827ee0947b4d5d4655532ed6759ceee264f7a. Original
M1 finding/log/rejected21a6c3b preserved. Corrected handler independently validates
the captured session_file and lstat re-attests actual absence before considering
positively ended writer evidence. Existing transcript after RPCsocket loss remains
HistoryConflict; socket disappearance no longer attests native history absence.
Non-ENOENT/liveness/origin uncertainty is not converted to MissingHistory.
No common policy/API or native fact workaround introduced.

Independent frozen113 submittedfocused +1 reviewer regression pass on Mac3.13
(114total);113focused offlineLinuxARM3.12 pass, Ruff passes. Developer shutdown
regression includes a real extra unsynced native user record and preserves all
bytes. Reviewer variant names actual socket in ENOENT and verifies unchanged
existing transcript/uncertain result. RealCore positive missing-ended freshB
restore/reuse and ownerless former-backend coldread still pass. Focused coverage
is diagnostic only; no fullnative/package/source promotion claimed here.

M1 CLOSED. Accept the narrow missing-source SOURCE component, not wholeTASK014.
Finalcohort/package/current public-composition review and exact finite native
preflight remain pending. No native execution cleared; no reviewer product edit/
native/model calls. Offlinecontainer removed/networknone/no mounts; raw logs and
commands preserved. Task remains assigned to original developer/reviewer.
