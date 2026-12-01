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
