# Corrected OpenCode Mac run: outer120s timeout, no per-test verdict

Run46940958640 at exact reviewed bc5afea5582b98e5f4835b419be0b584c9997c2a
FAILED. Live API reports zero artifacts. The raw job log retains exactly one
native_isolation_unavailable diagnostic: the existing confined command timed out
after120 seconds; runner exit4 follows, then artifact upload fails because
works/reports/macos-opencode.json does not exist. No pytest final summary,
per-case bounded failure facts or result report was retained.

This is an execution-wrapper timeout, not four passing/failing tests, a new
isolation-facility failure, or proof either fixture correction works/fails.
The wrapper catches subprocess.TimeoutExpired together with isolation errors,
so its generic prefix does not identify a confinement denial. Its captured
partial child stdout/stderr is not emitted on this timeout path; the original
missing per-test facts cannot be recovered from the saved job log.

Exact head/run/artifact-count and private raw provenance are saved. Raw log mode
0600,34917 bytes, SHA256 e6483b7781f89b01c8eff8a88db8bfcabce872f4971000ecce82a45c0e07dbd0.
No raw profile/provider/history/command arguments are exported. The run/job step
API snapshots have incomplete step conclusions despite final run failure; do
not invent completed case milestones from those fields. The fixed timeout/exit/
missing report are supported by the actual raw log and source.

## Demonstrated runner-bound conflict

The selected existing acceptance map contains FOUR sequential OpenCode nodes.
Each existing _exercise call reserves up to100s for its controller. All four
use the same outer runner120s, including pytest startup/preflight/teardown. This
actual run exhausted that outer bound and lost its test outcome report. It does
not prove which case was running/hung or how much each had consumed.

Smallest source-supported recommendation: compose the OpenCode outer watchdog
from its four existing100s controller allowances plus one existing positive
DEFAULT timeout allowance for runner/pytest work, through the existing acceptance
helper/runner pattern. Keep each100s controller, all internal product/public/
negative deadlines, quotas, guards, one initial outer deadline and job20min.
This is a test-execution allowance, not a promised runtime/SLA or reason to reset
case deadlines. No new framework, product timeout or automatic retry is needed.
Manager coordinates this source correction before any next actual validation.
No correction to runner or workflow is included in this evidence checkpoint.

Original reviewer should assess the SAME failure evidence. Preserve prior
46937766481 qualified2PASS2FAIL and Agy acceptance90245489. TASK-028 WORK;
remaining adapters/shared all-five cycle pending and TASK-016 held. No new run,
retry, local Native/client, push, dispatch or native compatibility claim.
