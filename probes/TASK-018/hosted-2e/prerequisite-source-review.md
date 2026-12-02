# TASK-018 ordinary fixture prerequisite separation — reviewer/1

Source/requirements assessment: no concrete required-resource conflict found.
FEATURE-008 R1/R2 separately specify owned supervisor/hooks/lifecycle/history and
native Channels primary delivery with explicit native opt-in/consent. Accepted
TASK012 is the ordinary owned tmux fallback scope; TASK027 is the explicit
Channels scope. FEATURE011 R5-R7 require preserved configuration tests and actual
native acceptance, not mandatory optional MCP consent in every fixture mode.
No product requirement or guard is removed by separating these prerequisites.

Current ordinary capsule calls real installed Adapter.configure, preserves user
settings/hooks, then launches the supervisor without the explicit development
channel selection. Configuration currently writes both .claude/settings.json
and .mcp.json. There is no hooks-only public configure option; do not invent one.
The ordinary Scenario requires a tmux delivery result and exact owner/empty/history/
finalization checks. Channel startup/THIS/native delivery/busy are separate nodes;
acceptance.json maps native_delivery and busy_queue to test_channels_existing_tui,
and nested receiving to the all-five cycle. These accepted proofs remain intact.

Minimal permissible fixture separation: keep the real configure call and verify
its generated outputs; then omit ONLY the known generated git-harness MCP entry
from this disposable ordinary workspace before Native launch. If the generated
file is known to contain only that one entry, removing that private file is a
simple omission, with no guessed native flag/disabled-server schema/trust policy.
Preserve the generated lifecycle settings/hooks and their bytes, owner identity,
actual empty/tmux eligibility, native history, original receipt/exit/worker cleanup
and existing time limits. Do not alter user files, installed runtime or Channels
configuration. Explicitly record the ordinary fixture's scope and verify its
configuration claim before omission; do not claim this tests Channels startup or
all-generated-resources active together. Existing public configure behavior stays
unchanged. A concrete implementation still needs original exact-source/image
preflight and actual Native verification; this assessment is not a run or pass.

Configuration coverage remains real: ordinary generation/preservation assertions,
unit merge/idempotency/dry-run/conflict/installed helper initialization tests, and
separate actual Channels capsule generation/consent/startup. Independent current
configuration/native-map controls passed: see review-prerequisite-controls.log.
No Native client/model was run. All TEN positives/global cycle and every failed
ordinary attempt remain preserved. No Esc/opaque input, autoenable/trust setting,
new public option, requirement or product change is proposed. No new owner gate.
