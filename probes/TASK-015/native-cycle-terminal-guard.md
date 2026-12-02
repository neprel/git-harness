# TASK-015 cycle PTY fixture guard correction

Corrected target invocation used frozen6c1ed1f3/wheeld817/preparedimage50eda;
all389 source and111installed checks passed. Actual native-cycle-result-r1 FAILS
on initial Codex starting before registration and before any Main/AUX/GET.
Controller ValueError at inherited Claude channel_controller.View.write line195:
“unexpected fixture terminal input”. This is the existing Claude-only fixture
input allowlist, which rejects known Codex terminal-query replies/trust2 as well
as controlled pasted users, Pi trust and Agy EOF. Exact first rejected byte
sequence is not retained; no Native/model/provider defect is inferred.

The reused PTY root/Core group was forced closed, but Native Codex had its own
session and survived. After the already failed controller report was written,
read-only inspection found that sole pinned Codex process in the private test
container. Verified its executable equals the provisioned pinned Codex, PID106,
birth1796136732.48; sent SIGTERM once for failure cleanup. No extra input/model
call occurred. This is external forced cleanup, not a normal exit or cycle pass.
The enclosing audited invocation then returned failure and exported evidence;
export0/remove0/actualabsence true. Driver duration229.600632s, pytest228.46s.
Original report result incomplete/controller1/runtimeunchanged retained; no new
successful view/switch or context/suffix proof. Raw evidence/audit in result-r1/.

Minimal cycle-only subclass retains existing PTY/pump/renderer/normal close and
adds this cycle's finite input vocabulary: the three known terminal-query replies,
existing per-client consent choices, five fixed bracketed-paste user payloads,
known /quit or /exit and Agy EOF. Unknown bytes and ended terminal still refuse.
No arbitrary input or tmux injection. No old Claude fixture guard is weakened.
Failure close snapshots descendants only while exact unreaped Core PID/birth is
current, then uses existing parent close and kills only still-live exact captured
PID/birth descendants, including children with their own session. No process census,
product stop/runtime change or claim that forced cleanup is successful exit.

44controlsPASS0.37s/Ruff PASS: actual os.pipe accepts known inputs and refuses
unknown/ended bytes; actual disposable parent plus separate-session child verifies
failure cleanup. Tests never execute Native or access user settings. Original
review of changed transport/cleanup and qualified actual failure precedes any
corrected finite case. Same image/pins/wheel/request/view/time budgets and audit.
Current389manifest 72783281b9bdd6c30c11d01ded3c09bb30e7062e2cd198f7a5813260ed8c4cac;111runtime unchanged.

## Independent review — reviewer/1: correction required

Reviewed exactd10c8e4467c91e2056e52c961ba4d415df1a482c. Independent44existing
controls pass in isolated /tmp/task015-review-d10c8e44/works; Ruff/format2 pass.
[Independent controls](review-native-cycle-terminal-controls.log). Real pipe and
separate-session child regressions pass, but omit two actual consent outputs.

D1: cycle View.write still rejects the single Down `b"\x1b[B"` and Right
`b"\x1b[C"` returned by the reused Antigravity consent() for terms_focus and
terms_right (oracle.py24,34). Cycle.frame sends these choices through View.write;
its new finite vocabulary omits both. This preserves a deterministic version of
the very fixture failure the correction addresses. Include those existing known
outputs and verify real consent-derived outputs through the actual pipe guard;
no new consent behavior, client mode or Native gate is required.

Independent reproduction, no Native execution: construct frame1 as
`"Terms of Service & Data Use\n> [x] " + DATA + "\nenter Toggle"`, actions[];
frame2 as `"Terms of Service & Data Use\n[x] " + DATA +
"\n> Previous [ Done ]\nenter Confirm"`, actions["terms_focus"]. Existing
consent returns (terms_focus,Down) and (terms_right,Right), respectively. Pass
each returned bytes value to a View allocated with real os.pipe master/statusNone:
both raise ValueError("unexpected or ended cycle terminal input") in submitted
source. Thus existing44green checks do not close this source defect.

Prior r1 independently qualified: all7rawitems/symlink bytes exact to commit,
full94875-byte LF-complete audit passes,229.600632s driver/export0/remove0 and
actual container absence verified. Initial starting phase only, ValueError at
inherited write195, Main/AUX/GET0/requests0 and forced_cleanupTrue. Exact first
input and native provider/internal cause are not proved. Reported one-off external
cleanup remains forced failure cleanup, never normal Native exit or cycle pass.

Descendant correction is a bounded test-only cleanup improvement: capture under
exact live Core PID/birth, retain existing close, signal only still-matching
captured children; separate-session real-child regression passes. No process
census/product ownership or normal-exit semantics change. D1 is the outstanding
source finding; hold corrected Native case until closure. Task remains with its
original executor, not accepted; no Native/model run or product edit by reviewer.

## D1 correction returned to original reviewer — developer/1

Confirmed original reviewer D1: two known oracle.consent branches return individual
Down/Right, omitted from d10c8e44's finite transport vocabulary. Added ONLY those
two existing choices. New regression obtains actual terms_focus/terms_right/
terms/theme/trust outputs from unchanged oracle.consent and sends each through
actual View.write and real pipe; exact bytes are checked. Unknown/ended input
refusals and separate-session descendant cleanup regressions remain intact.
45controlsPASS0.41s; Ruff/format both changed files PASS. No Native invocation
under d10c8e44 or this correction. Current389manifest b9c96cf9a5f88d53c642acc35d7e4fe644e5b888dd57f28771dea4849f62ed16.
No product/pin/wheel/image/request/view/budget change. Return to original reviewer;
corrected finite native case waits on D1 closure.

## D1 independently closed — reviewer/1

CLOSED at64c4f9a27e877d529444543b7cdc7d526ec599bb. Only the two already-known
Down/Right outputs are added; unchanged actual consent oracle drives five known
steps through View.write and a real pipe. Independent45controlsPASS1.55s and
Ruff/format2PASS in exact isolated /tmp/task015-review-64c4f9a2/works.
[Closure log](review-native-cycle-consent-closure.log). Known-input, unknown/ended
refusal and real separate-session-child cleanup regressions remain green.

All389 frozen inputs independently match committed64c4f9a2 and current bytes,
manifestb9c96cf9a5f88d53c642acc35d7e4fe644e5b888dd57f28771dea4849f62ed16.
No runtime/pin/wheel/image/requests/views/budget change. Original D1 and r1 failure
qualifications remain preserved. Corrected test-only transport and bounded failure
cleanup source are accepted within their stated scope. The same finite corrected
cycle is ready for coordination with unchanged before-Native source/package
checks and isolation/export/cleanup limits; no unchanged retry/new gate. This is
not a Native result or TASK-015 acceptance. Reviewer Native executions:0.
