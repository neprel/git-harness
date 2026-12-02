# Possible-admission and checkpoint observations

Manager authorizes passive facts only after failed46879365747. No claim of a
behavioral repair or acceptance. Every2/5/45/60/configured-hook bound is retained.

## Native outcomes and RPC

ConfiguredSend/HTTP tuple interfaces, started/confirmed classification and all
requests/guards remain unchanged. Fixed stderr categories now cover an unverified
outcome before or after SEND starts; success remains silent, diagnostic I/O failure
cannot replace outcome. There is no retry/fallback or new native call.

Private prefix is now `git-harness: Antigravity native send:`. Existing stage0..10
and error codes remain as documented in agy-delegate-port.md; stage11 means
post-SEND selected-model recheck,12 post-SEND owner recheck. send_started is the
existing transport-started bit; it is not acceptance. send_reply_kind is0 not
observed,1 None/unverified,2 empty bytes,3 nonempty bytes. None does NOT mean no
HTTP response was received: existing _unary validation/time-budget failures also
return None. send_budget_expired remains a passive existing-budget snapshot.

An unverified _unary outcome records only four scalars under private prefix
`git-harness: Antigravity RPC:`: rpc_phase1 model catalog/2 SEND; rpc_status actual
already-read numeric HTTP status (0 not obtained); rpc_content_type0 not read,
1 application/proto,2 another media type,3 absent; rpc_error0 an existing explicit
refusal,1 caught OS/HTTP error,2 caught GitHarnessError,3 caught ValueError.
The original short-circuit reads/calls remain exact: status !=200 leaves type
category0, rather than reading another header. No raw header/body/address/model/
credential/exception message is exported. Diagnostic parsing accepts only the
closed schema/ranges. HTTP status/type observation adds no response read/request.

## Existing case observations

- Both cases share the existing provider main/aux/write/error/refusal counts and
  deadline/native-exit facts. Existing cleanup begins with release_first.set;
  counts are sampled after that release, as before, while provider threads may
  advance. These counts are not an atomic request/response ordering proof.
- setup_ms starts at the SAME time.monotonic call that formerly initialized the
 45s deadline and ends after the primary Actor constructor. active_ms covers the
  rest of the case until entering finally, before cleanup; null if setup failed.
  The deadline still uses the same initial timestamp plus45, not a reset.
- Each EXISTING Actor.replied history read increments history_read_calls once.
  history_read_result0 no returned result yet,1 caught HistoryConflict,2 returned
  history events,3 a returned value not yet verified as expected history before
  unchanged assertions. Existing
  history_read_events is the returned event count or null, not a new read. A
  result-kind0 with nonzero calls does not prove no attempted read. No transcript
  or reply content is exported; matching-reply criteria remain unchanged.

## Verification

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_native.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
uv run --locked python ../probes/TASK-028/check_agy_unconfirmed_controls.py
```

Final273PASS10.06s/four-file Ruff+format PASS. Final safe log is
agy-unconfirmed-final-controls.log; earlier272PASS8.05s remains in
agy-unconfirmed-controls.log. During test editing, two cases first failed solely
because an added RPC assertion preceded its output assignment; moved the assertion
without a product repair (268pass/2fail9.81s). All actual hosted failures remain
unchanged. No new local native client/hosted dispatch was executed.

Controls cover unknown/empty/nonempty replies, post-model/owner/budget failures
with preserved uncertain result and exactly two existing requests, diagnostic I/O
failure before/after start, silent success, actual private HTTP302/wrong/absent
media-type/slow-header/body cases and no private media/credential export. Both
fake-Actor case paths show deterministic setup3000ms/active2000ms and the SAME
provider counters; early config failure retains setup with active=null. Existing
read conflict and successful empty history count exactly one read per call.

Whole native.py AST matches baselinef4218e03 after reversing passive additions,
including the RPC header assignment expressions; whole Actor matches after
removing only read counters. Existing main assertions/if/while/functional calls,
subprocess argv/options/5s, original45s deadline origin, provider/outer capsule and
workflow/report-limit bytes remain. Registration port stays unchanged after its
already-reviewed Mac-only branch. Reproduce/source controls are linked above and
agy-unconfirmed-source-controls.json. Augmenting every retained actual failure
record with new categories/callback/history/phase fields yields at most1881bytes
under unchanged2048 limit (agy-unconfirmed-export-controls.json).

This source adds no delivery authority and no guessed timeout fix. Original
reviewer consultation precedes manager's ONE bounded two-case hosted diagnostic.
TASK028WORK/all-five+shared-cycle pending/TASK016HELD. No source push/dispatch,
local native harness, paid inference or release by developer.
