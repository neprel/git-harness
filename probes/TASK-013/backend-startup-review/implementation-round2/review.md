# Scoped cold IO correction review, round 2

Reviewer: reviewer/1. Exact product97f02dc067945f6405410772abed911d58975b67.
Result: R1/R2 closed for this component's source/portable checks. No further
source correction requested before assessment of the bounded native oracle.
This is not TASK-013 acceptance or proof of actual native cold CLI behavior.

Independent exact git archive snapshot /tmp/git-harness-review-TASK-013-97f02dc:
uv --locked CPython3.13.0,211 focused checks pass in22.08s, including both original
reviewer reproductions copied unchanged from implementation-round1/reproduce.py
(the WAL candidate/launch and total-timeout cases). Ruff check/format pass20 files.
Product commands executed from snapshot works/. Focused output retained here.

R1: metadata connection now closes explicitly. Normal WAL metadata still reads
committed WAL; added regression checks main DB/WAL bytes remain unchanged. Pure
launch does not repeat immutable SQL/WAL refusal for an existing checkpoint: Core
has already verified its history with the regular native read, before the plan,
and actual interactive final verification repeats that check before launch. The
existing uncheckpointed path still refuses a nonempty WAL rather than ignoring
it. No native DB writes, WAL deletion or new native format parser were introduced.
Original WAL candidate-recovery test now reaches successful adapter launch.

R2: transfer supplies its existing Budget to metadata; SQLite wait is capped by
remaining time, query progress checks the deadline, final budget check and closing
context remain. A real exclusive-WAL lock now returns uncertain within the
original reviewer tolerance for a0.5s read, without increasing request timeout.
The supplied old-control-second evidence also retains both failures against e781;
old-control-first retains its separate setup failure rather than replacing it.

Manager-authorized actual final-read distinction is explicit and narrow:
_read_dry_run is a private synchronize keyword, defaults to SyncRequest.dry_run,
and only launch.interactive final verification overrides false in product code.
Central reads (including recovery) carry that intent. SyncRequest.dry_run remains
true there, so store.preview/no import, changed/SID checks, canonical pin and
subsequent writer checks remain. Integration regression verifies run --print
refuses the cold read, actual run's reads permit it, and index/native writes stay
unchanged. The real fake-CLI/SQLite unit regression separately exercises private
final-read override with one import only and unchanged canonical index. Existing
public preview/recovery tests remain strict. No public flag/profile/operation.

The profile follow-up respects explicit native disable-channel setting and
rejects a conflicting saved channel store; it does not silently force the saved
filename against that setting. No START_BACKEND or runtime session-migrate use.
Existing provenance/MIT and retained writer/origin/prefix requirements remain.

No product edits/native/provider/container campaign, full suite claim or current
spec sync/archive by reviewer. All reviewer checks ended; native resource clear.
Owner LICENSE/AGENTS and peer task/evidence changes preserved. Native oracle must
still prove the selected stopped-backend -> cold read/import -> ordinary Core
run route, helper cleanup, preview noninitialization and actual context/new turn.

## Constructor compatibility follow-up,631e098

Independently checked exact631e098 archive in a fresh snapshot. The private
constructor's omitted read intent now derives request.dry_run, consistent with
synchronize's existing default; the explicit actual-final-read override remains.
218 independent activation/cold/run/preview/sync checks pass in22.75s, including
the direct constructor callers omitted by the earlier focused selection. Ruff
check/format pass both changed files. The test-only bounded child-readiness
handshake exercises the same timeout/group cleanup without relying on interpreter
startup within0.75s; runtime budgets are unchanged. No further correction to this
tiny follow-up requested. Native behavior and full-task acceptance remain pending.
