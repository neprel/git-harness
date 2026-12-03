# TASK-028 readiness composition consultation

A30s readiness cap is not implied by two15s input frames. Independently reproduced
all five developer serve/consume controlled-clock outcomes; additionally executed
actual consume with initialize at14, existing initialize response output taking8,
initialized notification at32 and EOF33. It accepts ready32. Response output8 is
within existing Output's15s bound. Thus proposed serve-ready30 would still refuse
one sequence currently permitted by the wire. Partial-frame first-byte deadline
resets also exist; do not infer a full composition guarantee from frame count.

Reproduce from reviewed0bb snapshot works/:
`uv run --locked python <repository>/probes/TASK-028/review_channel_ready_composition.py`.
The controller helper source is AST-extracted from the existing developer probe;
only its fake output callback advances the controlled clock by8. No Native,
PID/process/socket I/O or real clock manipulation. JSON is retained beside this
note. The original consume function executes unchanged in the installed snapshot.

FEATURE008 requires bounded startup, not a literal15s constant. A selected finite
phase-local publication budget is an implementation decision; this consultation
does not require new owner policy or a larger75s cap. Manager may select an
explicit overall cap with its stated limit, or demonstrate a precise bounded
composition. No new scheduler/framework or product change is selected here.
This source counter does not establish hosted471633 timings or failure cause.
Independent098e timeout-projection source acceptance remains unchanged.
