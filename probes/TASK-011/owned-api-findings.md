# Private owned-server API checkpoint

Approved source: CHANGE-008; TASK-011. This extends the existing private RPC client,
not the public adapter or its capabilities. No native client ran for this checkpoint.

`Client.loaded()` requires a complete native inventory for idle bootstrap.
`Client.queue()` preflights the exact loaded/direct/non-ephemeral root and cwd,
submits one native `thread/queue/add`, then checks the echoed literal input,
client message ID, nonempty submission ID and original peer process lifetime.
Any failure after the request boundary is AdmissionUncertain and must not retry.
The receipt proves admission only. No terminal state, startup or provider turn is used.

Pinned protocol source: owned-server-source/manifest.json; original Git blob and
SHA256 recorded. `UserInput::Text` uses `text_elements` (turn.rs455-461), not
textElements: enum rename_all renames variants, not their fields. MIT LICENSE and
NOTICE retained. No upstream implementation code copied.

Verification (portable isolated fake Unix WebSocket; no Codex/Claude execution):
53 tests PASS (35 existing and18 added), owned-api-focused-final.txt. Includes
idle/active admission ordering, literal Unicode/newline, uncertain receipt/drop/
timeout with one mutation, unsuitable roots, bad/oversized inputs, complete and
incomplete inventories. On Linux the fixture uses kernel peer credentials; macOS
mocks only the unavailable Linux peer syscall, as in the reviewed original tests.
Ruff src/tests/scripts,166-file formatting and workflow lint PASS; corresponding
owned-api-{lint,format,workflows}.txt. No full matrix/build claim for this draft.

Reproduce from works/: `uv run --locked pytest -q tests/unit/test_codex_api.py
--cov-fail-under=0`; `uv run --locked ruff check src tests scripts`;
`uv run --locked ruff format --check src tests scripts`;
`uv run --locked python scripts/lint_workflows.py`.

This does not prove the owned server/TUI composition, idle bootstrap, queue wake,
writer exclusion or finalization; those remain separately required. Native tests
must use fresh Linux Docker only, pinned clients and local mock endpoints, with
no host native execution or user home/config/session access or mounts.
