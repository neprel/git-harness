# Typed native absence implementation source assessment

Reviewer: reviewer/1. Exact product
`bf3a47ffef8610d08e110ac057d41792546bd47d`.
Result: scoped source component verified; no correction requested. Native
MissingHistory/owned restore compatibility remains pending, TASK013 incomplete.

The adapter-private SessionAbsent is recognized only for404 GET session/export
paths with exact observed keys/tag/request SID/message; malformed SID is refused.
Later exact path equality prevents the preliminary prefix test from accepting
nested/unrelated paths. Non200 errors outside this route are generic APIError;
normal error handling preserves size/encoding/strict JSON/total socket deadline.
No generic404, health/activity-route or POST body becomes an absence attestation.
Export adds post-health PID/version before propagating SessionAbsent. Reader
checks requested SID matches, then existing backend liveness/origin/remaining
budget before returning existing MissingHistory. Prefix validation is correctly
not claimed when the whole native row is absent. No common field/interface,
service startup, token/owner repair or missing-service inference is introduced.

Client.busy suppresses only the exact SessionAbsent from _session, then always
reads independent active map and post-health. Running drain can still win when
row is absent. Generic get/map failures remain unknown. Witness code is unchanged,
so live/unknown view, CURRENT/revoked/dead, v1-dead/no-origin, memory exact instance
and selected-binding precedence remain. Queue treats absent get as uncertain
and never POSTs. One-write/unknown-import handling remains separate.

Independent exact-archive macOS Python3.13 verification:177 API/witness/origin/
writer/CLI-materialization tests pass in4.93s plus35 new absence tests in0.77s
(212 total distinct focused tests). Tests use real local HTTP/codec and verify
health count/read-only requests, wrong tag/SID/message/extra/wrapper/status,
duplicate keys/UTF8/large/drip bodies, health/OS/origin/deadline changes, busy map
including absent row, live/unknown/revoked/dead/v1-dead rules, no delivery POST,
and common canonical restore/fresh identity/reuse without duplicate import.
Four changed files pass Ruff/check-format. Commands from snapshot works/:

```
uv run --locked --python 3.13 pytest tests/unit/test_opencode_api.py tests/unit/test_opencode_witness.py tests/unit/test_opencode_origin.py tests/unit/test_opencode_write.py tests/integration/test_opencode_materialization.py --no-cov -q
uv run --locked --python 3.13 pytest tests/unit/test_opencode_missing.py --no-cov -q
```

No full/Linux/build/native reviewer campaign. Executor full exactbf3 checks were
still running when source assessment began and are not accepted by this note.
Pinned actual DTO observation remains separately source/wire-assessed at9fadb7c;
actual owned native deletion/ordinary fresh-SID restore and receiving Core run
needs the separately prepared/preflighted bounded oracle. Do not repeat origin/
restart/memory/publicwriter campaigns or infer missing-backend startup. No native
support/fullTASK013/018/macOS/routes acceptance, task move, spec sync/archive.
All reviewer checks ended/nativeclear; no product/spec edits, owner AGENTS.md/
LICENSE and peer work preserved.
