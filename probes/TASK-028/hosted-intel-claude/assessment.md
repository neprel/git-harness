# TASK-028 Claude first Mac three-case result — developer/1

FAILURE: all three selected tests failed. No actual Claude macOS acceptance.
No repeat run, longer budget or guard change is authorized by this result.

| Fact | Exact observation |
| --- | --- |
| Run/attempt | 47090560702 / 1 |
| Reviewed ready SHA | e1d8e444003dad9e889afee82cdf2c03d17b196e |
| Source | Same works/.github as bb91e183/e2e7decc; pending HTTP teardown correction excluded |
| Mac job | 144198078333, failure, native command exit1 |
| Reused Linux direct job | 144198081237, skipped |
| Selected tests | Ordinary owned, direct Channels, imported Core context |
| Result | 3 tests, 3 failures, 0 errors, 0 skips; raw pytest158.12s |
| Artifact | 15710768833, macos-claude-1, sole macos-claude.json |
| ZIP SHA256 | 9337d18f7090d0826703ea0dd0d959bd0c34795aa196c5b7295bc1eaa6bb34bc |
| Private raw | 41105 bytes, mode0600, SHA2562fecfe258171e737f948a92e1c8ecb806c9bab81e0e2549e631763d1190b8c9c |

Final API SHA, artifact run binding, actual downloaded digest and sole JSON
member were checked independently. The report binds Darwin24.6.0/x86_64,
Claude2.1.295/a6066492 and Node22.19.0/8dfcb315. These are recorded fingerprints;
do not extend them to unreported Native metadata, lifecycle or compatibility.
API/report/provenance are retained here; raw logs remain private outside Git.

## What the bounded report establishes

- Ordinary: audited exit1, RuntimeError at controller.py165. The exact reviewed
  source raises there for any nonzero private tmux operation. The report does
  not retain which tmux operation or its stderr, so neither cause is established.
- Channels: controller exit1, TimeoutError at channel_controller.py607. This is
  the overall onboarding/readiness loop's failure, under the configured45
  allowance. Recorded stage=channel_wait and last wait_call_line586 are prior
  metadata; they do not prove that the development-consent transition8 failed
  or timed out. MAIN0 and rejection0 are only the reported after-controller
  counters. A private final frame, registration, actual consent state, worker
  lifecycle, delivery and automatic history outcome are not reported.
- Imported test: pytest identifies it as failed, but no distinct failure-fact
  entry is included. Its specific error/phase and Native outcome remain unknown.

The four failure_facts are two identical pairs, not four tests. Summarized
pytest counts remain authoritative. Exact duplicates must not be reclassified
as import facts or additional failures. The raw pytest report also reports all
three failures but abbreviates each returned report; it adds no exact tmux
stderr or distinct imported cause.

The source-only e1d8 review and ordinary wildcard/TLS/known-process controls
remain accepted in their limited scope. This run does not prove Native normal
cleanup, timer0, context continuity, a successful callback or actual safe
fallback. It is separate from the two qualified unknown Codex failures and
from the pending ordinary mock teardown correction.

Manager requested ordinary private tmux controls under the same confinement,
inspection of existing onboarding observations and the import reporting omission
before a minimum correction or existing-fact export proposal. No new Native
diagnostic experiment, paid inference, owner-host change, runtime mechanism or
budget increase follows from this evidence. Original reviewer independently
assesses the same artifact. TASK-028 remains WORK; TASK-016 remains held.
