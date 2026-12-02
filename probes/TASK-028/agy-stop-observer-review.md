# TASK-028 verified-event observer consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `185d6dcfcd6653c783efe5d87a8b54276c87e0ad`.
Baseline: `c2f30e8b7dbe0c1f78950efc99a74b32b3a4fe30`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
next bounded actual validation of the existing cases. This is a structural test
observer correction, not a proved cause/repair of the missing Native Stop or
TASK-028/native parity acceptance.

## Independent scope and verification

The manager authorized removing only optional read_facts enrichment from hook.main
before its sole event-record write. Independent whole-file byte comparison proves
exactly that four-line block is deleted. Its only other changed works/ path is the
owning unit test file. All product/controller/oracle/helper/configuration/timeout/
protocol/runner/workflow files and test-node assertions are byte-identical.

Exact isolated relevant controls passed **205 in9.38s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
```

[Raw controls](agy-stop-observer-review-controls.log), [independent source facts](agy-stop-observer-review.json).
Two-file Ruff check/format passed. Eleven cases execute actual hook.main plus
Actor.stops with private temporary identity bytes, actual SHA256/JSON and modeled
processes. Optional read_facts is forbidden. A valid Stop writes one receipt,
prints protocol{} and matches the unchanged filter; valid SessionStart is not a
Stop. Invalid UUID/birth/cwd/workspace/executable/SHA/ancestry records do not become
verified Stops. Busy and continuation payload flags remain exact but do not pass
fully-idle/continuation-false filtering. Each case retains the single-record path.

The full mandatory origin proof remains before publication: original process,
birth, cwd/workspace, executable and exact hash, bounded Native ancestry,
canonical SID and unchanged Stop flags. Receipt file cap16, write path, JSON/stdout,
hook3s, matched count>floor and owned current-idle/rendered-reply predicates remain.
No guard is skipped or replaced with a status-only completion assumption.

Supplemental read_facts never participates in those acceptance predicates. Its
helper body and existing controller-final call remain unchanged. Removing its
optional observer call eliminates unnecessary diagnostic I/O before essential
proof, adds no query/read/process/request/write, and changes no product deadline,
cache, delivery authority or automatic-checkpoint semantics.

## Actual evidence and limits

The independently verified46910885702 run stays FAILED overall, with checkpoint
PASS and delivery FAIL. It established a live watcher with acknowledged admission,
Main4/write4, rendered watch reply and current idle, but no NEW MATCHING verified
Stop record (count2=floor2); no timer or final acceptance followed. A missing
record does not establish Native Stop absence, observer timeout, rejected payload
or exact callback cause. This source correction makes no such claim and does not
prove future receipt/delivery/timer completion.

Prior checkpoint passes remain exact-head/DarwinIntel/Agy1.5.20 evidence; their
provenance and all older failures are retained. No new isolated diagnostic gate
or checkpoint replay requirement follows; full acceptance still requires the
maintained functional cases and all other Task028 criteria.

Reviewer made no product edit, coding-client/version/help invocation, user-profile
access, paid inference, hosted dispatch, push, release build/publication or account
action. Only isolated Python/unit/OS controls ran. TASK-028 stays with developer/1
in work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No new requirement, framework or timeout policy added.
