---
id: TASK-061
title: Remove repeated whole-binary reads from Claude metadata observation
priority: 1
points: 5
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-003#R5", "git-harness/FEATURE-003#R6", "git-harness/FEATURE-008#R1"]
depends_on: []
---

# Objective

Verify actual Claude executable/process identity without repeatedly reading the full native binary during metadata polling and message delivery.

## Scope

Reviewer/2 audit item 2 identifies two full executable hashes per observe(). The checksum is used in the internal before/after process tuple comparison, although the named Observation field has no obvious explicit consumer. Audit implicit equality, serialization and all callers before replacing it. Reuse OS file/process identity and stable observations where sufficient; retain entry association, PID/birth, profile, SID and existing uncertainty handling. Do not cache stale ownership, add compatibility pins or claim this explains the owner's failure.

## Acceptance criteria
- [x] Record all consumers of the observation checksum, including tuple equality and serialization, and the replacement identity argument.
- [x] Observation avoids whole-binary content reads while preserving actual executable association and before/after stability; replacements or changed process evidence remain unknown.
- [x] Meaningful isolated regressions cover stable observation and executable/process changes with deterministic assertions, without a speed threshold.
- [x] Existing affected metadata, registration and delivery tests pass; reviewer independently verifies preserved contract. Report any requirement conflict before changing identity semantics.

## Execution

2026-12-18 manager verified whole-file hashing and internal process equality. Performance cost is established structurally; contribution to the owner's startup failure or latency is unproven.

## Review request

Reviewer/2 reviews exact changed code and regressions independently. No duplicate native benchmark or broad matrix is required without an identified coverage gap.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 4-file packet `2f53f1992c89316e9a7d9c2cf50a56f34f165ee714b07e2f16562289ece7972b` under approved `CHANGE-017` (`FEATURE-003#R5/R6`, `FEATURE-008#R1`). Evidence: [reviewer-2/verification.json](../../../probes/TASK-061-claude-executable-observation/reviewer-2/verification.json), [CHECKSUM-AUDIT.md](../../../probes/TASK-061-claude-executable-observation/CHECKSUM-AUDIT.md).

**Integrity & scope checks (PASS):**
- 4/4 live files match `source-hashes.json`, `frozen-source4/`, and `baseline-source + source.patch`; 20/20 evidence files match `evidence-hashes.json` and recomputed `packet_sha256`.
- Scoped strictly to `works/src/git_harness/harnesses/claude/metadata.py` + 3 owning unit tests (`test_claude_metadata.py`, `test_claude_darwin_metadata.py`, `test_claude_executable_identity.py`). `TASK-060`'s 10 accepted files and root `LICENSE` remain unchanged (concurrent `TASK-062` edits in `antigravity/foreground.py` are outside `TASK-061`'s 4-file packet).

**Consumer audit & AC1–AC4 verification (PASS):**
- Independently verified all consumers across `works/src/` and `works/tests/`: `_process` slot 2 (Linux + Darwin), `observe` before/after tuple equality, `Observation.executable_identity` dataclass equality, `observation.capture_visible`, `import_activity._writers` Darwin full-tuple witness, `channel_binding.capture`/`current`/`ending` (slot 3 cwd unchanged), `managed`, `supervisor`, and `channel`. Zero persisted/serialized consumers; zero remaining `executable_sha256` references outside the negative regression check.
- Confirmed `hashlib.sha256` and `.open("rb")` binary reads are completely removed from `metadata.py`, replaced by fresh OS stat identity `(st_dev, st_ino, st_size, st_mtime_ns, st_ctime_ns)` while retaining `_entry()` argv/executable binding, PID/birth/domain, SID/cwd/profile, and before/after stability checks without caching, build pins, or speed thresholds.
- Independent replays: 9 affected Claude unit suites (`test_claude_executable_identity`, `test_claude_metadata`, `test_claude_darwin_metadata`, `test_claude_optional_start`, `test_claude_observation`, `test_claude_channel`, `test_claude_managed`, `test_claude_supervisor`, `test_claude_import_activity`) **315 PASS** (`metadata.py` 92% combined: 170/180 stmts, 50/58 branches; 100% on changed lines); 4-file `ruff check` and `ruff format --check` **PASS**.
- Developer receipts verified on disk: `baseline-no-binary-read.xml` (2F/2), `metadata-corrected.xml` (134P), `portable.xml` (6,050P), `coverage.json` (91.0936% >= 85%).
- Boundaries: zero native client calls, zero owner configuration changes, zero reviewer product edits; no live-native or owner-failure-cause claim.

**Verdict: ACCEPT** — transitioning `TASK-061` to `tasks/done/developer/TASK-061-claude-executable-observation.md` for `manager/1` closure.

## Decisions

Queued after TASK-059 runtime experiment and TASK-060. Do not change frozen research runtime. No new dependency, framework, cache service, host harness call or paid inference. If OS observations cannot preserve required identity, report the precise limitation rather than weakening checks.


2026-12-18 reviewer/2 confirmed independent review availability after TASK-059 and submission through the task review queue. No reviewer product edits; queued tasks remain inactive.
Reviewer explicitly acknowledged that the checksum participates in before/after process tuple equality; review must cover all consumers and preserve stable executable/process identity.


### Owner-approved activation reconciliation — 2026-12-18

Owner approved exact CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. The previous queue hold pending scope approval is lifted. Points, worker/reviewer and historical audit/review records remain unchanged. Approved replacement contracts govern this task; old preservation instructions do not reinstate mechanisms explicitly removed by017. Frozen TASK-059 evidence remains immutable, while authorized future working-source changes are outside its qualification.

Approved FEATURE-003 R5/R6 and FEATURE-008 R1 now define the simple local identity contract. Audit checksum consumers and preserve actual PID/create_time/boot, selected session/cwd/entry association and ordinary changed-process errors. Historical checksum tuple equality or adversarial binary/file attestation is not itself a requirement to preserve. No native benchmark or owner-failure claim is required. Remove redundant whole-file reads with focused functional regression proof; broader local-state/enrollment replacement belongs to TASK-066.


2026-12-18 manager assigned developer/1 as the first eligible implementation task after017approval. No task dependencies; original060 is closed. Continue until ready for original reviewer/2; no other instance task is assigned concurrently.


### Developer/1 execution start — 2026-12-18

Manager assigned after owner approval of CHANGE-017. Audit and implementation limited to metadata executable observation and focused portable/fake regressions; broader local-state/enrollment consolidation remains TASK-066. Baseline source preserved under probes/TASK-061-claude-executable-observation/baseline-source. No Native/owner configuration/dependencies.


### Developer/1 formal review submission — 2026-12-18

Exact four-file packet `2f53f1992c89316e9a7d9c2cf50a56f34f165ee714b07e2f16562289ece7972b` under `probes/TASK-061-claude-executable-observation/`; see CHECKSUM-AUDIT.md, REPORT.md, verification.json, source-hashes.json, source.patch and frozen-source4. Source scope: metadata.py + owning Linux/Darwin tests + new fake-OS regression file.

AC1: all checksum consumers audited, including internal process tuple equality, visible-TUI Observation dataclass equality and Darwin import writer witness. No persisted/serialized/public checksum consumer exists. Replacement argument and trusted-local limitations recorded in audit. AC2: fresh OS device/inode/size/mtime/ctime replaces whole-content hashing; no binary opens, no cache/build pin. Actual argv/executable association, PID/birth/domain, SID/cwd/profile and bounded stability checks retained. Broader local-state/enrollment replacement is deferred to TASK-066. AC3: fake Linux/Darwin no-binary-read stable cases and replacement/in-place file write/birth/cwd/entry changes verified deterministically, without speed thresholds. Preserved baseline fails two no-read tests as expected. AC4 worker verification: focused134 PASS, full existing portable6050 PASS/20 native deselected/81 warnings, coverage91.0936% >=85%; whole-project Ruff PASS/four-file format PASS. Independent reviewer/2 acceptance pending.

Initial test fixture issues and their fixes are recorded in REPORT; retained initial receipt132P/2F, corrected134P, final6050P. TASK-060 exact accepted source10 and original/corrected evidence remain unchanged. Root LICENSE same. No Native/owner configuration/dependencies/release or TASK-066 implementation. No owner-failure or live-client qualification claim.

Request independent reviewer/2 audit of exact source, implicit equality/serialization consumers and functional regressions under approved CHANGE-017003R5/R6 and008R1. Implementation complete, no self-review/closure; submit to global review inbox.


2026-12-18 manager routed exact packet2f53f199 to original reviewer/2 for independent metadata-only review under approved CHANGE-017. Verify implicit equality/writer consumers, no binary-content reads and operation-critical process/session association. Prior packets and broader state/native work remain separate; no duplicate native benchmark.


### Manager closure — 2026-12-18

Accepted exact4-file packet2f53f199 after independent reviewer/2 ACCEPT, checksum-consumer audit and scoped regression evidence. Close TASK-061(5points) as metadata observation simplification only; no native/owner-startup-cause qualification. Original failed evidence, TASK-060 source, license and reviews preserved. TASK-066 dependency061 is now satisfied. Full scope59points:056/060/061/064 closed14points,45remain. Finish current personal062 before claiming other eligible work.
