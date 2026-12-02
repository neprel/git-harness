# TASK-027 renderer-only corrected preflight review

Reviewer/1: PASS exact356c507, manifest
`69cb590f78b0d748c7441916db9e7ddd54f721c0249b632557071c61964f0b3f`.
All20 frozen inputs match exact Git, including retained r4 terminal/trace and
replay driver. Wheel80d3c51/95runtime unchanged. All five prior failed bundles
match independently recorded byte hashes; previous findings remain retained.

Renderer clears ECHO/ECHONL on its own cat-pane TTY before Native PTY creation;
no Native terminal/input/consent change. Separate TTY/ancestry/endpoint checks
remain. Last-frame capture records a stable frame or instability/error before
fixture cleanup, without treating it as session authority. No product changes.

Independent frozen works command
`uv run --locked pytest ../probes/TASK-027/test_observation_preflight.py --no-cov -o addopts='' -q`
returned38passed in4.09s. Device-query output regression and previous real PTY/
TLS/import/request controls pass. Executor38exact-image Linux report/log and
Ruff were read, Native0/container removed.

Independent Python-only actual replay driver commands add
`--recorded-chunks --with-echo --destination reviewer-replay-echo` and
`--recorded-chunks --without-echo --destination reviewer-replay-noecho`.
[Echo report](reviewer-replay-echo/report.json) loses exact API-key question;
[noecho report](reviewer-replay-noecho/report.json) preserves question/selectedNo.
Read sizes13/6/2635/863 cover all retained bytes. Both renderers removed/Native0.
Replay uses recorded read boundaries and bounded/capped inter-read delays; it
reproduces this controlled defect, not the unsaved live final frame or a unique
cause for every onboarding failure. Coarse full replay remains inconclusive.

PASS is only for proposed fresh observation-native-result-r5 under NEW manager
single scope with this exact manifest. All existing oneTUI/oneMAIN/atmostoneTITLE,
16eventacks/otherbootstrap/deadline/zero-worker bounds remain. No automatic
retry, guessed consent key or policy bypass. Native/model0 during reviewer work.
Known direct finalizer absent; no whole-task/native capability/cleanup or actual
delivery/history/ordering acceptance.
