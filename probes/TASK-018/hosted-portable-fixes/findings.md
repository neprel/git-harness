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

## Independent component verdict — reviewer/1

Qualified source/package component ACCEPTED at exact
`6fbcc14f27d9c60f9f4d6c85230b0715deb5e639`. Whole TASK-018 remains open.
Reviewed exact archive `/tmp/task018-review-hosted-6fbcc14f/works`, the hosted
failure excerpts/final statuses, and FEATURE-002 R5/FEATURE-004 R3-R4.

The only runtime change admits the actually observed framework interpreter
basename `Python` in existing worker entrypoint parsing. Module/script/marked
hook checks, PID/birth/UID/current argv, immutable proof, orphan classification
and immediate pre-signal rechecks remain unchanged. Independent in-memory old
parser control reproduces two positive failures with two refusals retained;
corrected parser passes all four ([result](review-framework.log)). No installed
product source was patched for this comparison and no Native client was run.

Actual kernel cmdline/executable fixtures test the recorded process rather than
venv launcher spelling. Ready-marker/stable-argv fixture removes the observable
launcher race without claiming it caused the original activation failure.
Controlled TZPATH aliases contain identical full TZIF bytes; different NY/Panama
rules and local-file identity remain asserted. Runtime TZIF hashing is unchanged.
Forced cleanup and locked cold-read assertions/budgets are unchanged; wrappers
only record diagnostics. Both hosted timing causes and hosted closure remain
unproved. No retries, additional waits, reduced coverage floor or skip introduced.

Independent locked full suite:3380 PASS in107.34s,18 Native deselected,
51 existing warnings, zero failures/errors/skips ([log](review-full.log)).
Unchanged report_ci exits0 ([report](review-report.json)); true branches4551/5348
=85.09723261032161%, combined90.52% separately. Per-file branch sums agree with
[totals](review-coverage-totals.json); denominator/excluded47 unchanged.
Ruff check/format all299 files PASS. uv build and clean archive distribution
verifier29 checks PASS. All111 runtime files are byte-identical across exact
source/wheel/sdist; independently rebuilt hashes match submission
([artifact proof](review-package.json)).

Reproduction from isolated works/: `uv run --locked pytest
--junitxml=/tmp/task018-review-hosted.xml
--cov-report=json:/tmp/task018-review-hosted-coverage.json`, then existing
`scripts/report_ci.py` with that JUnit/JSON; `uv build` and
`uv run --locked python scripts/verify_distribution.py` with only the new pair.
No source blocker for the corrected ordinary hosted push. This verdict is local
macOS source/package evidence, not hosted matrix, adapter Native or whole-task
acceptance. Baseline workflows remain FAILURE, cancelled jobs remain cancelled,
and build/publish skips remain unverified. No Native/model/push/publication/tag/
account action or owner LICENSE/AGENTS edit; prior findings preserved.
