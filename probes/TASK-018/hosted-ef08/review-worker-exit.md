# TASK-018 worker trace review — reviewer/1

Qualified SOURCE/CONTROLS PASS exact b961611bf37d405fa879fcfb1f8cdb1cf2da63c7.
This recognizes positive worker exit evidence; it does not establish the unknown
ef08 worker exit syntax or repair any historical hosted result.

The original complete worker exit path is preserved. The added path requires
an exact-worker zero-argument unfinished entry followed by that worker's actual
terminal zero status. Entry follows the exact hook's successful SIGTERM; actual
termination precedes hook completion, exact-child zero wait and parent exit in
the existing strict order. Missing/foreign/nonzero entry or status and incorrect
ordering fail. No worker death or controller success implies worker exit zero.
A literal resumed row is optional when terminal status positively proves the
nonreturning exit. The e9a3ea9d resume restriction was returned through native
coordination and corrected in b961611b; previous evidence remains unchanged.
This follows the existing verified lifecycle/cleanup requirement in FEATURE-011
R7 and FEATURE-004 R3/R4, rather than adding a syscall formatting requirement.

Channels alone changes strace -qq to -q. The [independent Python-only control](review_worker_exit_quiet.py)
uses the existing disposable Linux ARM image with no network or coding client:
-qq emitted one complete zero exit argument but no terminal status; -q emitted
both. [Result](review-worker-exit-quiet.json) verifies container removal. This
proves observability, not the hosted failure's cause. Existing -v/-s0,
destination decoding, raw-read count observation, trace/process selection,
16MiB resource cap and shared audit implementation remain unchanged.

[Scope and bound verification](review-worker-scope.json) confirms trace_rows,
exit_zero and wait_child_zero AST unchanged; the capsule is AST identical after
removing only four added scalar counters. All other works/workflow files,
including production, historical fixtures and packaged inputs, are unchanged
from ef08. A representative prior failure with the new counters passes the
unchanged public record_failure filter at 629 bytes including newline, below
2048. No raw trace or user data is exported.

Independent exact-snapshot verification: [179 Python checks](review-worker-controls.log)
pass in13.34s; [Ruff check/format299](review-worker-style.log),
[requirement map](review-worker-map.log) and [workflow lint](review-worker-workflows.log)
pass. This includes complete/split exits, optional/mismatched resume, missing or
foreign entries/statuses, nonzero status/argument, strict order, exact wrapper
argv and unchanged isolation/report guards. Product checks ran from the isolated
works directory with uv; no coding client, Native acceptance or image rebuild.

[Live ef08 native artifact verification](review-native-artifact.json) independently
binds artifact15575592398 to CI46821072308/exactef081c50 and ZIP SHA
01f2464c63de708845deb0c41d88cd3430666a6758b464cd2b60ee3b06e4b138; all six saved
JSON files match bytes. Native10PASS/1ChannelsFAIL/0errors-skips remains failed.
Controller0 passed its strict source-path rendered-reply/idle/history/normal-exit/
timer checks before the separate trace oracle failed; actual worker exit form
and status remain UNKNOWN. No weaker success claim replaces the failure.
[All12 portable ZIP digests and saved bytes](review-portable-artifacts.json) match
live GitHub artifacts. [Live run state](review-ef08-runs.json): CI failure,
PR Release success;12 portable3458PASS each, >=85% true branch coverage and8
foundation jobs pass. PR merge25d2db31 full tree4bb0cbf9 equals rawef08, independently
checked via GitHub commit API/local Git. No ef08 manual or distributions exist.

[Independent recomputation](review-worker-full-verification.json) of executor raw
JUnit/coverage confirms3472PASS/0failure-error-skip,18Native deselected,52warnings
in119.86s;4551/5348 true branches=85.09723261032161%. This is not a second full
suite execution. Package inputs are unchanged; prior29 distribution checks apply.

Whole TASK-018 remains OPEN, including current genuine hosted gates and a tested
manual build-only distribution artifact. No push, dispatch, retry, cancellation,
tag, publication, account action or owner approval request from this review.
No new local Native/image prerequisite is imposed for this test-only correction.
