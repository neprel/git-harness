# TASK-027 output-renderer echo correction

Manager authorized renderer-only preparation after the r4 timeout. Renderer
device-query reply contamination is visible in the saved theme frame. The
ordinary key sequence remains the accepted TASK-012 Up/Enter sequence after a
fresh matching API-key question and verified selected option. No guessed keys,
production consent, Native TTY setting or product/UI framework change.

The output-only cat pane is created before Native's separate PTY. The driver now
clears ECHO/ECHONL on that renderer TTY only. It does not forward terminal replies
or input to Native. Existing separate TTY/ancestry/no-TMUX assertions remain.
Before forced cleanup, the driver also saves its final stable last-frame.txt,
or records frame instability/error, so future partial results retain that fact.

## Controlled replay and limits

Full retained terminal replay renders the later API-key question/No in both echo
modes: [original default](observation-renderer-replay-before-r1/report.json),
[echo off](observation-renderer-replay-noecho-r1/report.json). That coarse replay
does not prove the live timeout cause.

The retained raw-read trace identifies four controller PTY reads of sizes13,6,
2635,863, totaling all3517 terminal bytes. [Replay driver](observation_renderer_replay.py)
replays these boundaries/delays into a fresh output-only renderer without Native.
With echo enabled, [controlled negative](observation-renderer-chunked-echo-r1/report.json)
loses the exact API-key question predicate; with renderer echo disabled,
[controlled positive](observation-renderer-chunked-noecho-r1/report.json) retains
the exact question and selected No. Per-chunk and final frames are preserved.
Earlier replay cohorts remain unchanged. This reproduces the renderer defect
under the recorded output schedule; it does not recover the unsaved live final
frame or prove a unique cause for every possible onboarding failure.

The [new query/current-frame regression before correction](observation-renderer-regression-before.log)
fails on echoed query replies. [38macOS checks](observation-renderer-fakes.log)
and [38exact-image Linux checks](observation-renderer-fake-linux/fakes.log) pass
after the correction, including chunked device-query output then a fresh API-key
frame and the existing separate Native/renderer TTY test. [Linux report](observation-renderer-fake-linux/report.json)
records Native0/removal. [Ruff](observation-renderer-lint.log) passes.

The first standalone replay setup omitted the existing Homebrew tmux directory
from PATH and started no renderer/Native; its empty output directories contain no
evidence. Corrected replay uses the discovered existing tmux path, no install.

New [manifest](observation-manifest.json) SHA256
`69cb590f78b0d748c7441916db9e7ddd54f721c0249b632557071c61964f0b3f`
freezes20 inputs: prior17 plus the replay driver and exact retained r4 terminal/
trace. Accepted837f819/wheel80d3c51/95 runtime files and all five prior result
bundles remain unchanged. All Native/model/bootstrap/event/time bounds remain.
Return to the original reviewer before NEW manager scope/fresh r5 destination.
No Native/model execution occurred in this correction. Direct finalizer remains
absent and TASK-027 incomplete.
