# TASK-028 coherent Claude closed-fact stdout and existing-job selector

Manager approved the [minimum stdout plan](claude-failure-stdout-proposal.md)
and one coherent source submission with the existing Claude job selection.
The earlier exact2ee Native actual stays3FAIL231.33s with lost artifact after
CreateArtifact ENOTFOUND; its inner cause and selection observations remain
unknown. This source duplicates existing diagnostic transport only. No new
Native run, cause correction, input, context/lifecycle/compatibility claim.

## Minimum optional diagnostic

Only inside the **existing report branch**, after successful report save and
before case-directory cleanup, Darwin Claude adapter/acceptance with nonzero
pytest result calls the optional emitter. It consumes the already parsed
failure_facts list. The original report, counts, pytest result/exception and
cleanup path are unchanged. There is no additional file read, Native query,
process, clock, polling, budget, artifact family, dependency or product change.

The whole input list must satisfy existing11-case bound. Only three known case
IDs are accepted. Identical projected case duplicates collapse; conflicting
same-case facts are unavailable instead of picking a winner. The emitter
projects fixed source error kinds (unknown otherwise), an eight-name closed
fixture source basename set, positive source lines <=1,000,000, subprocess exit
integers -255..255/null, at most four valid source frames and only these existing
observation keys:

- selection_error_at_call:1..4/null;
- selection_reject_predicate:1..7/null;
- selection_error_group:1..4/null;
- selection_missing_file_cause and selection_observed:bool/null;
- wait_call_line:positive bounded integer/null.

Absent/invalid fields are unknown/omitted, never invented zero/false/PASS.
Source basenames outside the closed fixture list are omitted, not raw paths or
arbitrary names. Source locations identify code points, not a Native causal
receipt. No stage text, message, function name, terminal frame, request body,
worker/PID, arbitrary observation member, credential, profile, Native value or
full report/pin dump is emitted. Existing artifact contents are unchanged.

One compact ASCII JSON object `native_failure_facts` is bounded as a **whole**
UTF-8 record to the existing16KiB limit, including separating newlines. Its only
I/O is one os.write to the existing stdout descriptor. Direct descriptor output
avoids creating a new Python output buffer whose later flush could replace the
original failed-process exit after a broken pipe. Projection/encoding/fileno/
write/short-write errors are optional and suppressed. An incomplete output is
not a valid diagnostic record. No emit on success, Linux, other clients/suites,
isolation-only or missing report branch. Missing diagnostics remain unavailable.

The actual Mac outer runner already captures stdout in its regular private
spool and forwards its full fixed-size snapshot; this change does not add a
pipe workaround or enlarge/truncate capture. It does not repair GitHub upload,
retry its service or explain the prior Native failures.

## Coherent existing Mac job

The **entire** Mac Claude job is exactly accepted
`e1d8e444003dad9e889afee82cdf2c03d17b196e`: same free Intel runner, pinned actions,
current installed wheel, provisioned Claude, disposable hosted-only canonical
hosts/TLS prerequisites, existing three mapped cases, report/artifact and job30.
All other workflow fields are exactly accepted b6cdf24e, including Linux110,
callers, permissions and input-free dispatch schema. The candidate CI test
returns to its exact accepted Claude function, with only the already selected
Linux110 expectation; all other test AST stays b6cdf.

Runtime, Native cases/controllers, selection guards, CLI inputs, provider,
protocol, isolation/capture helpers, pins and budgets stay b6cdf exactly.
Claude outer1375 and its three capsule/functional/negative oracles are unchanged.
Reviewed cycle source coexists but is not selected by the Claude job. No cycle
actual until independent Claude acceptance. Accepted Codexc085/Agy902/OC11878/
Pi2567 and all prior qualified failures are preserved, not replayed.

## Ordinary verification

[Source controls](claude-failure-stdout-source-controls.json) remove only the new
os import, pure optional projection function and exact gated emission from the
whole runner AST, then require complete equality to b6cdf. Helper call inventory
permits only bounded scalar/container operations, JSON encode and one existing
stdout descriptor write. Whole Mac job/whole remaining workflow and candidate
function/rest-test AST comparisons pass; runtime/cases/support/provisioning are
byte-unchanged.

The [ordinary before/after control](check_claude_stdout_preservation.py) runs the
actual --inside report/cleanup path, replacing **only pytest** with an ordinary
writer of three existing record_failure/JUnit facts and result1. Native and child
process starts are prohibited during that fake execution. Before runner source
is loaded from our frozen b6cdf Git Python bytes in memory, without a new source
snapshot. Reports are byte-identical before/after, case directories are removed,
and after deliberate loss of the ordinary report transport only the corrected
stdout retains one closed three-case record. Injected private path/PID/arbitrary
counter values are absent. Two after-control JSON observations are byte-identical.
This controlled fake metadata is not a reconstructed real Claude diagnostic.

Unit controls cover private members/invalid sources/unknown types, all field
ranges/nulls,11-case and aggregate bounds, duplicates/conflicts, encoding/write/
short-write/descriptor errors, actual selected/nonselected runner branches,
unchanged report/exit/cleanup, and exact original exception identity/cause after
an ordinary pytest failure. One actual **ordinary Python** child with a closed
stdout pipe exits with the original1 and empty stderr; no Native client is run.
The control warms ordinary dependency imports before forbidding child starts;
its initial import-time `file` probe rejection was retained/corrected in the
counter, not worked around by permitting Native execution.

4262 portable PASS/18 Native deselected/61warnings/90.67% branch-measured
coverage125.79s.161 focused PASS0.79s; Ruff/format5, workflow lint/requirement map
PASS. Initial focused failure was an incomplete ordinary cycle fake manifest's
missing sha256 (corrected fixture metadata only); product behavior was not
changed. Initial Ruff/control construction findings were corrected. Full
verification/log hashes are in `claude-failure-stdout-verification.json`.

Run from works/:

```
uv run --locked python ../probes/TASK-028/check_claude_stdout_preservation.py
uv run --locked python ../probes/TASK-028/check_claude_stdout_source.py
uv run --locked pytest -q -o addopts= tests/unit/test_claude_failure_stdout.py tests/unit/test_ci_release.py
uv run --locked pytest
```

Original reviewer assesses this one coherent exact checkpoint before manager
chooses ONE actual Claude validation. No developer push/dispatch/local Native
command/retry. TASK028 WORK/TASK016 held; root LICENSE and peer changes preserved.
