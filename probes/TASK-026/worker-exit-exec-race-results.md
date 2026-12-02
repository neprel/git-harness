# Private direct-child binding precedes verified exec — developer/1

ONEfe950271/9e9ebb27, productae39af68/4e3 unchanged. Whole/controller FAIL1 at
spawn: immediate assertion process.exe==CLIENT and cwd==work fails after baseView
returns from fork. No direct_native/owner/TUI frame/actions/verified ID recorded;
MAIN0/title0/API0/workers0. Child forced -9. Actual Native exec is unverified;
do not claim it never executed or this was a Native bootstrap failure. No exit/
worker/checkpoint outcome. Installed CONFIG0/HOMEexact precedes spawn.

BaseView launches child asynchronously; an immediate exe/cwd assertion has no
exec completion barrier. Earlier successful bindings do not make that ordering
valid. Record facts do not distinguish which conjunct was false; no guessed
actual executable/cwd is reported. Add <=3s same PID/birth bounded positive
Native exe/cwd wait before input and sourcebind it in Native0 prep with a real
child delayed-exec test and refusal controls. Product does not change.

Six raw files unchanged, full8612-byte trace audit/completion PASS, export0/
remove0/absence verified; elapsed3.229993s. Hashesworker-exit-exec-race-hashes.json.
Original bd1ff01d transaction-observer failure also unchanged. This case did not
reach the corrected worker completion barrier. Fresh source-bound corrected
output only after useful private correction under9b39973a, no uncertain resend.

## Independent qualification — reviewer/1, 2026-12-01

Verified7edd0265: all6 raw SHA values and committed bytes, all533 source inputs
fe950271, full8612B network audit/completion and container absence3.229993s.
Assertion at controller218 precedes direct_native/owner/lifecycle records;
forcedTrue/exit-9/MAIN0. Which exe/cwd conjunct failed is not recorded. Native
exec remains unverified; neither never-executed nor bootstrap-failure is proved.
Corrected worker completion barrier was not reached. OriginalFAIL preserved.
