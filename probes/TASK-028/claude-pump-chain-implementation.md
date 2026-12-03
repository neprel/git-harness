# MESSAGE PTY service and existing traceback callers — source submission

Developer/1, TASK-028. Manager authorized a minimal positive-MESSAGE test
correction after the ordinary counter, without another proposal gate, plus
pinned menu analysis and bounded existing owned traceback retention. Original
reviewer actual verdict0a3bbbec remains NOT ACCEPTED:47201818103 had3 failures
in217.18s. No retry of that message or new Native run is selected.

## Concrete ordinary counter and test correction

`Scenario.cli` synchronously waited in `_message_command` and did not call its
attached `View.pump` while MESSAGE ran. The accepted Pi fixture already avoids
this output-liveness defect with one worker for the existing callback and PTY
service on the main thread.

[Counter script](check_claude_message_pty.py), reproduced from works with
`uv run --locked python ../probes/TASK-028/check_claude_message_pty.py`, uses
actual Claude View/Renderer and actual `_message_command`, an ordinary Python
PTY actor and requester. Actor writes262144 bytes before answering a private
Unix request. Requester bound0.6s/callback bound2s/arguments/root capture are
identical. [Results](claude-message-pty.json):

| Callback service | CLI exit | Actor exit | Result |
|---|---:|---:|---|
| Original no pump | 5 | 1 | Actor blocked in PTY output until requester timed out, then BrokenPipe |
| Exact accepted Pi pump AST | 0 | 0 | Output drained, same request completed |
| Corrected Claude pump | 0 | 0 | Same successful outcome; worker joined |

All three actors reaped, actual View closed without forced cleanup; output-only
renderer and disposable namespaces removed. No Native/paid inference or owner
service/config used. The first script attempt missed the tests import path and
exited before creating a fixture; corrected. A readiness marker after listen
removes a synthetic bind/listen race. This proves the fixture liveness defect
and a mechanism, not that hosted Claude produced this output volume or that
this caused its safe(message) refusal.

Only positive MESSAGE wraps its existing `_message_command` callback. One
worker invokes it once; main thread calls the same existing View.pump. No view
uses the original direct callback; inactive view waits on Event at the existing
20ms cadence. Join before return or failure; callback exception identity wins
over pump error as in Pi, otherwise pump error is retained. No thread survives.
Existing View terminal response/output limits apply. No extra message, key,
parser/probe predicate, acceptance oracle or retry is introduced. Callback
arguments/stdin/env/cwd/root/process group/private stdout-stderr capture and
original timeout/kill/reap semantics are unchanged. All other CLI branches,
negative expectations, case/product deadlines and holds are unchanged.

## Pinned menu result: no guessed label correction

[Pinned source/renderer evidence](claude-consent-source.json), reproduced with
`uv run --locked python ../probes/TASK-028/check_claude_consent_source.py`.
Data-only pinned MachO SHAa6066492 verified, never executed; bounded known JS
source offsets/hashes/facts retained, no upstream source snapshot.

All three labels match the existing parser byte-for-byte at218033521/563/641;
generated menu defaultFocusValue is no. Classic Select uses U+276F pointer
and a one-column gap; alternate GY renderer uses number selection. Which branch
was active on the hosted failing frame is not proven. Ordinary actual Renderer
preserves all three exact labels and selected index2 even with UTF8 pointer
bytes split between feed calls, with zero input calls. This does not establish
the hosted missing-label cause or authorize another selection strategy.
Consent parser, input predicates/actions and filtered capture remain unchanged.
The historical filtered region cannot reconstruct unknown third/selected text.

## Existing owned traceback caller retention

Actual472018 code1/file1/line120 identifies Budget.remaining expiry but loses
its caller. Preserve the already traversed owned frame chain in the existing
optional stderr tag as `frames`: null or at most64 `[file_enum,line]` pairs,
file1..12/line1..1000000, outer-to-inner. Same traceback walk64, original deepest
site, no exception formatting, cause traversal, linecache, source/process/file/
clock query, new stage enum or time allowance. Truncated/invalid chain is null.
Failure warning/result/stdout/MCP wire/startup/retry/cleanup stay unchanged.

Tag validator accepts the previous eight fields or those fields plus frames;
unknown/duplicate keys, noninteger/bool/private/malformed/oversize chains refuse.
Single tag bound grows256B to2048B only to hold the existing bounded chain;
one-MiB known-file snapshot/four I/O sites/no directory walk remain unchanged.
Chain is retained within the existing safe helper line, not a new report field.
The same pure validator protects both artifact and stdout;33 numeric/34 boolean/
seven text fields,3 cases/4 error frames/16KiB report bound remain unchanged.

Two actual serve/capture controlled-error tests reproduce equal old deepest
Budget.remaining site but distinct owned chains `[server,Budget]` and
`[server,capture,Budget]`. All real process/metadata/publication operations are
denied/mocked; ready/Ingress and actual capture code run with ordinary fake
parent facts. Both chains survive the known-file parser and artifact/stdout,
with unchanged failure warning/stop/exit path. This establishes the missing
caller distinction without selecting either as the previous hosted cause.

## Verification

- `uv run --locked pytest`:4602 PASS,18 Native deselected,61 warnings,120.06s,
  90.95% coverage.17 new cases, plus existing error/path/capture/menu/stdio checks.
- Seven focused pump/chain/message-capture/file/detail/text/stdout modules:
  186 PASS1.19s. Callback/thread/error identity and join, inactive/no-view paths,
  real serve/capture failures, unsafe/bounded chain filtering, both public
  boundaries. First focused before final privacy check186 PASS1.22s.
- Ruff check/format seven changed/new product-test Python files PASS. Initial
  six long-line formatting findings corrected before full verification.
- [Five source controls](claude-pump-chain-source.json), reproduced with
  `uv run --locked python ../probes/TASK-028/check_claude_pump_chain_source.py`:
  whole runtime AST restores by reverting only `_failure_details`; whole
  controller restores by removing pump wrapper/import/helper only; helper
  equals accepted Pi AST after explicit single-view/no-kwargs adaptation;
  whole projection restores by reverting closed tag validation/one size bound;
  all other runtime/fixtures/capsules/report emitter/publisher/workflows/specs
  byte-identical accepted84f9346c. No requirements or public interfaces changed.
- Acceptance map complete true/workflow lint exit0.
- Fresh `uv build` into disposable works snapshot, unchanged distribution
  verifier: [111 runtime files exact in BOTH artifacts/29 checks PASS](claude-pump-chain-distribution.json).
  Wheel23f04b22a122dbf9f8beb27482889923c04b4b550e6ce631abecc4be6d6ca97a;
  sdistba2387595484ab97238fdb42697130696f1a57ba4c0e0dfec6c9fea4cd8c515c.
  Historical artifacts preserved. No Native client invocation.

Original reviewer/1 coherent source/counter review precedes any manager-selected
ONE actual. Future fresh collector still compiles only executed nine constants/
three pure helpers+exact emitter; new frames stay inside validated helper lines.
All previous collectors FINALIZED. No guessed hosted cause or actual acceptance;
previous failures/source acceptances/four accepted components preserved.
TASK-028 WORK/TASK-016 held/shared cycle gated; LICENSEfac6/owner/peer intact.
