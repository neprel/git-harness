# TASK-016 exact CI partial finding: Linux3.12 gate fails

Reviewer/1 does NOT ACCEPT the completed Linux Python3.12 portable job from normal
pushCI47276396343/exact39e6798dbbd407892260c53bac65bedf000efa7d. The full CI is
still in progress; this is a completed-job finding, not invented final results
for other jobs. TASK-016 remains WORK/unaccepted and Release must not dispatch
as a passed successor until the required exact CI gates pass.

Job144851075424 Portable ubuntu-latest Python3.12 conclusionFAIL independently
verified against API run/head/name/completion. Sole portable.json artifact15813177622,
ZIP268B SHA256b308eb2d350c74120bd454639b1256d7f0e7497e94f4dadcdf9441af18246d14,
API digest/run/head agree. Report4725tests/1FAIL/0errors/6skips and branch coverage
85.68577648766328%; raw summary4718PASS/1FAIL/6SKIP/18Native deselected129.89s.
Private0600 raw72064B SHA256
6c3bc3f4ea0949ec4d1f64932fdfd29a32d1d1b7fcdea4af01ea3ced0aa65060.
[Independent facts](ci39e-linux312-independent-review.json). Source files read
from exact39e via Git, no changed working-tree assumption or local Native execution.

R1 — negative host fixture is not an unsupported platform on Intel hosts.
The sole failed node is test_claude_channel_native_suite.py::
test_controller_refuses_host_before_native_lookup_or_pty, source603ff.
It changes only controller.sys.platform to darwin. On actual Linux x86_64 the
approved source channel_controller.py783ff guard consequently sees supported
Darwin Intel. The unit test reaches the absent current-runtime.json at797 instead
of its expected early assertion. This is an incomplete negative-fixture platform
pair, not evidence that the runtime Mac Intel support guard should be reverted.
An explicit unsupported OS/architecture pair is the minimum relevant test fix.

R2 — six actual Darwin primitive cases skip in portable Linux, violating existing
skip-fatal test semantics. Five skipif-decorated functions account for six cases:
claude_darwin_metadata:196 (one), claude_darwin_native_fixture:105 (two),
codex_darwin_writer:128 (one), process_file_capture:17 (one),
tmux_darwin_tty:103 (one). conftest.py34ff records any skipped report and41ff
forces TESTS_FAILED. Missing/nonapplicable platform organization must be explicit;
do not remove or weaken the required-skip failure rule, Native tests or coverage
floor to hide this result. Developer's manager-coordinated test-only applicability
correction and ordinary both-OS verification require original source review.

The report's coverage is above85%, which does not override the failed test/skip
gate. No Native client or PTY was started by the failed negative fixture before
its missing file; no product defect or broader security behavior is inferred.
The earlier source-only risk is now confirmed for this completed job. Other
portable/version/functional jobs need their own final reports; neither green job
status nor this one failure invents their outcomes.

Five component/cycle/TASK028 qualified historical acceptances remain recorded.
TASK016 exact-release verification exists to catch these current portable blockers.
Preserve this failed candidate, current requirements and owner files. No source
edit/dispatch/retry/cancellation/Release/tag/publish/account action by reviewer.
The partial sealed artifact/raw are cached for later final-CI collection, not
redownloaded by rerunning a finalized collector. Task append unstaged for peer.
