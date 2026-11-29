# Private owned-runtime common-operation component

TASK-011 / owner-approved CHANGE-008. New runtime.OwnedAdapter is private to the
helper and verification; public registry still uses unchanged Unsupported Adapter
with no capabilities. No native composition/default/task acceptance.

Live probe verifies original Core owner/SID/captured home/cwd, exact pinned native
standalone process, actual kernel peer/version/home, loaded direct non-ephemeral
root, and unchanged advertised/physical endpoint identity. It reports native
idle/active/waiting plus safe_queue only; safe_terminal remains false. It never
uses composer/pane state or starts a backend. Send compares expected original
owner, calls the reviewed single queue method once, then rechecks process and
endpoint identity. Failures always return uncertain/no retry/no terminal fallback,
including a changed process after a receipt. Accepted means native admission only.

Cold probe requires exact captured context, validates actual native source/version
with accepted storage.read, and observes pinned native coordination/SID flocks
read-only/nonblocking. It neither creates nor removes lock files. Selected SID
writer held means busy; busy coordination or invalid/changed namespace means
unknown. No lock namespace means inactivity at that observation only: every pinned
local writer creates coordination before acquiring its writer. Native resume must
still acquire its own exclusive writer lock. One dead process/socket is never
sufficient. No lifecycle-generation/witness lease or global process census.
Native source/acquisition references and the separate same-SID handoff issue are
recorded in owned-runtime-source-notes.md. This generic probe correctly still
reports the incoming same-SID writer active; no registration exception exists yet.

Read_history refuses missing context instead of ambient-home fallback, then reuses
accepted native storage/codec. Write_history reuses fresh exclusive materialize;
launch reuses reviewed private plan. Helper supplies a local OwnedAdapter copy of
the existing registry; no global registry mutation, common interface field or
operation. Other unimplemented public methods/capabilities stay unchanged.

215 targeted portable/fake/Python checks PASS3.19s:29new runtime,54supervisor,
53API,53storage,26contexts. Logs owned-runtime-focused-final.txt; Ruff171file
format and workflow lint PASS. First73runtime+pre-R1supervisor checks PASS1.68s;
initial lint found unused imports and a long test command string, corrected.
Second215PASS3.14s; final after changed-lock disappearance handling215PASS3.19s.
Tests exercise real Python flock contention in disposable homes, read-only lock
bytes/inodes/times, cold imports, held selected writer/dead-old-owner, busy native
coordination unknown, invalid namespace, original-owner mismatch/no IO, live
root activity flags/unsuitable roots, one queue call, timeout/changed-process
uncertainty with no fallback, captured-only reads and untouched public caps.
All Python holder children end via fixture cleanup. No native Codex/Claude,
owner home/config/session/native-root access, network or provider calls.

Reproduce from works/: `uv run --locked pytest -q tests/unit/test_codex_owned_runtime.py
tests/unit/test_codex_owned_launch.py tests/unit/test_codex_api.py
tests/unit/test_codex_storage.py tests/unit/test_native_contexts.py --cov-fail-under=0`.
Standard Ruff and scripts/lint_workflows.py checks; full matrix/build not yet claimed.

Source-only additional official files with verified Git blobs/SHA256 and MIT
notices are in owned-server-source/, supporting loaded-root publication and
InMemory countercase assessment. npm launcher source was inspected but no npm
resolver implemented: current helper explicitly accepts only pinned direct native
binary on PATH. No native invocation was used to discover source behavior.

Remaining same-SID registration condition is under manager/reviewer source
coordination. Exact bounded installed-wheel Docker composition fixture/preflight
still required afterwards. No extra native loop or owner approval is requested.
Native tests ONLY fresh Linux Docker/pinned clients/local mocks/private unmounted
home/config/workspace; never host native help/version or user state.

## Frozen generic runtime portable matrix

Exact source010cc5c:2148macOS3.13 and2148LinuxARM3.12.12 portable checks PASS,
5native tests deselected each/no warnings. macOS actual branch coverage
85.74918566775244%; Linux85.93919652551574%.
Verification JSON names immutable source/archive/image/driver, no mounts/network
none, native0 and removed Linux container. Full logs/XML/coverage retained.
Ruff passes both; build/package not run at this component checkpoint.
No successor registration exception or native composition proven by these checks.
