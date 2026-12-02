# TASK-027 r4 onboarding partial assessment

Reviewer/1 verifies [actual result](failed-onboarding.json): one native exec,
both healthGETs1/eventack1/no fixture rejections; only theme input; no Core CLI,
MAIN/TITLE or history. Raw terminal ends on ordinary dummy API-key Yes/No prompt,
No selected. Existing onboard code already has that prompt branch; no evidence
that a guessed new key or policy/login bypass is needed. No API-key/dev/MCP
consent action was sent. Controller timed out45s; native group SIGKILL/death,
forcedcleanuptrue/export0/rmforce0 independently verified. Scope consumed.

Saved screen-confirm-theme contains echoed terminal-query replies (tmux version
and primary device attributes) over the selected theme row. That is actual
renderer contamination. It does not establish the full timeout mechanism.
[Independent Python-only full transcript replay](renderer-replay.json) with
unchangedRenderer and with stty-echo both produces the exact API-key prompt/No.
[Default frame](renderer-replay-default.txt), [noecho frame](renderer-replay-noecho.txt).
Thus a full replay is insufficient to reproduce the live timing/cursor failure.
No native client or model was launched by these replays.

Minimum source/Python-only preparation may disable echo on the output-only cat
renderer terminal and exercise chunked terminal-query/current-frame behavior.
This does not alter the separate native PTY or consent behavior. Reuse accepted
TASK012 ordinary onboarding and existing current-screen guards; no guessed keys,
automatic blanket approval, parser framework or product change. Preserve normal
API-key/trust/development/MCP consent. Corrected exact scripts/fakes/manifest
need original review and NEW manager scope before further Native. Do not claim
this candidate is the established actual r4 cause without supporting evidence.
Direct finalizer/task/capability/delivery/history acceptance remain open.
