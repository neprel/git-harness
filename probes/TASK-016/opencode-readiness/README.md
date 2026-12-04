# TASK-016 OpenCode initial readiness counter (probe only)

Manager authorized ordinary same-exercise status-sequence counter after current
CI d7 initial-check142 failure. Historical return/status/reason are unretained;
this counter makes no claim that UNKNOWN was the historical response.

Run from works/: `uv run --locked python ../probes/TASK-016/check_opencode_readiness_phase.py`.
The script compiles exact d7 exercise prefix through original first MESSAGE and
its admission assertion, replacing imports/registration/binding/CLI/clock with
controlled boundaries. No executable/Native/provider is started. Baseline first
UNKNOWN fails immediately. Candidate read-only helper permits UNKNOWN, BUSY or
OFFLINE followed by fully verified IDLE inside SAME existing start0/end65.
Original first-message payload/from/target and original checks remain in prefix.
Only verified IDLE can reach that one MESSAGE; no message retry.

13 controlled cases: baseline rejection;3 positive transitions;9 negative cases
(permanentunknown, malformed, changedownerproof, foreignsession/agent/target,
invalidstatus, lateIDLE and expireddeadline). All negative MESSAGE counts zero.
Subprocess and CLI --timeout bounds are clamped to remaining existing time;
registration/owner proof bytes stay pinned across observations. Candidate helper
is experimental probe code, not yet a product/native-fixture correction.
Current full CI and original coherent source review remain required before push.
