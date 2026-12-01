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
