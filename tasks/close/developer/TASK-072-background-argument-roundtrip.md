---
id: TASK-072
title: Preserve interpreter and application arguments during background startup
priority: 1
points: 2
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-001#R2", "git-harness/FEATURE-001#R6", "git-harness/FEATURE-004#R3", "git-harness/FEATURE-011#R6"]
depends_on: ["TASK-063"]
---

# Objective

Make watcher/timer background startup preserve every supplied interpreter/application value except the consumed application background option.

## Scope

Independent TASK-063 audit d98cbd2e confirms that -bv/-vb clusters survive into child background=True and hit bootstrap refusal, while filtering every exact -b also strips an interpreter's python -b option. Correct only background argument construction and its shared start_background bootstrap guard. Preserve valid equals forms, literal values, verbosity, existing worker lifecycle and native delivery behavior. Source references in probes/TASK-063-remaining-audit-validation/REPORT.md and reviewer-2/verification.json; retained probes establish the original bug without launching workers.

## Acceptance criteria
- [x] Both watcher and timer accept their existing background forms, including -bv/-vb, and spawn a foreground-mode bootstrap child while preserving the intended verbosity.
- [x] Python interpreter options such as -b and the installed/module invocation boundary remain intact; valid --message=-b and --name=--background values are unchanged. The invalid separated --message -b example is not introduced as new syntax.
- [x] The shared bootstrap guard distinguishes the consumed application background option from interpreter options/argument values and does not recursively detach or misreport successful initialization.
- [x] Deterministic argv tests and appropriate isolated fake-worker process coverage prove successful initialization/failure reporting without native harnesses, owner state or paid inference. Relevant existing watcher/timer/process regressions pass.
- [x] Independent reviewer/2 accepts the exact implementation and source/evidence; no new CLI option, dependency, parser framework, timeout or retry policy.

## Execution

2026-12-18 manager allocated this two-point correction after independent TASK-063 acceptance. Existing approved public CLI/worker requirements authorize the fix; it introduces no new feature or specification obligation. Queued, not claimed.

## Review request

Reviewer/2 verifies original counterexamples and corrected application/interpreter boundary, literal-value preservation and bootstrap/worker outcomes. Do not implement or duplicate native verification.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 7-file packet `715f81629978d5f2e22780f926e0099447e785608c6fa8731a4d9babc08adfba`. Evidence: [reviewer-2/verification.json](../../../probes/TASK-072-background-argument-roundtrip/reviewer-2/verification.json).

**Integrity & scope checks (PASS):**
- 7/7 live files match `source-hashes.json`, `frozen-source7/`, and `baseline-source + source.patch`; 27/27 evidence files match `evidence-hashes.json` and recomputed `packet_sha256`.
- Scoped strictly to `cli.py`, `processes.py`, `commands/timer.py`, `commands/watcher.py` + 3 test files (`test_background_arguments.py`, `test_watcher_command.py`, `test_timer.py`). `TASK-060`/`061`/`062` accepted files and root `LICENSE` remain untouched; `TASK-066` source remains held.

**Design & AC1–AC5 verification (PASS):**
- `cli.main()` captures exact parsed `args.application_arguments`; `processes.foreground_arguments()` validates the exact tail of `sys.orig_argv` (refusing mismatches without guessing), preserves the entire interpreter/script/module prefix byte-for-byte, and removes only `--background`, `-b`, and `b` from valid `{"b","v","q"}` short clusters while preserving verbosity/quiet and equals-form values. Verified `allow_abbrev=False` on root and subparsers rejects `--back` and keeps separated `--message -b` invalid. `start_background` allows interpreter `-b` / literal values while parsed worker commands still reject `worker_bootstrap + background` (exit 2) before any recursive detach.
- Independent replays: 6 unit/integration suites (`test_background_arguments`, `test_watcher_command`, `test_timer_command`, `test_timer`, `test_worker_lifecycle`, `test_cli`) **224 PASS** (`cli.py` 100%, `timer.py` 100%, `foreground_arguments()` 100% statements/branches); independent edge probes (`--back` exit 2, `-bb`, `-vbb`, `--name=-bv`, `--message=-qb`, `-I -B -b -m git_harness`, console-script prefix) **PASS**; 7-file `ruff check` and `ruff format --check` **PASS**.
- Developer receipts verified on disk: `baseline.xml` (28F/8P), `targeted.xml` (60P including 4 real disposable fake-worker launches + recursive bootstrap refusal), `portable.xml` (6,107P), `coverage.json` (91.18% >= 85%).
- Boundaries: zero native client calls, zero owner configuration changes, zero reviewer product edits, no new dependencies/options/parser frameworks.

**Verdict: ACCEPT** — transitioning `TASK-072` to `tasks/done/developer/TASK-072-background-argument-roundtrip.md` for `manager/1` closure.

## Decisions

Adds2points to the initial59point release estimate (now61), within the original uncertainty range; all earlier task estimates/history remain unchanged. Coordinate processes.py changes with TASK-066's current state/helper inventory before editing or claiming another personal task. Only063 is a technical dependency; do not invent a false066 dependency merely for sequencing. Preserve original evidence. Use existing uv/pytest and fake endpoints; no owner/native clients, secrets, dependencies or workflow changes.


2026-12-18 manager assigns developer/1 after agreed read-only066 checkpoint. TASK-063 is closed, so072 is eligible. Implement only background argv/bootstrap correctness with existing tooling and tests; preserve066 inventory and previously accepted sources/evidence. Submit to global review inbox for original reviewer/2.


### Developer/1 formal review submission — 2026-12-18

Exact seven-file packet `715f81629978d5f2e22780f926e0099447e785608c6fa8731a4d9babc08adfba` under probes/TASK-072-background-argument-roundtrip; REPORT.md, verification.json, source-hashes.json, frozen-source7 and source.patch identify tested revision. Four runtime files: CLI captures actual parsed application suffix; processes.foreground_arguments transforms only that exact suffix; timer/watcher use it; shared start_background no longer rejects interpreter-b globally. No new parser framework or flags. Existing bootstrap+background command guard remains before recursive detachment.

AC1–3 worker evidence:36 both-command unit boundary cases preserve Python/script/moduleprefix (-b/-bb/-W operand), equalsmessage/name and verbosity/quiet; clusters become foreground application flags; unknown suffix fails without guessing. Invalid separateddashmessage remains invalid. Four actual disposable fake-worker successes cover watcher/timer -bv/-vb with Python-b, one live initialized PID/record per launch and clean stop; deliberate unconsumed cluster+bootstrap fails exit2/no worker. Existing startup readiness still verifies actual worker; no false success.

AC4:60targeted PASS; existing full portable6107 PASS/20native deselected/81warnings/143.93s; coverage91.18% >=85%; whole-projectRuff PASS andsevenfileformat PASS. Preserved baseline replay28F/8P reproduces the exact defects without working-source mutation. Baseline integrationtest_timer bytes read from d878d73e and verified unchanged prefix; unchanged extra baseline tests are informative only, source.patch covers onlysevenfiles.

AC5 independent originalreviewer2 decision pending. Accepted060/061/062source, frozen063evidence,066inventory/baseline and rootLICENSE preserved. No066implementation, Native/ownerconfig/dependencies/timeout/retry/release changes. Submitglobalreview; worker does not self-review/close. Keep this exact processes.py stable duringreview before066 overlapping edits.


2026-12-18 manager routed exact715f8162 to original reviewer/2 for independent argv/bootstrap review. TASK-066 stays at a source-read-only checkpoint while processes.py is reviewed; no simultaneous changes to submitted files. Verify actual interpreter/application boundary, literal/cluster behavior, no recursive detach and original worker startup/error semantics under existing public contracts.


### Manager closure — 2026-12-18

Close TASK-072 after independent reviewer/2 ACCEPT715f8162 of exact7-file argv/bootstrap correction. Public literal/interpreter/cluster behavior and fake-worker initialization verified; no native or owner qualification claimed. Original failures, prior accepted sources and license preserved. Points2 unchanged. Release61total now21closed/40remaining. TASK-066 may resume from its agreed read-only checkpoint; TASK-070 dependency072 is satisfied.
