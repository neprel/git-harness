# TASK-018 hosted portable corrections

Actual baseline: [hosted8a2a findings](../hosted-8a2a/findings.md).
Both original workflows completed FAILURE; all four Docker foundation jobs passed
in both. CI macOS3.11/3.12 jobs were cancelled; no inferred pass for those jobs.
Release build/publish were skipped after portable failures, not verified.

## Narrow corrections

FEATURE-002 R5/FEATURE-004 R4: observed macOS framework argv basename `Python`
was excluded from worker candidate parsing. Accept that exact spelling alongside
existing python/pypy forms. Parsing is only candidate selection; PID/birth/UID,
immutable argv, owner/fingerprint/proof and process-entrypoint guards are unchanged.
New positive module/script and negative unrelated module/code controls: old source
2FAIL/2PASS (framework-before.log), corrected source passes. No generic discovery.

FEATURE-004 R3/R4 fixture corrections: equivalent timezone aliases use controlled
TZPATH files containing the same resolved full TZIF bytes; NY/Panama and local
file/current-offset controls remain. Runtime full-rule hashing is unchanged.
Process fixtures compare recorded argv with actual kernel cmdline, and Actor's
binary with actual process executable, not venv launcher spelling. Activation
worker fixture waits for its own ready marker and captures immutable argv once;
product stop/ownership behavior is unchanged. This removes a fixture race but is
not yet proof of the hosted activation failure's cause or closure.

Two separate macOS bounded timing failures remain causally unexplained. Existing
0.2s forced cleanup/1s assertion and 0.5s cold-read/0.85s assertion are unchanged.
Only failure diagnostics record kill issuance or existing cold-read stages; no
extra retry/wait/budget, relaxed assertion, runtime change or hosted PASS claim.
Fresh local targeted controls2PASS/86deselected1.47s (bounded-controls.log).

## Verification

From works/: locked Ruff check and format299 PASS; owning cohort321PASS13.33s.
Fresh default suite3380PASS102.50s,18Native deselected,0skip,51existing warnings
(full.log). Existing report_ci exits0: 4551/5348=85.09723261032161 true branches;
combined90.52%, unchanged exclusions/floors. portable.json/coverage.json preserve
results. New Agy delivery selection contributes one portable control and one
unexecuted Native node; four new worker parser controls account for other growth.

uv build PASS. verify_package.py reproduces clean temporary distribution check
using only the newly built1.0.0 pair (historical dist files retained). Existing
verifier29checks PASS; all111 runtime files match source, wheel and sdist exactly.
Hashes in package.json; distribution.log and build.log retained. No Native/model
execution, tag, upload, account change or root LICENSE edit. This is local source/
package evidence; original source review and actual hosted rerun remain pending.
