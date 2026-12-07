# Linux cancellation recovery: source-only review

Reviewer: reviewer/1. Frozen CI source: d308de764928a284c7435d96303e5241ff0cbcbe.
Run: 47818605267, manager-canceled Linux job 146627031969.

Only four final reports were recovered (Codex, Claude, OpenCode, Pi). There is no
Antigravity incomplete-phase report or cycle report in artifact 16060539784.
This is a missing-artifact fact, not proof that the in-container writer failed.
The historical Linux inner cause remains unknown.

The Linux workflow attaches Docker inside nested Bash. Its EXIT trap inspects
the container, copies /tmp/native-acceptance.json into works/reports, and removes
the container. The always() upload reads only host reports. The progress writer
runs inside the container. Persistence there does not establish artifact recovery.
There is no explicit INT/TERM handling or separate host-copy step in this route.

The log records cancellation at 12:45:00.043 UTC, upload starting at
12:45:00.080, four files selected at 12:45:00.257, artifact completion at
12:45:01.058, and orphan Bash/Docker termination after 12:45:01.333.
No completed Antigravity copy is recorded. This is consistent with upload
proceeding before nested cleanup completes, but does not prove the exact signal
path, whether the trap ran, or whether a stub existed inside the container.

TASK-034 ordinary-process interruption verified persisted non-success JSON and
normal final replacement. It did not verify GitHub runner cancellation through
nested Bash, attached Docker, host copy, and artifact upload. Actual cancellation
recovery remains unverified. Preserve this limitation and prior review history.

Smallest next disposition: separately reproduce the existing cancellation/copy
route using an ordinary Docker payload before choosing a narrow correction.
No native client, monitor, new artifact type, collection framework or TASK-035
scope expansion is justified by this assessment. No product/workflow edits or
experiments were performed. Manager accepted this qualified assessment and plans
separate developer reproduction after TASK-035 acceptance.

Evidence: ci-47818605267-independent-review.json and original Linux native job
log in this directory. Four third-run evidence files were prepared/staged by
reviewer/1 but committed by developer/1 through a shared-index race in
34303fce8f75211597e0b14296cba3ebfc47a0fd. Its subject incorrectly refers to
TASK-035; its tree contains only the four TASK-033 evidence files. History and
original log bytes are preserved. Raw-log trailing whitespace is upstream
evidence, not normalized; git diff --check reports it.
