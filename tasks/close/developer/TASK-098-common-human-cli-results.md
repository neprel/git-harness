---
id: TASK-098
title: Make CLI results short, common and actionable
priority: 1
points: 5
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-022
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003"]
depends_on: ["TASK-096"]
---
# Objective
Make CLI results short, common and actionable under corrected owner-approved CHANGE-022/bc7779e7.

## Scope
Use exact corrected packet after PASS97beeb0c and ownerapproval2026-12-24. Geometry work is discarded, not future scope. Existing Native APIs and shared mechanisms only; no owner state/profile mutation or transcript copies, real credentials/paid inference, new dependency/framework/registry/logger/matrix/branch/PR. No terminal delivery for built-ins and no fake receipt. Product commands run in works/.

## Acceptance criteria
- [x] Default Git Harness human operational output gives the result and supported next action, without routine adapter name, native IDs/proof/API jargon, transport or absolute descriptor path. Keep useful agent labels/worker names/selectors/counts/event paths and requested options.
- [x] Message accepted prints Message sent.; uncertain prints Delivery not confirmed. Check the conversation before retrying. Definite refusal distinguishes busy/offline/missing/unverified connection where supported, without falsely describing UNKNOWN as offline or possible write as failure/success.
- [x] Existing --verbose retains safe exact error code/reason/target/transport details; --quiet suppresses routine success but errors remain stderr. Preserve all status/exit codes, existing check/sync JSON, hook and MCP structured fields. No messageJSON/new option/logger/error catalog, regex rewriting of arbitrary adapter prose or native TUI stream filtering.
- [x] Existing explicit config/sync dry-runs and run --print keep useful selected edits/paths/argv/history plans; required trust/setup/recovery instructions remain actionable, including OpenCode safe manual recovery. Client name may appear only when essential to the requested setup action.
- [x] Antigravity observed active destination profile and unverified observation receive accurate short guidance with bounded safe verbose diagnosis; keep protective import refusal/other sessions. Pi no-admission remains uncertain once-only, no invented receipt/resend.
- [x] Typed result/error/stream/quiet/verbose/JSON/exit/explicit-plan and worker/check/init/sync/config regressions pass on affected surfaces; update concise documentation. No Native replay merely for wording; TASK-100 holds integrated release gates.

## Progress
CORRECTION submitted directly to original reviewer/1: exact `f8edb8389f14b55d9443a4b43bf28a80a9e29403` atop9e5 changes ONLY the two background-output sentences in cli.md and watchers.md. Both now state normal kind/worker-ID/name output and actual PID under --verbose. This resolves reviewer B1 plus the same-boundary watcher sentence found while reading linked guides for099. Literal scoped diff/live-pin parity/diffcheck pass; all runtime/tests/package bytes unchanged and adequate928/70 evidence reused, no new Native/test replay. RootREADME099 draft remains separate/uncommitted and excluded. Previous component record below retains its scope/evidence.

SUBMITTED component source `9e5b1ac93564df6c2fe5c23e7116f18c6f2fb6ab`, forty product/test/doc paths atop accepted097 `34274615`; all live changed bytes match. Small common presentation maps existing delivery statuses/exit classes, with optional human guidance on existing result/error types where the producer knows the action. Exact underlying reason/code/status stays intact; no regex prose rewriting, adapter-name dispatch, error registry, new flag, receipt or dependency.

Default message success/uncertainty uses the exact approved text. Busy/offline/missing/unverified readiness gets truthful short action; possible native write never becomes definite failure or success. CLI errors remain stderr with quiet; verbose retains bounded exact reason/code/target/transport. Check human output retains labels/status/worker names/selectors; JSON remains unchanged. Init/stop/config/sync and timer/watcher summaries omit routine descriptor paths/native IDs/process jargon. Explicit dry-run/print plans, mandatory setup/trust instructions and hook output keep their previous detailed formats. Worker logs remain explicitly selected diagnostic output; routine/verbose operational output no longer dumps message payloads or complete saved worker configurations. Names/IDs/event paths remain useful; PID is verbose/JSON only.

Known-action producer hints preserve missing-registration setup, surviving selected-session finish/interrupt recovery without automatic cancellation, and saved-definition-but-unconfirmed worker startup. AG preflight distinguishes observed active profile from unverified inactivity in bounded diagnostics and common guidance; no import guard or write sequencing changed. Pi uncertainty/once-only send remains unchanged. Machine/hook error formatting and check/sync JSON fields/exit codes are preserved.

Checks: selected twenty-three-module command/worker/lifecycle/AG/output suite928 PASS/55.77s with --no-cov; final scoped machine/hook/stream/message/timer-command70 PASS/0.47s after the last stream adjustment (overlap disclosed; no aggregate count). Ruff lint+format all34 changed Python files PASS; requirements PASS;39 local doc link targets PASS; source diffcheck/live-pin parity PASS. Earlier stale output assertions were corrected. One timer integration wait still awaited literal `send: accepted` after the output became `Message sent.`; exact owned pytest was interrupted after666 passes at that source line, then marker/output expectations were updated and final owning suite passes. Worker cleanup/identity/deadlines were not relaxed to fix presentation tests.

No Native/client/message/API/profile operation or owner-data copy; all controls use existing synthetic adapters/disposable Python workers. Full portable coverage/fresh distributions/privacy/final qualification remains TASK-100. Existing Native fixture human-output parsers and097's obsolete ordinary terminal-send oracle must be reconciled there before actual new-source qualification; prior Native evidence is not claimed for these human strings. Source remains local/no push or publication.

Mind: NORM-001, current task/quality rules and096 guard-versus-ack findings reused. Capture none: scoped presentation and fixture-marker corrections are recorded in Git/task; no new process mechanism.

## Estimation
Initial manager proposal5 preserved; developer proposes5. Cross-command human output requires typed outcome mapping while preserving quiet/verbose streams, exact exit/JSON/MCP behavior, explicit plans and actionable recovery. AG active/unknown diagnosis and Pi once-only uncertainty reuse096 findings; uncertainty is compatibility/output breadth, not a new delivery protocol. Verify affected operational surfaces and stale/unknown reasons with owning Python controls; no Native wording replay. Comparable TASK-093(8) included diagnostic freshness plus interrupt/concurrency/startup product changes; TASK-075(5) combined bounded diagnostic and startup corrections. Release/package work is100, not counted here. Reviewer/1 agrees2026-12-24: Cross-command typed outcomes and stream/quiet/verbose/JSON/exit compatibility justify5;093 had additional interrupt and concurrency scope not included here. Initial manager points and developer proposal retained. This is estimation only; no implementation activation, task move or product acceptance.

## Review request
Direct original-reviewer correction check exact `f8edb8389f14b55d9443a4b43bf28a80a9e29403`, only cli.md/watchers.md PID-output claims. Confirm normal background output versus verbose PID matches unchanged source. Reuse original9e5 full source/owning review and928/70 checks; no runtime/Native/package expansion.100 integration gates remain held; shared index/099 draft preserved.

## Review
ACCEPT after B1 correction — exactf8edb8389f14b55d9443a4b43bf28a80a9e29403. Affected re-review verifies only cli.md/watchers.md background-output sentences changed atop9e5; both now correctly reserve PID for --verbose. Live corrected bytes match pin, runtime/tests are unchanged. B1 and developer’s crossed same-boundary watcher claim are resolved; original source/owning evidence below remains adequate. AC1–6 pass; no blocker/debt. Actual Native/fixture parser alignment, packages/privacy and release qualification remain TASK-100, not accepted here.

Prior finding (resolved):
RETURN — B1 documentation accuracy, exact9e5b1ac93564df6c2fe5c23e7116f18c6f2fb6ab. works/docs/cli.md:424 still promises PID in normal background stdout, but the changed TimerCommand/WatcherCommand emit PID only under --verbose. This contradicts the actual new default presentation and AC6’s updated-documentation requirement. Minimum correction: qualify PID as verbose-only in this existing sentence. No runtime change or new test/Native proof is needed; re-review only the affected claim.

Remaining source inspection passes: short typed outcomes preserve status/exit meaning, quiet errors/stderr and verbose details; explicit plans and hook/check/sync machine branches remain intact. Producer hints keep AG active-versus-unverified and selected-session manual recovery; Pi once-only uncertainty is unchanged. Existing928 and70 scoped checks are adequate for unchanged behavior; final Native parser/097 fixture alignment and release gates remain100. No new framework or acknowledgement introduced.

Mind: NORM-001 and096 result-versus-admission findings reused; no duplicate capture.

## Decisions
Owner approved revised022 on2026-12-24 after explicitly rejecting geometry/native-terminal emulation. All five built-ins native-only/Claude Channels, future unsupported/noSEND adapter only may use shared guarded tmux paste then separate Enter. Prior geometry packet is superseded;1.0.8 immutable.

## Closure
Manager closed successful component on2026-12-24 after independent ACCEPTe030287a of correctedf8edb838 atop9e5b1ac9. All six criteria pass; B1 PID-visible wording resolved in cli/watchers guides, no remaining findings/debt. Short common human results, safe verbose details, stable JSON/hook/exit/quiet/explicit-plan behavior and truthful AG/Pi/recovery actions accepted within928+70 scoped checks. Actual Native parser/fixture alignment, bothOS/defaultAG/Channels delivery, coverage/packages/privacy/release remain mandatory100.099 remains current implementation; no ownerstate change or publication claimed.
