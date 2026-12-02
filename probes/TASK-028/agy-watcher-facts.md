# Watcher and automatic-checkpoint passive facts

Latest actual run46897742951 remains FAILED2/2. Readonly assessment is in
agy-watch-checkpoint-assessment.md and agy-watch-checkpoint-source-facts.json.
This checkpoint addresses missing evidence, not the underlying native failures.
Manager authorized existing-log parsing and existing computed facts; no on_stop
phase timing is added. TASK-028 stays WORK; TASK-016 stays held.

The existing bounded watcher.log read now counts recognized fixed CLI error
prefixes separately from generic diagnostics. w_diag_lines replaces misleading
watcher_errors with identical counting; w_cli_errors counts only recognized
prefixes, w_cli_code is the last recognized code (0 means none recognized, not
successful execution). Codes1..11: delivery_uncertain, owner_changed, unsupported,
session_unavailable, operation_failed, uncertain_owner, lock_timeout,
invalid_worker, worker_start_failed, worker_start_timeout, history_conflict.
Unknown/raw text is never exported. No child exit status was retained, so none
is invented or newly queried.

The pure parser reuses the fixed existing Native/RPC frame schema. w_stage,
w_error, w_started, w_reply, w_budget are existing send fields; w_rpc_phase,
w_http, w_media, w_rpc_error are existing RPC fields. Categories match the
existing command diagnostics. The last valid unverified send is paired with
its preceding valid RPC frame; a subsequent send without an RPC frame clears
that association. A standalone RPC frame is retained if no send frame exists.
Malformed/unknown frames do not become false/zero outcomes. Failed command
parsing uses the same pure parser, without changing execution or exception flow.

Existing caller codes1..6 are unchanged; on_stop is appended as7. Existing final
read_facts supplies pending_stop; existing actor report supplies Core event count;
existing reply_sources supplies idle_reply (the exact verified IDLE_REPLY marker,
not arbitrary idle status). Existing managed_error_counts supplies status_errors
and checkpoint_errors. Missing final-read facts remain unknown. No new history
read, sync, process/hash probe, native request, polling or monotonic call.

Only the public Agy failure-summary copy omits optional None values. Private
controller data retains them. All measured False/0/int/fixed-code values remain.
The common2048-byte cap is unchanged; no new artifact family is introduced.
Product code, workflows, Native/hook timeouts, test timing and all functional
assertions remain unchanged. No retry/fallback/cache or acceptance relaxation.

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
PYTHONPATH=. uv run --locked python ../probes/TASK-028/check_agy_watcher_controls.py
uv run --locked ruff check tests/unit/test_antigravity_acceptance_protocol.py tests/native/antigravity/controller.py tests/native/antigravity/capsule.py
uv run --locked ruff format --check tests/unit/test_antigravity_acceptance_protocol.py tests/native/antigravity/controller.py tests/native/antigravity/capsule.py
```

563 PASS14.91s (agy-watcher-controls.log), Ruff/format3files PASS. Whole controller
AST after reversing these diagnostic additions and the separately tested parser
refactor equals c5f8ef37; whole capsule after reversing public null omission is
identical. Product/workflows/common cap/hooks/protocol/composed timing unchanged.
Retained actual records augmented with maximal closed codes and999 counters fit
at2007bytes; every non-null measured scalar preserved, private observations intact.
Source/bound controls: check_agy_watcher_controls.py, agy-watcher-source-controls.json.
The initial focused82 tests passed but default whole-project coverage failed8%:
that invocation was incorrectly scoped for the global85% gate. The final focused
command above explicitly disables default coverage options; no full-coverage
claim is made. A first source-control invocation lacked PYTHONPATH; corrected
reproduction above passes. No Native client was executed.

Original reviewer assesses this source checkpoint before manager coordinates any
new actual validation. All previous failed runs remain unmodified.
