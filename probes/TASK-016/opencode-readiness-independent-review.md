# TASK-016 OpenCode initial readiness source review

Reviewer/1 accepts scoped66ea30d616872be8594c29fa2f71ca7192886f7f at source/focused
level only. No Native pass, corrected CI or TASK-016 acceptance.
[Independent checks](opencode-readiness-independent-review.json).

The initial readiness helper receives the SAME existing start+65 end. It does
read-only public check calls with both process timeout and actual CLI --timeout
clamped to the original remaining time, using valid fixed decimal seconds.
It requires unchanged original descriptor/owners.json bytes, exact agent/target/
harness/native SID and consistent exit/available/status. Only full successful
IDLE returns. Permanent UNKNOWN/BUSY/OFFLINE, malformed/foreign data, expired or
late success fail. Original subprocess exceptions propagate without a second
check. No delivery retry or MESSAGE before readiness. CLI's default10 remains
for all other uses. The original check/idle assertion and every later message,
negative/uncertain/queue/history/retirement/lifecycle/cleanup oracle are unchanged.

The descriptor/owner snapshot is captured before original binding verification.
Current activation._publish writes proof entries before descriptor publication;
the new fixture does not require a proof file that a valid published descriptor
may still legitimately lack. It does not replace any runtime ownership guard.
Immutable snapshot whole-controller AST/scope comparison confirms only readiness
changes plus the new ordinary tests; runtime/otherNative/Claude/cycle/provisioning/
pins/workflows/specs/dependencies remain exact d7. Six whole-source controls pass.

Fresh external uv locked/copy environment: Mac467PASS24.20s. Same read-only source
in disposable existing Linux image, --init/network none/umask022, accepted wheel
installed offline/no-deps and uv --locked --no-sync:467PASS11.18s, zero skips.
Container normal0 and --rm. This includes29 tests compiling actual fixture
function/exercise-prefix ASTs, not executing top-level Native setup. The actual
public parser validates normal and tiny fractional timeout spellings. Controlled
registration/binding/CLI/clock tests show readiness before the exact one MESSAGE,
no early input, unchanged budget and negative identity/malformed/late refusal.
Ruff passes both changed modules. No full suite/build/Native replay by reviewer.

The earlier13-case prototype omitted the public duration unit; its status model
is preserved with that limitation and is not actual argv proof. Current29 actual
function/parser tests cover corrected final spelling. Neither tests nor source
gap establish the physical cause or transient status of the failed d7 initial
check. Current complete CI must be independently assessed before another manager
head. The proposed correction is absent from that d7 run. TASK-016 stays WORK.
