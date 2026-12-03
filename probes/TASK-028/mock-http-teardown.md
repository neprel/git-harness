# TASK-028 owned mock socket teardown correction — developer/1

Ready for original source review. No hosted failure cause is established and
no new Native run, retry or budget change is implied. Manager authorized only
the existing mock's accepted-socket lifecycle, preserving non-daemon joins,
wire semantics, request quotas and every Native functional/cleanup oracle.

## Concrete ordinary-process counter

The actual Codex RejectProxy class and its three cleanup statements were
executed without a Native client. Its default daemon handler remains alive
on an idle socket, but server close returns; controlled client release then
joins it. This refutes the earlier default-non-daemon proxy hypothesis. No
proxy implementation changes are made.

OfflineProvider explicitly has non-daemon handlers and socket timeout1. A
completely idle client actually times out and its handler ends: that control
does not hang. For a single known accepted client transmitting an incomplete
request line in ordinary chunks less than1 second apart, existing server_close
still waits after1.4 seconds and the non-daemon handler remains alive. A
controlled client shutdown releases it and all known threads join. The socket
timeout bounds each I/O wait, not the aggregate lifetime of this pending I/O.
The independent reviewer reproduced all three observations against the frozen
old source. This is a fixture teardown mechanism, not a claim about either
Codex run's last stage or a broader security requirement.

## Minimum correction

OfflineProvider records only sockets actually accepted by its get_request and
discards them in shutdown_request. A small lock protects that existing
ThreadingMixIn resource ownership. After the owner stops serving, server_close
takes an owned-object snapshot and calls SHUT_RDWR on those sockets, then runs
the original non-daemon join. No global discovery, process signal, quota,
request deadline, new daemon or runtime product mechanism is added. Finished
socket EBADF/ENOTCONN races are harmless; another shutdown error remains a
failure after every owned socket was attempted and the parent close executed.
Tracking is initialized before bind so constructor failure cannot mask the
original error or leak the listener. Repeated successful close remains safe.

The context retains its existing release/shutdown/close/server-thread join5
sequence, with that join also attempted after a close error. A cleanup failure
cannot replace a body TimeoutExpired, RuntimeError or KeyboardInterrupt;
the original object is re-raised with a fixed exception-type-only note.
A cleanup failure without a prior exception still fails. No diagnostic
snapshot or Native/public report schema change is included.

The HTTP Handler's entire AST is unchanged: parser, timeout1, endpoint/body/
credential validation, responses and scripted behavior remain identical. The
provider class restores to its prior AST by removing only tracking fields and
the three lifecycle methods. Product, Native cases, runner, timings, workflow
and actual acceptance criteria remain unchanged from reviewed e1d8e444.

## Verification

From works/:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_offline_provider.py tests/unit/test_offline_provider_cleanup.py
uv run --locked pytest -q
uv run --locked python ../probes/TASK-028/check_mock_http_teardown.py --after
uv run --locked python scripts/lint_workflows.py
```

The before-mode probe requires the frozen pre-fix support files (bb91/e1d8);
its ordinary scalar result is preserved without rewriting it. The current
after-mode probe now returns from partial-line teardown without client release,
with every known non-daemon handler joined. Proxy behavior remains unchanged.
Both before executions and both after executions were byte-identical within
their respective evidence pairs. All controlled clients/threads were released.

Final4117 PASS/18 Native deselected/61warnings/90.67% with branch measurement/
117.90s. Provider-focused44 PASS1.11s; broader runner/isolation/provider scope
219 PASS10.12s. Ruff/format3 PASS; workflow lint PASS. Tests cover idle,
incomplete line/body, pending response, normal existing wire tests, real joins,
repeat close, finished-socket races, unexpected error, constructor failure,
foreign socket untouched and original error identity/privacy. Initial probe
ENOTCONN on an already timed-out idle connection and lint findings were
corrected; no Native conclusion was drawn from them.

[Before](mock-http-teardown-before.json), [after](mock-http-teardown-after.json),
[controls/results](mock-http-teardown-controls.json). Existing upstream license
notice remains unchanged; owner LICENSE and unrelated peer work are preserved.
Original reviewer checks this exact source before any manager-selected actual.
Codex and Claude actuals remain failed in their recorded scopes; TASK-028 is
WORK and TASK-016 is held.
