# TASK-015 r8 five-switch evidence and final Codex diagnostic

Executor: developer/1. Original reviewer: reviewer/1. Whole TASK-015 is open.

## Observed r8 result

[Driver](native-cycle-result-r8/driver.json),
[controller](native-cycle-result-r8/task015-evidence/test_one_core_cycle_loads_cont0/cycle-evidence/observations/controller.json),
[audit report](native-cycle-result-r8/task015-evidence/test_one_core_cycle_loads_cont0/cycle-evidence/report.json).

One actual Core cycle completed all five switches Codex -> Claude -> OpenCode ->
Pi -> Antigravity -> Codex. Each receiving client passed exact ordered prior
context (3/5/7/9/11 messages), one completed fixed Main turn, owning Native
readback and canonical checkpoint. Canonical counts are 2/4/6/8/10/12; original
prefix and event identities are retained, and a repeated sync is byte-identical.
Initial and final Codex SIDs differ. First five views exited normally with
foreground0 and their original Native owners gone. Final Codex reached
checkpointed12, then a further Responses request was refused during closing.
Its normal exit is unverified: whole run FAILED and forced cleanup was used.
Main=[0,1,1,1,1,1], auxiliary=[0,0,0,0,0,0], model discovery=0, one rejection.
No request DTO or static refusal site was retained, so neither title mismatch nor
operator input sequencing is established as the cause. Empty last-frame hash is
not an empty-composer proof. Antigravity's bounded public startup warning did not
prevent its verified context/turn/checkpoint/normal exit; no new prerequisite is
inferred from that warning.

Exact executed manifest a42fec9a437b649a66c97f6e95ec7f2dbbb04de8bbfb917da4b5b8967edd98a5;
wheel cebabde49d0261e1bca53212814bf4a94149690362c6a822c6926bea0e947500;
prepared image 50eda45ce4a212354a8dfe94296bfd99e5df26bf8e6d74742fa2dbf7eff2863d.
Runtime unchanged; syscall audit 1757527 bytes. Duration50.578329s, export0,
remove0 and actual container absence verified. No host client or external model
inference. Earlier failures remain in their original directories.

## Narrow next observation, source review before execution

Manager authorizes one targeted final-Codex completion/close observation, using
the same ordinary PTY/public Core launch/private profile and ten fixture messages.
No preceding Native turns or completed cycle are claimed by that fixture.
Only Codex launches; five prior Main/aux counters stay zero. One new fixed Main
must pass the unchanged exact11-message oracle before checkpointed12/close proof.
The normal-close operation is unchanged. Added bounded public before/typed
frames and ordered typing/echo/Enter facts can perturb timing; absence of a
reproduction would not establish a cause or timing fix. No full reply text gate.

Refused requests remain HTTP400. New diagnostics record static validator site,
known role/model/root/title/source flags, fixed-user/title/quit template matches;
no arbitrary body, exception message, raw auth or native transcript is exported.
The diagnostic transport ceiling3 derives from one admitted Main, one already
known optional title, and one refused diagnostic request. Admission still permits
only one Main and one exact existing title. The ordinary full cycle ceiling9
and all protocols/identity/context guards are unchanged. No unknown request is
waived and no product source change is made.

The observation result is explicitly `observed`; rejection is a diagnostic result,
not positive close proof. A clean close also requires actual owner gone and zero
provider rejections. Manager permits independently verified targeted close proof
to accompany r8 five-switch evidence; a five-switch replay is not mandatory.

[Controls](codex-close-diagnostic-controls.log):67PASS, Ruff/format7files PASS,
four separate opt-in Native nodes collected, none executed. Two added codec/Core
seed tests model only platform availability and use the existing offline import
provider; both2 and10 fixture messages round-trip. HTTP duplicate refusal remains
strict; fixed-template/malformed-shape/privacy controls pass. Initial test scaffold
omitted the modeled platform boundary (2fail/65pass); corrected before freezing.
Earlier focused59 checks passed but the unqualified whole-package coverage
threshold failed on that small subset; this was not a product test failure.

Frozen391inputs manifest82495ed942c8543ec190cd69a13e69f2a0e9bdcf20655dddeeadef67ff3693ec;
existing wheel/sdist remain unchanged. No Native invocation for this diagnostic yet.
After original source assessment, run from works/:

```
uv run --locked python ../probes/TASK-015/cycle_driver.py --mode execute --observe-codex-completion --output native-codex-close-observation --build-report ../probes/TASK-015/native-cycle-image-build-r2/driver.json
```

Existing no-network container audit, exact frozen391/installed111 checks before
Native, finite deadlines, export and removal checks remain required. No new
image build, client pin, owner gate, dependency or framework. Root LICENSE intact.

## Independent r8/targeted diagnostic review — reviewer/1

All five actual receiving history switches ACCEPTED as bounded composition
evidence; whole r8 remains FAILED because final normal close is unverified.
All19rawitems/symlink bytes match commit93b8be3c. Full LF-complete1757527-byte
audit passes;50.578329s driver/export0/remove0 and actual Docker absence verified.
Six native/canonical exports independently contain exact2/4/6/8/10/12 controlled
events, unique canonical IDs and every prior prefix unchanged. Strict receiving
Main contexts3/5/7/9/11, one fixed new turn each, repeat index-byte no-op and
different initial/final Codex IDs source-bound/retained facts verified. First
five views normal0/original owners gone. Final phase checkpointed12; one extra
Responses refusal/forcedcleanup, no final normal-exit proof. Main[0,1,1,1,1,1],
AUX/GET0. DTO/refusal site/close-input state absent in old result: exact cause
unproved, no title mismatch or draft/empty-composer inference.

Qualified SOURCE93b8be3c2f1af57159822fab6ab653ca05add1b2 PASS. Independent
67controlsPASS0.98s/Ruffformat6; four Native nodes collect only in exact snapshot
/tmp/task015-review-93b8be3c/works. From works/: `uv run --locked pytest --no-cov
tests/unit/test_cycle_protocol.py tests/unit/test_cycle_controller.py`;
collect-only command unchanged. [Independent controls](review-codex-close-diagnostic-controls.log).
Reviewer Native executions0.

Only one Codex launches, ten-message prior fixture uses actual codec/Core seed,
previous five Main/aux counters stay zero. Fixed new user must pass the unchanged
phase5 eleven-message oracle for admitted Main and owning readback/checkpointed12.
Three total transport requests bound the known Main/title and refused diagnostic
observation; admission remains one Main/one exact known title, unknown requests
still HTTP400. Rejection can produce observed diagnostic only, never positive
close. Positive close requires checkpointed completion, normal foreground and
actual owner gone without rejection. Ordinary full-cycle ceiling9 is unchanged.

Content-free refusal facts retain static validator function/line, whitelisted
roles/source and fixed-template flags, not body/error message/auth. New bounded
close before/typed frames redact fixture credentials and retain typed/echo/Enter
ordering. Source controls verify known/unknown/malformed/privacy and duplicate
HTTP refusal. Added frame observation may perturb timing; a nonreproduction is
not cause closure or a functional timing fix. Normal close operation unchanged.
Manager permits targeted close evidence alongside r8; no full-cycle replay gate.

All391 frozen inputs match committed93b8be3c, manifest
82495ed942c8543ec190cd69a13e69f2a0e9bdcf20655dddeeadef67ff3693ec.
Runtime source unchanged since accepteda957200c;111wheel sources still exact
cebabde4, prior accepted sdist/package verification retained. SAME immutable image
with current input overlay/installed111 checks before Native; no product change.
ONE manager-authorized final-Codex diagnostic ready for coordination under
existing isolation/audit/export/cleanup/finite limits. No new pair/broad replay/
gate or actual diagnostic/full TASK-015/hosted/release acceptance. All earlier
failures and original-owner/registration/serializer qualifications preserved.

## First targeted observation (actual; cause classified)

[Driver](native-codex-close-observation/driver.json), controller and audit report
under its task015-evidence. One finalCodex/prior10 fixture/oneMain completed and
checkpointed12. Known title request then rejected at State.admit line144:
model/schema exact, thread_source thread_title, different root, last user exactly
TITLE_PREFIX+USERS5, roles developer/developer/user/user. No quit/combined input
match. Close typed /quit but no echo/Enter was reached before strict rejection.
This demonstrates the cycle's len(messages)==1 title guard rejected the normal
wrapper-bearing title DTO, not an extra Main or demonstrated operator sequencing
fault. Existing accepted Codex protocol recognizes the last user title with the
same metadata/schema; no len(all inputs)==1 rule. Root/title metadata checks
passed before the rejected payload guard. No raw wrapper/body/auth exported.

Observation only, final close still unverified; forced cleanup. Main only phase5=1,
aux0/rejection1/GET0. Audit168400bytes/runtimeunchanged,6.935798s/exportremove0/actual
absence. No extra TUI or fullcycle replay. Original r8 cause is now consistent with
this observed fixture mismatch but its unknown request is not retroactively decoded.
Next correction is fixture-only recognition of this verified title's final user
message, retaining current title identity/schema/payload/oneaux cap and exact Main
context checks. No product/authority/quota change. Original source review before
one corrected targeted close verification.

Full portable [regression](codex-close-diagnostic-portable.log):3285PASS105.59s/
89.85%,17Native deselected/51existingwarnings. No skip or Native call.

## Fixture correction ready for original source review

Only cycle_protocol.py title branch changed: select final user as in the accepted
Codex title classifier, retaining exact message/input_text/prefix+U5, title schema,
model, different title root and coherent metadata. Oneaux ceiling, full exact
Main context and all transports/quotas/product source remain unchanged. No
arbitrary prompt or unknown auxiliary is accepted. Synthetic wrappers are modeled,
not exported Native body. New regression accepts wrapper-bearing known title,
rejects duplicate/payload+quit/wrong blocktype/schema/root/source/lateruser.
[Controls](codex-title-wrapper-controls.log):68PASS/Ruffformat2.
Frozen391manifest 742394298045017ccf1802afc9ce199944e318c6856a62882f1cd73bd8e98667, unchanged wheelcebabde4/image50eda.
No corrected-title Native execution yet.

## Independent title correction/actual diagnostic review — reviewer/1

Qualified SOURCEf11a1fdb444fe557a33033145e1d441012c2b801 PASS. Independent
68controlsPASS0.91s/Ruffformat2 in /tmp/task015-review-f11a1fdb/works; same cycle
protocol/controller command. [Independent controls](review-codex-title-wrapper-controls.log).
Reviewer Native0.

All7 actual diagnostic rawitems/symlink bytes exactf11a1fdb, full LF-complete
168400-byte audit passes,6.935798s driver/export0/remove0 and actual Docker absence
verified. Single final fixture Codex admitted one Main with eleven controlled
messages and checkpointed12, then title request was refused at old admit144.
Facts verify exact model/title schema, thread_title/different root, final known
title prompt5, roles developer/developer/user/user, quit/combined false. The old
source guard is after coherent title metadata validation; length4 necessarily
violates its len==1 condition. This establishes this diagnostic's fixture title
mismatch. It does not retroactively decode r8's unretained request.

Close action facts show only typed /quit, no echo/Enter before refusal; no operator
sequencing cause follows. Explicit forced cleanup, aux0/rejection1/GET0 and observed
result remain; final normal close still unverified. No raw body/wrapper/auth is
exported; content-free source-bound facts suffice for this narrow classification.

Changed title branch follows accepted tests/native/codex/protocol.py recognize:
last user must be message with exact single input_text TITLE_PREFIX+current fixture
user. Native wrappers do not need to be the sole input item. Existing exact model/
stream/title schema, coherent turn identity, different root/thread_title and one
aux ceiling remain. Main ordered context/one-Main and all transport ceilings are
unchanged. Duplicate/payload+quit/wrong type/schema/root/source/later user refuse.
No arbitrary prompt or unknown auxiliary is waived; no product/runtime change.
No blocking changed-source issue found.

All391 frozen inputs match committedf11a1fdb, manifest
742394298045017ccf1802afc9ce199944e318c6856a62882f1cd73bd8e98667.
Runtime/111wheelcebabde4/image unchanged from prior package review. Executor full
3285/89.85% log inspected, not a new reviewer full run. ONE corrected targeted
close ready for coordination with same before-Native current-source/installed
parity, isolation/audit/cleanup and finite quotas. No full-cycle replay/new pair/
gate or actual corrected close/TASK-015/hosted/release acceptance. Prior failed
cases, r8 accepted five-switch history limits and all qualifications preserved.

## Corrected targeted final close (actual)

[Driver](native-codex-close-verified/driver.json), controller and audit report
under task015-evidence. ONE same-mode finalCodex/prior10 fixture received exact11
controlled context, completed one Main, owning readback/checkpoint12, accepted one
verified known title and exited normally. close_inputs records typed/echo/Enter,
normal_close=true and original Native owner gone=true. No forced cleanup or
provider rejection, no prior Native phase calls, no discovery. Observation label
remains scoped; this is targeted final close proof alongside r8, not a rerun or
whole-cycle relabelling. No claim that r8's unretained rejected DTO is decoded.

Executed391manifest742394298045017ccf1802afc9ce199944e318c6856a62882f1cd73bd8e98667,
unchanged111runtime/wheelceba/image50eda. Main=[0,0,0,0,0,1], aux=[0,0,0,0,0,1].
Audit185929bytes/runtimeunchanged;10.374161s, pytest/export/remove0, actual absence.
Corrected fixture changes no product guard/protocol/authority or request ceiling.
Original independent evidence assessment and whole TASK-015 review follow.

## Independent targeted normal-close evidence acceptance — reviewer/1

ACCEPT bounded targeted evidence atdaba76bf. All7rawitems/symlink bytes match
commit; full LF-complete185929-byte network audit passes;10.374161s driver/pytest0/
export0/remove0 and actual Docker absence verified. Executed391manifest74239429
exact to committed source; runtime unchanged111/wheelceba/image50eda retained.
No new reviewer Native/model execution or unchanged-source test replay.

Actual single Codex fixture prior10 reaches exact eleven-message admitted Main,
completed fixed reply, owning Native readback and Core checkpoint12. One verified
known title is admitted separately; Main[0,0,0,0,0,1], aux[0,0,0,0,0,1], GET0.
No provider rejection/refusal or forced cleanup. Close facts record typed/echo/
Enter, normal_closeTrue/closed normally, original Native owner gone. Source-bound
normal-close code asserts foreground status0. Capsule controller0/runtime unchanged.
This is genuine targeted normal-close proof, with fixture-context ancestry only;
no preceding Native turns or separate all-five run is claimed.

Under the manager's explicit approved evidence-composition ruling, this targeted
close accompanies r8's independently accepted five actual Core history switches,
all contexts/new turns/native+canonical suffixes/prefix/no-op and first five
normal exits. The local all-five cycle verification boundary is therefore covered
by these named qualified records; do not relabel r8 wholeFAIL as a passed full
run, claim r8's unknown request decoded or claim twenty native pairs. No additional
Native full-cycle replay is required solely for this fixture correction.

Whole TASK-015 remains OPEN pending final current acceptance-map/docs/test
alignment and original whole-task submission/review. TASK-018 hosted gates and
release remain separate. Earlier failures, narrow mode/source/serializer limits,
owner guards and all review history preserved. Reviewer Native executions:0.
