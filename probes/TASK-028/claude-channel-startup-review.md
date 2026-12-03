# TASK-028 selected Channels startup independent review

SOURCE REVIEW PASS — reviewer/1, exact9abd491b423a6b8fa8f5ea85a7e71cb93885861b.
Manager-selected finite local policy: readiness overall30, capture/publication
one15 budget after actual ready, clamped to original absolute45 startup deadline.
This is an implementation choice under bounded startup, not a claim of full
wire-timing equivalence or the prior hosted cause. Known legal wire ready32 still
refuses service30; owning test and documentation retain that explicit limit.
Timeout diagnostics0bb/098e remain accepted in this coherent tree.

Independent immutable snapshot checks from works/: full4448PASS/18NativeDeselected/
61warnings/90.90%126.62s; focus startup/channel/timeout137PASS3.21s; Ruff+format2,
workflow lint, acceptance map PASS. Rebuilt wheel67427bad/sdist52754378 exactly
match developer digests; every111 runtime file matches both artifacts; unchanged
isolated distribution verifier passes29checks. Snapshot, full hashes and private
log provenance in claude-channel-startup-review.json. No Native invoked.

Inspected complete runtime diff and original control flow. Only serve's initial
budget/readiness transition changes: bounded2*default ready cap; captured absolute
3*default deadline; cancellation guard before Ingress; post-wait expiry check;
fresh default publication budget clamped to that original absolute deadline.
No reset on capture/publication retry. Main/consume/partial frames/output budgets,
actual initialized event, parent identity/UID/pin/opt-in/SID/cwd/profile/capture,
registration receipts, HTTP serving and ownership of cleanup remain unchanged.
This is a logical operation cap, not a hard scheduling or teardown SLA.

Reproduced whole-original server AST reversal and exact wire bytes; all other
runtime/workflow/native fixtures/support unchanged against821341a5. Controls
and hashes in claude-channel-startup-review-source.json. Owning19cases cover
ready0/14/20/29, no parent/Ingress before ready, expiry30+, oversleep, EOF race,
separate capture/publication retry exhaustion without reset, pause/absolute45
clamp, accepted consume-ready32 but service refusal, actual main cancel/error/
failed-wire/join. Existing transport/receipt tests pass in the full suite.

Independently exercised actual main using real ordinary Python children, real
stdio EOF and real ingress-thread shutdown, with capture and Ingress explicitly
denied. Empty EOF returns0; complete initialize response then EOF returns0;
partial-frame EOF returns1 with exact transport warning. No initialized notification,
Native child or parent query is used. Reproduce review_channel_startup_eof.py
from snapshot works/ via uv run --locked python <repository>/probes/TASK-028/
review_channel_startup_eof.py. Scalar outcomes in claude-channel-startup-review-eof.json.
Only a scalar response field was renamed for clarity during probe construction;
no product change or failed Native experiment occurred.

No findings against selected scope. No inferred Bun/Pi parser patch, new helper,
profile relaxation, UI input, Native field injection, dependency or public option.
Original source61eb/098e and all failed actuals remain. Manager selects exact
coherent revision and one bounded hosted Claude3 run; reviewer did not authorize
or dispatch it. Actual Claude/cycle remain unaccepted; TASK028WORK/TASK016held.
Task append left unstaged for peer metadata ownership; LICENSE/AGENTS/peer files
preserved. Reviewer product code untouched.
