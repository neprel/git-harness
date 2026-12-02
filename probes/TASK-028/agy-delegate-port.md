# Darwin status delegation and existing-operation failure facts

Manager-authorized correction after diagnostic46874694907. The known memfd
omission is closed at source; no hosted cause or native acceptance is claimed.

## Product change

Darwin registration.delegate uses stdlib TemporaryFile in the existing private
TMPDIR, writes/rewinds the exact input and dup2s its descriptor onto stdin, then
closes the original before the unchanged /bin/sh exec/environment. Linux retains
the exact memfd block. Empty-command behavior and native callback deadlines stay
unchanged. The old test-only Darwin memfd injection was removed. The actual
Python subprocess test now confirms exec-PID, inherited sentinel environment,
exact binary stdin/output and no file left in dedicated0700 TMPDIR. These are
local Darwin Python/shell facts, not execution of a harness or hosted Intel proof.

## Private pre-send categories

No public flag/common interface/new dependency or request. Existing
ConfiguredSend(started/confirmed) outcomes remain exact. On an unverified outcome
before SEND starts, stderr receives only three fixed scalars under the existing
private diagnostic path. Failure to write the diagnostic cannot replace outcome.
Nothing is printed after possible admission or on success.

- send_stage:0 validation;1 selected_model;2 process/owner;3 environment/credential;
 4 owned address;5 current listener set;6 model catalog request/result;7 catalog
 configuration;8 selected-model recheck;9 owner recheck;10 payload/SEND attempt.
- send_error:0 no exception caught at this level;1 OSError,2 ValueError,3 TypeError,
 4 KeyError,5 UnicodeError,6 AccessDenied,7 NoSuchProcess,8 GitHarnessError,
 9 HistoryConflict,10 TimeoutError,11 FileNotFoundError,12 PermissionError,
 13 ProcessLookupError;99 another caught exception class.
- send_budget_expired: snapshot of the existing Budget deadline at refusal.
 It does not prove which earlier step consumed time. Internal _unary refusals
 remain classified at stage6/10 without inventing a caught error.

The controller parses only the exact three-key frame with bounded integer codes
and bool, then the final existing public delivery reason line. Raw buffers,
exception messages, model IDs, credentials and addresses are never exported.

## Existing callback observations

Summarize only status_callback_facts already read from status.stderr. Count total
and failed callbacks; select the last failed callback if any, otherwise the last
callback. This is cached evidence, not a fresh observation or current-state proof.
Export fixed numeric stage/error/site codes, existing source line and deadline
boolean. Unknown symbols become0/99, not raw strings.

callback_stage1..6 is payload/observe/context/register/capture/after_status.
callback_error uses the same exception code list above (0 none,99 unknown).
callback_site1..16 is observe/native_parent/context/current/remaining/register/
capture/after_status/_json/_same/selected_model/require_current/file_digest/
read_registration/publish/validate;0 unknown. callback_site_line is existing
source line or null. No extra native call, status probe or OS lookup is added.

## Verification

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
uv run --locked python ../probes/TASK-028/check_agy_delegate_controls.py
```

Final267PASS8.71s; six-file Ruff/format PASS. Logs retain prior development control
results and the corrected exact-source run. New controls cover credential/address/
catalog/selection/owner/budget failure stages, no-retry after possible admission,
silent successful send, diagnostic-write failure, private-buffer filtering and
known callback site/class/deadline summaries. Existing functional assertions and
request counters are unchanged.

Whole native.py AST equals baselinef4218e03 after reversing passive additions;
whole registration.py AST equals it after removing only the Darwin branch/import
and restoring its docstring. Existing controller main assertions/if/while and
functional call arguments match. Workflow diff empty. Source controls saved in
agy-delegate-source-controls.json. Existing delivery failure record with the new
scalar fields serializes1616bytes under unchanged2048 limit; export controls in
agy-delegate-export-controls.json.

All2s/5s/45s/60s/configured hook bounds, hash/owner guards, request counts and
delivery status/uncertainty rules remain. No local native client, hosted dispatch,
push or release by developer. Return exact source to original reviewer before
manager's one bounded hosted two-case run. TASK028work/TASK016held; all earlier
actual failures and unresolved registration/model cause chains remain failed.
