# Pi private caught-error classification

Source-only checkpoint for manager-authorized TASK-028 diagnostics, based on
`f967a2e9`. No Native invocation, behavior fix, title/SDK acceptance or failure
cause claim. Actual run46963299687 remains one failed initial-idle test; its
operation/type/site remain unknown. Earlier evidence is unchanged.

## Scope and private representation

The helper keeps its exact first stderr line, exit1 and successful stdout JSON.
An optional second stderr line carries six bounded integers:
`git-harness Pi helper diagnostic: operation,kind,site,line,caller,caller_line`.
No exception message, path, PID, credential or native payload is exported.
Classification failure yields six zeros; optional stderr write failure preserves
the original refusal. The original caught exception classes and base code mapping
are unchanged. This is private helper metadata, not a new public CLI interface.

Operation: 0 unknown, 1 prepare, 2 register, 3 finalize. Exception kind is the
first matching class in this ordered table (specific classes precede bases):

| Code | Kind |
| --- | --- |
| 0 | unknown |
| 1 | PermissionError |
| 2 | FileNotFoundError |
| 3 | ProcessLookupError |
| 4 | TimeoutError |
| 5 | psutil.AccessDenied |
| 6 | psutil.NoSuchProcess |
| 7 | psutil.Error |
| 8 | GitHarnessError |
| 9 | ValueError |
| 10 | TypeError |
| 11 | KeyError |
| 12 | OSError |
| 13 | RuntimeError |

Site/caller codes identify fixed git_harness module suffixes, never full paths:
1 harnesses/pi/registration.py; 2 harnesses/pi/native.py;
3 harnesses/pi/read_context.py; 4 harnesses/pi/activity.py;
5 harnesses/pi/storage.py; 6 harnesses/pi/protocol.py;
7 harnesses/pi/history.py; 8 activation.py; 9 session.py;
10 history.py; 11 processes.py; 0 unknown. Source lines are 1..999999 or0 unknown.
Only the already-caught traceback is walked, at most32 frames. The last two known
points supply site/caller; a truncated traceback clears both to unknown. No
linecache, source-file read, process lookup, Native query or clock call is added.

The extension still accepts the anchored legacy single known-code stderr. It also
accepts that same line plus the exact numeric metadata line. Unknown base codes,
malformed metadata and out-of-range values retain `helper_failed`; valid metadata
retains the original base Error.message. Existing startup warning prefix stays
unchanged and optionally appends `[d:operation,kind,site,line,caller,caller_line]`.
Existing helper5000ms timeout, MAX_FRAME, spawn/input/success/refusal/cleanup and
no-retry behavior are retained.

The controller parses the six scalars only from its already-computed private
plain buffer. Unknown0 becomes None. Existing pre-cleanup failed-work snapshot
retains these facts. Warning presence is rendered text, not authenticated cause
or Native consent. No query/read/clock/poll/gate/deadline or report filter changes.

## Verification and reproduction

Run from `works/`:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
node --test ../probes/TASK-028/test_pi_helper_diagnostic.mjs
uv run --locked python ../probes/TASK-028/check_pi_helper_classification.py
uv run --locked ruff check src/git_harness/harnesses/pi/registration.py tests/native/pi/controller.py tests/unit/test_pi_native_suite.py tests/unit/test_pi_registration.py
uv run --locked ruff format --check src/git_harness/harnesses/pi/registration.py tests/native/pi/controller.py tests/unit/test_pi_native_suite.py tests/unit/test_pi_registration.py
```

- [Python log](pi-helper-classification-focused.log): 602PASS9.30s. Controls cover
  exception/operation enums, actual caught frames, bounded/truncated tracebacks,
  no-query traps, classifier/write failure preserving refusal, and actual Python
  PTY existing-buffer valid/malformed/unknown/private-error observations.
- [Node log](pi-helper-classification-js-tests.log): 27PASS/0fail/skip. Actual
  invoke/validator/warning source with controlled child/timers covers legacy
  semantics, malformed/range/private payload fallback, success protocol,
  one spawn/input attempt and unchanged5000ms timeout/kill. This is source control
  execution with fakes, not Native or SDK compatibility proof.
- [Lint log](pi-helper-classification-lint.log): check PASS, format4PASS.
- [Source control](pi-helper-classification-source-controls.json): removing only
  diagnostic additions restores whole Python/controller execution AST and whole
  extension bytes to baseline. All other product/workflow/capsule/runner/entry
  source is unchanged. Reproducer is `check_pi_helper_classification.py`.
- [Private build](pi-helper-classification-build.json): `uv build --out-dir` in a
  fresh private0700 directory; wheel/sdist both changed resources match source
  byte-for-byte. Shared old dist archives untouched; no full distribution-suite
  claim. Build archives/logs0600, no archive or Native client execution.

Initial focused classifier controls caught metadata failure masking the original
refusal; nested fallback was corrected before submission. Final lint caught and
corrected optional-write suppression style. Final results above supersede those
source failures only. No previous Native failure is reclassified or erased.

Original reviewer source assessment precedes any manager-coordinated actual run.
TASK-028 remains WORK; Pi/Codex/Claude and all-five cycle remain pending,
TASK-016 held. Accepted Agy90245489/OC11878ce1 and owner LICENSE are preserved.

## Source return R1: closed optional stderr

Reviewer reproduced a function-level refusal regression in60f44d1d: closing
stderr after the original newline makes optional print raise ValueError while
baseline returns1. Correction44dbfbd9 catches ValueError alongside OSError only
around optional write; original first line remains outside suppression.
No Native cause, query, budget, guard or classification change.

Real stdlib StringIO regression closes after accepting the first newline and
checks return1/exact first line/empty stdout. [Submitted main fails](pi-helper-closed-stderr-baseline.log): actual60f44 main compiled with read_pipe/handle fakes,
expected pytest exit1 verified. [Corrected suite](pi-helper-closed-stderr-regression.log)
47PASS2.02s. Fullfocused602PASS9.30s/Ruff4/source reversal/freshprivateuvbuild
wheel+sdist two resources match. Prior27 JS source controls unchanged/applicable.
Original reviewer re-review before manageractual; no Native/run/retry.
